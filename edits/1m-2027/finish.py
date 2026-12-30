import json, sys, subprocess, os
v = sys.argv[1]; D = f'v{v}'; S = '/home/user/Hostinger-plugin/.claude/skills'
spec = json.load(open('spec_base.json'))
spec['music'] = 'music.wav'; spec['music_db'] = float(os.environ.get('MDB', -2))
spec['tension'] = [
  {'t': 6.13, 'type': 'dropout'},
  {'t': 25.45, 'type': 'riser', 'riser': 'long', 'from': 22.9, 'boom': True, 'gain': -11},
  {'t': 48.38, 'type': 'filter', 'from': 46.8},
  {'t': 52.62, 'type': 'dropout', 'boom': True},
  {'t': 68.23, 'type': 'riser', 'riser': 'long', 'from': 65.2, 'boom': True, 'gain': -6}]
sfx = [['swish', 74.40, -10], ['pop', 75.30, -4], ['ding', 77.14, -10]]
if v == 'A': sfx += [['stamp', 0.0, -15]]
if v == 'C': sfx += [['stamp', 1.12, -2]]
spec['sfx'] = sfx
spec['word_gain'] = {ws[0][0]: -7 for b in spec['blocks'] for st, ws in b['lines'] if st != 'eyebrow'}
spec['voice_boost'] = [[0.6, 1.1, 3], [5.9, 6.4, 3], [7.8, 8.4, 4], [39.5, 40.1, 4], [59.0, 60.1, 7], [7.6, 8.0, 2], [28.0, 28.6, 5], [52.9, 53.3, 2], [55.9, 56.4, 4], [24.9, 25.4, 3]]
json.dump(spec, open(f'{D}/spec.json', 'w'), indent=1)
run = lambda *a: subprocess.run(list(a), check=True)
if os.environ.get('MIXONLY'):
    run('python3', f'{S}/fact-flash/scripts/mix.py', f'{D}/spec.json', f'{D}/saved.mp4', f'{D}/mixed.mp4', f'{D}/sfx'); sys.exit()
if not os.path.exists(f'{D}/text.mp4'):
    run('python3', f'{S}/fact-flash/scripts/render.py', f'{D}/spec.json', f'{D}/broll.mov', 'empty_tx.json', f'{D}/text.mp4')
C = json.load(open('caps/caps.json'))
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{D}/text.mp4']
for f, _, _ in C: args += ['-i', f]
fc = '[0:v]null[v0];' + ';'.join(f"[v{k}][{k+1}:v]overlay=0:1440:enable='between(t,{a},{b})'[v{k+1}]" for k, (f, a, b) in enumerate(C))
args += ['-filter_complex', fc, '-map', f'[v{len(C)}]', '-map', '0:a', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-c:a', 'copy', f'{D}/capd.mp4']
run(*args)
run('python3', f'{S}/ig-save/ig_save.py', f'{D}/capd.mp4', f'{D}/saved.mp4', '74.52', '75.30', '76.60',
    'I am giving Claude a goal of making me $1M in 2027', f'{D}/broll.mov')
run('python3', f'{S}/fact-flash/scripts/mix.py', f'{D}/spec.json', f'{D}/saved.mp4', f'{D}/mixed.mp4', f'{D}/sfx')
