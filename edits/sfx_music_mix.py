import subprocess, sys, importlib.util
# reuse block definitions from render.py without running it
src = open(sys.argv[4] if len(sys.argv) > 4 else 'render.py').read()
start = src.index('B = ['); end = src.index('def in_block')
ns = {'DUR': 60}
exec(src[start:end], ns)
B = ns['B']
SFXDIR = sys.argv[6] if len(sys.argv) > 6 else 'sfx'
SFX = {  # file, alignment offset (s from file start to the hit), gain dB
    'whoosh': (SFXDIR + '/whoosh.mp3', 0.40, -4),
    'swish': (SFXDIR + '/swish.mp3', 0.50, -8),
    'pop': (SFXDIR + '/pop1.wav', 0.0, 0),
    'cash': (SFXDIR + '/cash.mp3', 0.30, -3),
    'ding': (SFXDIR + '/ding.mp3', 0.03, -10),
}
CASH = {'$30,000.', '$100,000', '$2,150', '$4,300'}
SWISH = {'give'}
def style_only(lines): return len(lines) == 1
ev = []
for s, e, lines in B:
    for style, ws in lines:
        t0, first = ws[0][1], ws[0][0]
        if style == 'big':
            kind = 'cash' if first in CASH else 'ding' if first == 'ACCESS' else 'whoosh'
        elif style == 'italic':
            kind = 'swish' if first in SWISH or style_only(lines) else 'pop'
        else:
            continue
        ev.append((kind, t0))
MUSIC = sys.argv[5] if len(sys.argv) > 5 else 'sfx/music.mp3'
MUSIC_DB = float(sys.argv[3]) if len(sys.argv) > 3 else -17
inputs = ['-i', sys.argv[1]]
filt = []
for i, (k, t) in enumerate(ev):
    f, off, g = SFX[k]
    inputs += ['-i', f]
    ms = max(0, int(round((t - off) * 1000)))
    filt.append(f'[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{i}]')
mi = len(ev) + 1
inputs += ['-i', MUSIC]
mixin = ('[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][key];'
         f'[{mi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={MUSIC_DB}dB[mus];'
         '[mus][key]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400:makeup=1[duck];') + ';'.join(filt) + ';[v]' + ''.join(f'[s{i}]' for i in range(len(ev))) + '[duck]'
filt_all = mixin + f'amix=inputs={len(ev)+2}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]'
cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', filt_all, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', sys.argv[2]]
for k, t in ev: print(f'{t:6.2f} {k}')
subprocess.run(cmd, check=True)
