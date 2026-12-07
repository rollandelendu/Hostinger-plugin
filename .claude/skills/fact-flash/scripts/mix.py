"""Fact Flash audio: SFX on every big/italic line, music bed ducked under the voice, -14 LUFS.

usage: mix.py spec.json text_video.mp4 out.mp4 sfx_dir
sfx_dir holds whoosh.mp3, swish.mp3, pop.mp3, cash.mp3, ding.mp3 (fresh downloads for THIS video),
plus riser_short.mp3, riser_long.mp3, boom.mp3 when the spec has a "tension" list.
The spec's "music" path is resolved relative to the spec file.

"tension": [{"t": reveal_time, "type": "riser"|"filter"|"dropout", "riser": "short"|"long",
             "from": setup start, "boom": bool}]
Re-hooks before a fact, mixed so the viewer feels them rather than notices them:
  riser   - violin riser climbs to the word, then everything drops (max 2 per video, far apart)
  filter  - music is slowly muffled (low-pass) through the setup line and snaps open on the word
  dropout - music vanishes for 0.5 s on the word and eases back over 1.2 s
  boom    - optional soft sub hit on the word (2-3 per video at most)
"""
import json, os, re, subprocess, sys
import numpy as np

spec_path, VID, OUT, SFXDIR = sys.argv[1:5]
spec = json.load(open(spec_path))
base = os.path.dirname(os.path.abspath(spec_path))
music = spec.get('music')
if music and not os.path.isabs(music):
    music = os.path.join(base, music)

pop = os.path.join(SFXDIR, 'pop1.wav')  # the Epidemic glass pop has a second pop at 0.55 s: keep the first only
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(SFXDIR, 'pop.mp3'), '-t', '0.15',
                '-af', 'afade=t=out:st=0.1:d=0.05', pop], check=True)
SFX = {  # file, seconds from file start to the hit, gain dB
    'whoosh': (os.path.join(SFXDIR, 'whoosh.mp3'), 0.40, -4),
    'swish': (os.path.join(SFXDIR, 'swish.mp3'), 0.50, -8),
    'pop': (pop, 0.0, 0),
    'cash': (os.path.join(SFXDIR, 'cash.mp3'), 0.30, -3),
    'ding': (os.path.join(SFXDIR, 'ding.mp3'), 0.03, -10),
}
CASH = set(spec.get('cash_words', []))
CTA = set(spec.get('cta_words', ['ACCESS']))
SWISH = set(spec.get('swish_words', []))

RISERS = {  # file, seconds from file start to the climax, gain dB
    'short': (os.path.join(SFXDIR, 'riser_short.mp3'), 1.30, -1),
    'long': (os.path.join(SFXDIR, 'riser_long.mp3'), 2.85, -2),
}
TENSION = spec.get('tension', [])

ev = []
for b in spec['blocks']:
    lines = b['lines']
    for style, ws in lines:
        first, t0 = ws[0]
        if style == 'big':
            kind = 'cash' if first in CASH else 'ding' if first in CTA else 'whoosh'
        elif style == 'italic':
            kind = 'swish' if (first in SWISH or len(lines) == 1) else 'pop'
        else:
            continue
        ev.append((kind, t0))

inputs = ['-i', VID]
filt = []
for i, (k, t) in enumerate(ev):
    f, off, g = SFX[k]
    inputs += ['-i', f]
    ms = max(0, int(round((t - off) * 1000)))
    filt.append(f'[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{i}]')
if music and TENSION:
    sr = 48000
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', music, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    tt = np.arange(len(m)) / sr
    g = np.ones(len(m), np.float32)
    w = np.zeros(len(m), np.float32)  # 0 = clear music, 1 = fully muffled
    for x in TENSION:
        t = x['t']
        kind = x.get('type', 'riser')
        if kind == 'filter':
            a = x.get('from', t - 2.5)
            ramp = np.clip((tt - a) / max(t - a, 0.01), 0, 1) ** 1.5 * 0.92
            w = np.maximum(w, np.where((tt >= a) & (tt < t), ramp, 0))
            continue
        if kind == 'dropout':
            drop = np.where((tt >= t) & (tt < t + 0.5), 0.08, 1)
            rec = np.clip((tt - (t + 0.5)) / 1.2, 0, 1)
            back = np.where((tt >= t + 0.5) & (tt < t + 1.7), 0.08 + 0.92 * (1 - (1 - rec) ** 2), 1)
            g = np.minimum(g, np.minimum(drop, back))
            continue
        lead = RISERS[x['riser']][1]
        a = x.get('from', t - lead)
        dip = np.where((tt >= a) & (tt < t), 1 - 0.55 * np.clip((tt - a) / max(t - a, 0.01), 0, 1), 1)
        drop = np.where((tt >= t) & (tt < t + 0.5), 0.08, 1)
        rec = np.clip((tt - (t + 0.5)) / 1.2, 0, 1)
        back = np.where((tt >= t + 0.5) & (tt < t + 1.7), 0.08 + 0.92 * (1 - (1 - rec) ** 2), 1)
        g = np.minimum(g, np.minimum(dip, np.minimum(drop, back)))
    if w.any():
        lp = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-',
                             '-af', 'lowpass=f=420,lowpass=f=420,volume=2dB', '-f', 'f32le', '-'],
                            input=m.tobytes(), capture_output=True, check=True).stdout
        lp = np.frombuffer(lp, np.float32).reshape(-1, 2)[:len(m)]
        m = (m * (1 - w[:, None]) + lp * w[:, None]).astype(np.float32)
    m *= g[:, None]
    m = np.ascontiguousarray(m, dtype=np.float32)
    music = OUT + '.music.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', music],
                   input=m.tobytes(), check=True)
for x in TENSION:
    if x.get('type', 'riser') != 'riser':
        if x.get('boom'):
            inputs += ['-i', os.path.join(SFXDIR, 'boom.mp3')]
            bms = int(round((x['t'] - 0.02) * 1000))
            filt.append(f'[{len(inputs)//2 - 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-11dB,adelay={bms}|{bms}[boom{len(filt)}]')
        continue
    f, climax, gdb = RISERS[x['riser']]
    t = x['t']
    a = max(x.get('from', t - climax), t - climax)  # climax always lands on t
    skip = a - (t - climax)                          # later "from" = start partway into the riser
    ms = int(round(a * 1000))
    seg = t - a + 0.06
    inputs += ['-i', f]
    filt.append(f'[{len(inputs)//2 - 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=start={skip:.3f}:end={skip + seg:.3f},'
                f'asetpts=PTS-STARTPTS,afade=t=out:st={seg - 0.06:.3f}:d=0.06,volume={gdb}dB,adelay={ms}|{ms}[riser{len(filt)}]')
    if x.get('boom'):
        inputs += ['-i', os.path.join(SFXDIR, 'boom.mp3')]
        bms = int(round((t - 0.02) * 1000))
        filt.append(f'[{len(inputs)//2 - 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-11dB,adelay={bms}|{bms}[boom{len(filt)}]')
extra = [re.search(r'\[(riser\d+|boom\d+)\]$', y).group(1) for y in filt if re.search(r'\[(riser\d+|boom\d+)\]$', y)]
graph = '[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][key];' + ';'.join(filt) + ';'
mix_in = '[v]' + ''.join(f'[s{i}]' for i in range(len(ev))) + ''.join(f'[{e}]' for e in extra)
n = len(ev) + 1 + len(extra)
if music:
    mi = len(inputs) // 2
    inputs += ['-i', music]
    graph += (f'[{mi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={spec.get("music_db", -17)}dB[mus];'
              '[mus][key]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400:makeup=1[duck];')
    mix_in += '[duck]'; n += 1
else:
    graph += '[key]anullsink;'
graph += mix_in + f'amix=inputs={n}:duration=first:normalize=0[a]'
tmp = OUT + '.tmp.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', graph, '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', tmp], check=True)
# two-pass loudness: measure, then gain to -14 LUFS with a -1 dBTP limiter
r = subprocess.run(['ffmpeg', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
L = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-c:v', 'copy', '-af',
                f'volume={-14 - L:.2f}dB,alimiter=limit=0.89:level=false', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', OUT], check=True)
os.remove(tmp)
for k, t in ev:
    print(f'{t:6.2f} {k}')
for x in TENSION:
    kind = x.get('type', 'riser')
    label = f"{x['riser']} riser -> drop" if kind == 'riser' else 'filter sweep opens' if kind == 'filter' else 'music drop-out'
    print(f"{x['t']:6.2f} {label}{' + boom' if x.get('boom') else ''}")
if music and TENSION:
    os.remove(music)
