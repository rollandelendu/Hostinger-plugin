"""Fact Flash audio: SFX on every big/italic line, music bed ducked under the voice, -14 LUFS.

usage: mix.py spec.json text_video.mp4 out.mp4 sfx_dir
sfx_dir holds whoosh.mp3, swish.mp3, pop.mp3, cash.mp3, ding.mp3 (fresh downloads for THIS video)
and the spec's "music" path is resolved relative to the spec file.
"""
import json, os, re, subprocess, sys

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
graph = '[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][key];' + ';'.join(filt) + ';'
mix_in = '[v]' + ''.join(f'[s{i}]' for i in range(len(ev)))
n = len(ev) + 1
if music:
    mi = len(ev) + 1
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
