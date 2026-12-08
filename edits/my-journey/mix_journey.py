"""Story-score mix for "My journey". usage: mix_journey.py video.mp4 out.mp4 [--check]"""
import subprocess, sys, re
import numpy as np
SR = 48000
VID, OUT = sys.argv[1], sys.argv[2]

def load(path, ss=0.0, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}'] + (['-t', f'{t:.3f}'] if t else []) + ['-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)

voice = load('src/journey.mov'); N = len(voice); tt = np.arange(N) / SR
def place(buf, clip, t0, g=1.0):
    i = int(round(t0 * SR));
    if i < 0: clip, i = clip[-i:], 0
    n = min(len(clip), N - i)
    if n > 0: buf[i:i + n] += clip[:n] * g

# ---- music: two acts --------------------------------------------------------
music = np.zeros_like(voice)
A1_END = 26.77; A2_IN = 29.10
a1 = load('music/sad_pad.mp3', 44.0, A1_END + 1.0)
a2 = load('music/sentimental.mp3', 70.0 - 0.0, N / SR - A2_IN + 0.5)
_e = np.abs(voice).mean(axis=1); _k = int(SR*.05); _e = np.convolve(_e, np.ones(_k)/_k, mode='same')
target = rms_db(voice[_e > db(-42)]) - 15.0   # bed sits ~15 dB under the voice before ducking
a1 *= db(target - rms_db(a1)); a2 *= db(target - 1.5 - rms_db(a2[:SR * 10]))
t1 = np.arange(len(a1)) / SR
env1 = np.clip(t1 / 0.8, 0, 1) * np.clip((A1_END + 0.55 - t1) / 0.75, 0, 1)
place(music, a1 * env1[:, None], 0.0)
t2 = np.arange(len(a2)) / SR
end = N / SR - A2_IN
env2 = np.clip(t2 / 0.6, 0, 1) ** 2 * db(np.clip(t2 / 28.0, 0, 1) * 3.5) * np.clip((end - t2) / 0.5, 0, 1)
cta = (A2_IN + t2 >= 63.6)
env2 = env2 * np.where(cta, db(-2.5 * np.clip((A2_IN + t2 - 63.6) / 0.6, 0, 1)), 1)   # leave room for the CTA
place(music, a2 * env2[:, None], A2_IN)

# sidechain-style duck: music dips ~5 dB while he talks
venv = np.abs(voice).mean(axis=1)
k = int(SR * 0.05); venv = np.convolve(venv, np.ones(k) / k, mode='same')
talk = (venv > db(-42)).astype(np.float32)
a = int(SR * 0.03); r = int(SR * 0.35)
sm = np.zeros_like(talk); s = 0.0
for i in range(0, N, 480):  # 10 ms steps, attack/release smoothing
    tgt = talk[i]; s += (tgt - s) * (0.6 if tgt > s else 0.04); sm[i:i + 480] = s
music *= db(-7.0 * sm)[:, None]

# ---- sound effects ----------------------------------------------------------
sfx = np.zeros_like(voice)
F = {n: load(f'sfx/{n}.mp3') for n in ['whoosh', 'tick', 'paper', 'stamp', 'flip', 'pop', 'cash', 'ding']}
F['pop'] = F['pop'][:int(.15 * SR)] * np.linspace(1, 0, int(.15 * SR))[:, None] ** .5
F['tick'] = F['tick'][:int(.25 * SR)] * np.linspace(1, 0, int(.25 * SR))[:, None]
HIT = {'whoosh': .40, 'tick': 0, 'paper': .47, 'stamp': .01, 'flip': .26, 'pop': 0, 'cash': .30, 'ding': .03}
EV = [('whoosh', 1.20, -13), ('tick', 1.20, -12), ('tick', 2.30, -12), ('tick', 3.52, -12), ('tick', 4.52, -12),
      ('paper', 11.85, -7), ('stamp', 14.02, -1),
      ('tick', 16.35, -16), ('tick', 16.75, -16), ('tick', 17.15, -16),
      ('tick', 19.66, -13), ('tick', 19.78, -13), ('tick', 19.90, -13),
      ('flip', 27.20, -6), ('flip', 27.87, -6),
      ('whoosh', 33.75, -11), ('pop', 36.76, -5),
      ('whoosh', 40.50, -19), ('cash', 41.85, -6),
      ('whoosh', 48.30, -15), ('pop', 50.97, -7),
      ('pop', 57.20, -10), ('ding', 66.25, -17)]
for n, t, g in EV:
    place(sfx, F[n], t - HIT[n], db(g))

rest = music + sfx
mix = voice + rest
# voice-vs-rest check on every 0.25 s window where he is talking
if '--check' in sys.argv:
    w = SR // 4; bad = []
    for i in range(0, N - w, w):
        v, o = voice[i:i + w], rest[i:i + w]
        if rms_db(v) > -40 and rms_db(v) - rms_db(o) < 5:
            bad.append(f'{i / SR:.2f}s margin {rms_db(v) - rms_db(o):.1f}')
    print('voice buried in', len(bad), 'windows', bad[:20])
raw = OUT + '.raw.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', raw], input=mix.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
L = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VID, '-i', raw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-af', f'volume={-14 - L:.2f}dB,alimiter=limit=0.84:level=false', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
print('integrated before norm', L, 'music target', round(target, 1), 'voice', round(rms_db(voice[_e > db(-42)]), 1))
