"""Doc Story audio: a two-act story score, quiet sound design, his voice always on top.

usage: mix.py spec.json video.mp4 out.mp4
Run from the work dir (paths in the spec are relative to it). The voice comes from spec["cam"].

spec["score"] = {
  "acts": [{"file": "music/sad_pad.mp3", "offset": 44, "start": 0, "end": 26.77, "fade_in": 0.8, "fade_out": 0.75,
            "level_db": 0, "ramp_db": 0},
           {"file": "music/sentimental.mp3", "offset": 70, "start": 29.10, "end": null, "fade_in": 0.6, "fade_out": 0.5,
            "level_db": -1.5, "ramp_db": 3.5, "ramp_s": 28}],
  "under_voice_db": 15,     # bed level below his voice before ducking
  "duck_db": 7,             # extra dip while he talks
  "cta_dip": [63.6, -2.5]   # music dips from this time on, for the CTA
}
spec["sfx"] = [["stamp", 14.02, -1], ...]   # name (file sfx/<name>.mp3), time the hit lands, gain dB
spec["sfx_hit"] = {"whoosh": 0.40, ...}     # seconds from file start to the hit (defaults below)
"""
import json, re, subprocess, sys
import numpy as np

SR = 48000
spec = json.load(open(sys.argv[1])); VID, OUT = sys.argv[2], sys.argv[3]
HIT = {'whoosh': .40, 'tick': 0, 'paper': .47, 'stamp': .01, 'flip': .26, 'pop': 0, 'cash': .30, 'ding': .03}
HIT.update(spec.get('sfx_hit', {}))

def load(path, ss=0.0, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}'] + (['-t', f'{t:.3f}'] if t else []) + \
          ['-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (np.asarray(x) / 20)
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
def place(buf, clip, t0, g=1.0):
    i = int(round(t0 * SR))
    if i < 0: clip, i = clip[-i:], 0
    n = min(len(clip), len(buf) - i)
    if n > 0: buf[i:i + n] += clip[:n] * g

voice = load(spec['cam']); N = len(voice); DUR = N / SR
env = np.abs(voice).mean(axis=1); k = int(SR * .05); env = np.convolve(env, np.ones(k) / k, mode='same')
speech = env > db(-42)   # mono mics: gate on level, never on stereo spread
vdb = rms_db(voice[speech])
sc = spec['score']
target = vdb - sc.get('under_voice_db', 15)

music = np.zeros_like(voice)
for a in sc['acts']:
    end = a.get('end') or DUR
    clip = load(a['file'], a.get('offset', 0), end - a['start'] + 1.0)
    clip *= db(target + a.get('level_db', 0) - rms_db(clip[:SR * 10]))
    t = np.arange(len(clip)) / SR; L = end - a['start']
    e = np.clip(t / a.get('fade_in', .6), 0, 1) ** 2 * np.clip((L - t) / a.get('fade_out', .5), 0, 1)
    e = e * db(np.clip(t / a.get('ramp_s', 28), 0, 1) * a.get('ramp_db', 0))
    place(music, clip * e[:, None], a['start'])
if sc.get('cta_dip'):
    t0, d = sc['cta_dip']; tt = np.arange(N) / SR
    music *= db(d * np.clip((tt - t0) / .6, 0, 1))[:, None]
# duck under the voice (30 ms attack, ~350 ms release)
sm = np.zeros(N, np.float32); s = 0.0
for i in range(0, N, 480):
    tgt = float(speech[i]); s += (tgt - s) * (0.6 if tgt > s else 0.04); sm[i:i + 480] = s
music *= db(-sc.get('duck_db', 7) * sm)[:, None]

sfx = np.zeros_like(voice); cache = {}
for name, t, g in spec.get('sfx', []):
    if name not in cache:
        c = load(f'sfx/{name}.mp3')
        if name == 'pop': c = c[:int(.15 * SR)] * np.linspace(1, 0, int(.15 * SR))[:, None] ** .5   # 2nd pop at 0.55 s
        if name == 'tick': c = c[:int(.25 * SR)] * np.linspace(1, 0, int(.25 * SR))[:, None]
        cache[name] = c
    place(sfx, cache[name], t - HIT.get(name, 0), db(g))

rest = music + sfx; mix = voice + rest
# voice check: every 0.25 s window where he talks, his voice should beat everything else by >= 5 dB
w = SR // 4; bad = []
for i in range(0, N - w, w):
    if rms_db(voice[i:i + w]) > -40:
        m = rms_db(voice[i:i + w]) - rms_db(rest[i:i + w])
        if m < 5: bad.append(f'{i / SR:.2f}s {m:+.1f} dB')
print('voice under 5 dB margin in', len(bad), 'windows:', bad[:20])
raw = OUT + '.raw.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', raw],
               input=mix.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
L = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VID, '-i', raw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-af', f'volume={-14 - L:.2f}dB,alimiter=limit=0.84:level=false', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', OUT], check=True)
print(f'voice {vdb:.1f} dB, bed target {target:.1f} dB, pre-norm {L} LUFS')
