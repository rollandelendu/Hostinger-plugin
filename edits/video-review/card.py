# card.py base.png out.mov SPEC_JSON
# SPEC: {"ranges":[[a,b],...], "rewind_from": t|null, "gain_db": g}
# Frozen base frame; IG card pops in above his head, (optional rewind), tap on play, clip plays WITH audio,
# pauses on last frame, then exits. Output 1080x1920 30000/1001 with pcm audio.
import sys, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE, OUT, SP = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
W, H = 1080, 1920; FPS = 30000/1001; R = '30000/1001'
CW, CH, CY = 340, 604, 64            # card size + top y
JH = 'ig/jh.mp4'; JDUR = 75.62
F = lambda n, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/' + n, s)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x, s=1.7): x = min(max(x, 0), 1) - 1; return x * x * ((s + 1) * x + s) + 1
def frames(a, b):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', JH, '-t', f'{b-a:.3f}', '-vf', f'fps={R},scale={CW}:{CH}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 3)
def still(t): return frames(t, t + 0.2)[0]
# ---- timeline
ranges = SP['ranges']; rw = SP.get('rewind_from')
ranges = [r if len(r) > 2 else r + [r[1]] for r in ranges]
clips = []
for a, b, ve in ranges:
    c = frames(a, b).copy(); k = max(1, int((ve - a) * FPS) - 1)
    c[k:] = c[k - 1]; clips.append(c)
ranges = [(a, b) for a, b, ve in ranges]
seq = np.concatenate(clips); pos = np.concatenate([np.linspace(a, b, len(c), endpoint=False) for (a, b), c in zip(ranges, clips)])
T_POP = 0.0; T_RW = 0.45 if rw is not None else None
T_TAP = 0.95 if rw is not None else 0.55
T_PLAY = T_TAP + 0.18
D = len(seq) / FPS
T_END = T_PLAY + D; T_OUT = T_END + 0.45; TOTAL = T_OUT + 0.28
pre_frame = still(rw) if rw is not None else seq[0]
# ---- chrome
def rr(w, h, r, ss=3):
    m = Image.new('L', (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)
B = 7; OW, OH = CW + 2 * B, CH + 2 * B
inner = rr(CW, CH, 22); outer = rr(OW, OH, 28)
sh = Image.new('RGBA', (OW + 80, OH + 80), (0, 0, 0, 0)); sh.paste((0, 0, 0, 120), (40, 52), outer); sh = sh.filter(ImageFilter.GaussianBlur(18))
def pill(text, ic=False):
    f = F('Inter-SemiBold.otf', 21); tw = f.getlength(text); w = int(tw + (54 if ic else 28)); h = 38
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], 19, fill=(0, 0, 0, 150))
    x = 14
    if ic: d.polygon([(16, 12), (16, 26), (28, 19)], fill='white'); x = 38
    d.text((x, h / 2), text, font=f, fill='white', anchor='lm'); return im
TAG = pill('@jacob_harveyy'); VIEWS = pill('172K views', True)
def play_icon(s=1.0, a=1.0, paused=False):
    r = int(56 * s); im = Image.new('RGBA', (2 * r + 4, 2 * r + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([2, 2, 2 * r + 2, 2 * r + 2], fill=(0, 0, 0, int(130 * a)))
    c = r + 2; k = r * 0.42
    if paused: d.rectangle([c - k * 0.7, c - k, c - k * 0.2, c + k], fill=(255, 255, 255, int(255 * a))); d.rectangle([c + k * 0.2, c - k, c + k * 0.7, c + k], fill=(255, 255, 255, int(255 * a)))
    else: d.polygon([(c - k * 0.6, c - k), (c - k * 0.6, c + k), (c + k * 0.95, c)], fill=(255, 255, 255, int(255 * a)))
    return im
def card(fr, prog, icon=None, ripple=None):
    im = Image.new('RGBA', (OW + 80, OH + 80), (0, 0, 0, 0)); im.alpha_composite(sh)
    bd = Image.new('RGBA', (OW, OH), (255, 255, 255, 255)); bd.putalpha(outer); im.alpha_composite(bd, (40, 40))
    v = Image.fromarray(fr).convert('RGBA'); d = ImageDraw.Draw(v)
    d.rectangle([0, CH - 6, CW, CH], fill=(255, 255, 255, 70)); d.rectangle([0, CH - 6, int(CW * prog), CH], fill=(255, 255, 255, 255))
    v.alpha_composite(TAG, (14, 14)); v.alpha_composite(VIEWS, (14, CH - 58))
    if icon is not None: v.alpha_composite(icon, ((CW - icon.width) // 2, (CH - icon.height) // 2))
    if ripple is not None:
        rp, ra = ripple; rr_ = int(30 + 90 * rp); l = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
        ImageDraw.Draw(l).ellipse([CW / 2 - rr_, CH / 2 - rr_, CW / 2 + rr_, CH / 2 + rr_], outline=(255, 255, 255, int(230 * ra)), width=6); v.alpha_composite(l)
    v.putalpha(Image.fromarray(np.minimum(np.asarray(v.split()[3]), np.asarray(inner))))
    im.alpha_composite(v, (40 + B, 40 + B)); return im
base = Image.open(BASE).convert('RGBA').resize((W, H))
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', R, '-i', '-',
    '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
    '-color_trc', 'bt709', '-color_range', 'tv', '_v.mp4'], stdin=subprocess.PIPE)
N = round(TOTAL * FPS)
for i in range(N):
    t = i / FPS; ripple = None
    if t < T_PLAY:
        if rw is not None and t >= T_RW + 0.4: fr, prog = seq[0], pos[0] / JDUR
        elif rw is not None and t >= T_RW: x = ease((t - T_RW) / 0.4); fr = pre_frame; prog = (rw * (1 - x) + pos[0] * x) / JDUR
        else: fr = pre_frame; prog = (rw if rw is not None else pos[0]) / JDUR
        ia = 1.0 if t < T_TAP else 1 - ease((t - T_TAP) / 0.16); isz = 1.0 if t < T_TAP else 1 + 0.25 * ease((t - T_TAP) / 0.16)
        icon = play_icon(isz, ia) if ia > 0.02 else None
        if t >= T_TAP: ripple = (ease((t - T_TAP) / 0.3), 1 - (t - T_TAP) / 0.3)
    elif t < T_END:
        k = min(int((t - T_PLAY) * FPS), len(seq) - 1); fr = seq[k]; prog = pos[k] / JDUR; icon = None
        if t - T_TAP < 0.3: ripple = (ease((t - T_TAP) / 0.3), 1 - (t - T_TAP) / 0.3)
    else:
        fr = seq[-1]; prog = (ranges[-1][1]) / JDUR; icon = play_icon(1.0, ease((t - T_END) / 0.12))
    # card transform
    if t < 0.35: sc = 0.55 + 0.45 * back(t / 0.35); al = min(1, t / 0.1)
    elif t >= T_OUT: x = ease((t - T_OUT) / 0.26); sc = 1 - 0.35 * x; al = 1 - x
    else: sc, al = 1.0, 1.0
    c = card(fr, prog, icon, ripple)
    if sc != 1.0: c = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.LANCZOS)
    if al < 1: c.putalpha(c.split()[3].point(lambda v: int(v * al)))
    fimg = base.copy(); fimg.alpha_composite(c, (int(W / 2 - c.width / 2), int(CY + (OH + 80) / 2 - 40 - c.height / 2)))
    enc.stdin.write(fimg.convert('RGB').tobytes())
enc.stdin.close(); enc.wait()
# audio: silence, then clip audio at T_PLAY
ag = SP.get('gain_db', 0.0); parts = ''.join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02:.3f}:d=0.02[p{i}];" for i, (a, b) in enumerate(ranges))
fc = parts + ''.join(f'[p{i}]' for i in range(len(ranges))) + f"concat=n={len(ranges)}:v=0:a=1,aresample=48000,aformat=channel_layouts=stereo,volume={ag}dB,adelay={int(T_PLAY*1000)}|{int(T_PLAY*1000)},apad=whole_dur={N/FPS:.4f},atrim=0:{N/FPS:.4f}[a]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '_v.mp4', '-i', JH, '-filter_complex', fc.replace('[0:a]', '[1:a]'), '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'pcm_s16le', '-ar', '48000', OUT], check=True)
print(OUT, 'dur', round(N / FPS, 3), 'play at', round(T_PLAY, 3), 'clip', round(D, 3), 'tap', T_TAP)
