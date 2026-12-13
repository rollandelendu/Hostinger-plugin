"""Doc Story video: cuts between camera / b-roll / illustration clips, punch-in zooms, documentary captions.
usage: compose.py spec.json out.mp4   (video only; audio is mixed separately)

Optional spec keys:
  "fps": output rate; default is the camera file's own rate (never slow his footage down).
  "behind": [{"png": "logos/ebay.png", "start": 0.95, "end": 1.35, "cx": 540, "cy": 330, "w": 860,
              "pop": true, "flash": true}]   # a layer BEHIND him (BiRefNet matte, cam shots only)
  "overlays": [{"png": "guide.png", "start": 41.1, "end": null, "cx": 540, "cy": 1230, "pop": true,
                 "hide_captions": true}]
                                              # a layer in front, after the zoom (big CTA word etc.)
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H = 1080, 1920
_r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0',
                     spec['cam']], capture_output=True, text=True).stdout.strip()
FPS_S = str(spec.get('fps', _r or '30')); _n, _, _d = FPS_S.partition('/'); FPS = float(_n) / float(_d or 1)
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', spec['cam']],
                           capture_output=True, text=True).stdout)
N = int(DUR * FPS)

def reader(path, ss=0.0, cm=''):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-vf', f'fps={FPS_S},scale={W}:{H}{cm}', '-'], stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
    def nxt():
        b = p.stdout.read(W * H * 3)
        return None if len(b) < W * H * 3 else np.frombuffer(b, np.uint8).reshape(H, W, 3)
    return p, nxt

def zoom(frame, s, cx, cy):
    if s <= 1.0005:
        return frame
    w, h = W / s, H / s
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return np.asarray(Image.fromarray(frame).transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC))

ZOOM = spec['zoom']
def cam_scale(t):
    for i, (a, b, s0, s1) in enumerate(ZOOM):
        if a <= t < b:
            k = (t - a) / (b - a); k = k * k * (3 - 2 * k)
            s = s0 + (s1 - s0) * k
            if i > 0 and abs(ZOOM[i - 1][1] - a) < 1e-3 and s0 > ZOOM[i - 1][3] + .005 and t - a < 0.07:  # snap in
                q = (t - a) / 0.07; q = 1 - (1 - q) ** 3
                s = ZOOM[i - 1][3] + (s - ZOOM[i - 1][3]) * q
            return s
    return 1.0

# ---- captions -------------------------------------------------------------
COL = {'y': (255, 210, 63), 'r': (255, 75, 58), 'w': (255, 255, 255)}
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', spec.get('cap_size', 50))
words = [w for s in json.load(open(spec['transcript']))['segments'] for w in s['words']]
caps, wi = [], 0
for chunk in spec['captions']:
    toks = chunk.split()
    t0 = words[wi]['start']; t_end = words[wi + len(toks) - 1]['end']
    caps.append([t0, t_end, toks]); wi += len(toks)
assert wi == len(words), (wi, len(words))
for i, c in enumerate(caps):  # hold until next caption, but not more than 0.6 s past the last word
    nxt = caps[i + 1][0] if i + 1 < len(caps) else DUR
    c[1] = min(nxt, c[1] + 0.6) - 0.02

def cap_img(toks):
    parts = []
    for tk in toks:
        c = 'y'
        if tk[0] in '^~':
            c = 'r' if tk[0] == '^' else 'w'; tk = tk[1:]
        if tk == '_':  # placeholder for a transcript word merged into the previous one
            continue
        parts.append((tk, c))
    sp = font.getlength(' ')
    tw = sum(font.getlength(t) for t, _ in parts) + sp * (len(parts) - 1)
    pad = 40; im = Image.new('RGBA', (int(tw) + pad * 2, 110), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh); d = ImageDraw.Draw(im)
    x = pad
    for t, c in parts:
        ds.text((x, 28), t, font=font, fill=255, stroke_width=3, stroke_fill=255)
        x += font.getlength(t) + sp
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0)); shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .85)))
    out = Image.alpha_composite(Image.new('RGBA', im.size, (0, 0, 0, 0)), shadow)
    d = ImageDraw.Draw(out); x = pad
    for t, c in parts:
        d.text((x, 28), t, font=font, fill=COL[c] + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 200))
        x += font.getlength(t) + sp
    return out
CAPIMG = [cap_img(c[2]) for c in caps]
CAP_Y = spec.get('caption_y', 1440)

# ---- main loop ------------------------------------------------------------
cuts = spec['cuts']
CM = ':in_color_matrix=bt709:in_range=tv:out_range=pc'  # his footage is BT.709; keep it untouched
cam_p, cam_next = reader(spec['cam'], cm=CM)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', FPS_S,
                        '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium',
                        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                        '-color_range', 'tv', OUT],
                       stdin=subprocess.PIPE)
# ---- layers behind him / in front ------------------------------------------
def load_layer(L):
    im = Image.open(L['png']).convert('RGBA')
    if L.get('w'): im = im.resize((int(L['w']), int(im.height * L['w'] / im.width)), Image.LANCZOS)
    return im
BEHIND = [(L, load_layer(L)) for L in spec.get('behind', [])]
OVER = [(L, load_layer(L)) for L in spec.get('overlays', [])]
def live(L, t): return L['start'] <= t < (L.get('end') or 1e9)
def place(base, L, im, t):
    k = t - L['start']; s = 1.0; al = 1.0
    if L.get('pop', True):
        q = min(1, k / 0.18); s = 1 + 0.12 * (1 - q) ** 3 - 0.0; al = min(1, k / 0.05)
    if L.get('end') and L.get('fade_out'): al = min(al, (L['end'] - t) / L['fade_out'])
    if s != 1.0: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if al < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
    base.alpha_composite(im, (int(L['cx'] - im.width / 2), int(L['cy'] - im.height / 2)))
_sess = None
def matte(rgb):
    global _sess
    import os, onnxruntime as ort
    if _sess is None:
        _sess = ort.InferenceSession(os.path.expanduser('~/.cache/ui-hook-cover/birefnet.onnx'), providers=['CPUExecutionProvider'])
    x = np.asarray(Image.fromarray(rgb).resize((1024, 1024), Image.BICUBIC)).astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = 1 / (1 + np.exp(-_sess.run(None, {_sess.get_inputs()[0].name: x})[-1][0, 0]))
    return Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
def behind(camf, t):
    on = [(L, im) for L, im in BEHIND if live(L, t)]
    if not on: return camf
    person = Image.fromarray(camf).convert('RGBA'); person.putalpha(matte(camf))
    base = Image.fromarray(camf).convert('RGBA')
    for L, im in on:
        place(base, L, im, t)
    base.alpha_composite(person)
    out = np.asarray(base.convert('RGB')).copy()
    for L, im in on:  # shutter flash: a quick white blink as the logo lands
        if L.get('flash') and 0 <= t - L['start'] < 0.13:
            a = 0.45 * (1 - (t - L['start']) / 0.13)
            out = (out * (1 - a) + 255 * a).astype(np.uint8)
    return out

cur, cur_next, cur_proc = None, None, None
for i in range(N):
    t = i / FPS
    camf = cam_next()
    if camf is None:
        break
    cut = next((c for c in cuts if c['start'] <= t + 1e-6 < c['end']), None)
    if cut is None or cut['type'] == 'cam':
        ax, ay = spec['zoom_anchor']
        frame = zoom(behind(camf, t), cam_scale(t), ax, ay)
    else:
        if cur is not cut:
            if cur_proc: cur_proc.kill()
            cur = cut; cur_proc, cur_next = reader(cut['src'], cut.get('offset', 0.0), CM if cut['type'] == 'broll' else '')
        f = cur_next()
        if f is None: f = last
        last = f
        if cut['type'] == 'broll':
            k = (t - cut['start']) / (cut['end'] - cut['start'])
            frame = zoom(f, cut.get('z0', 1.04) + (cut.get('z1', 1.10) - cut.get('z0', 1.04)) * k, *cut['anchor'])
        else:
            frame = f
    img = Image.fromarray(np.ascontiguousarray(frame)).convert('RGBA')
    hide = any(L.get('hide_captions') and live(L, t) for L, _ in OVER)
    for (a, b, _), ci in zip(caps, CAPIMG):
        if a - 0.02 <= t < b and not hide:
            al = min(1, (t - a + 0.02) / 0.06)
            if not any(abs(c2[0] - b) < 0.2 for c2 in caps):  # fade out only before a pause
                al = min(al, (b - t) / 0.08)
            if al < 1:
                ci = ci.copy(); ci.putalpha(ci.getchannel('A').point(lambda v: int(v * al)))
            img.alpha_composite(ci, ((W - ci.width) // 2, CAP_Y - ci.height // 2))
    for L, im in OVER:
        if live(L, t): place(img, L, im, t)
    enc.stdin.write(np.asarray(img.convert('RGB')).tobytes())
enc.stdin.close(); enc.wait(); cam_p.kill()
print('frames', i + 1, 'captions', len(caps))
