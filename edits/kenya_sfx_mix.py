import subprocess, sys, importlib.util
# reuse block definitions from render.py without running it
src = open('render.py').read()
start = src.index('B = ['); end = src.index('def in_block')
ns = {'DUR': 49.266}
exec(src[start:end], ns)
B = ns['B']
SFX = {  # file, alignment offset (s from file start to the hit), gain dB
    'whoosh': ('sfx/whoosh.mp3', 0.40, -4),
    'swish': ('sfx/swish.mp3', 0.50, -8),
    'pop': ('sfx/pop1.wav', 0.0, 0),
    'cash': ('sfx/cash.mp3', 0.30, -3),
    'ding': ('sfx/ding.mp3', 0.03, -10),
}
ev = []
for s, e, lines in B:
    for style, ws in lines:
        t0, first = ws[0][1], ws[0][0]
        if style == 'big':
            kind = 'cash' if first.startswith('$30') else 'ding' if first == 'ACCESS' else 'whoosh'
        elif style == 'italic':
            kind = 'swish' if first == 'give' else 'pop'
        else:
            continue
        ev.append((kind, t0))
MUSIC_DB = float(sys.argv[3]) if len(sys.argv) > 3 else -17
inputs = ['-i', sys.argv[1]]
filt = []
for i, (k, t) in enumerate(ev):
    f, off, g = SFX[k]
    inputs += ['-i', f]
    ms = max(0, int(round((t - off) * 1000)))
    filt.append(f'[{i+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{i}]')
mi = len(ev) + 1
inputs += ['-i', 'sfx/music.mp3']
mixin = ('[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][key];'
         f'[{mi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={MUSIC_DB}dB[mus];'
         '[mus][key]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400:makeup=1[duck];') + ';'.join(filt) + ';[v]' + ''.join(f'[s{i}]' for i in range(len(ev))) + '[duck]'
filt_all = mixin + f'amix=inputs={len(ev)+2}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]'
cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', filt_all, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', sys.argv[2]]
for k, t in ev: print(f'{t:6.2f} {k}')
subprocess.run(cmd, check=True)
