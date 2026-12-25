# Point & Rate sound mix: his voice + timed sound effects, no music.
# usage: mix.py mix_spec.json in.mp4 out.mp4        -> final mix (voice + sfx, gain, limiter)
#        mix.py mix_spec.json cut.mov CHECK         -> voice-margin report: windows where sfx are < 5 dB under his voice
# mix_spec.json: {"sfx_dir": "sfx", "gain_db": 4.4, "events": [[t, "name", dB], ...]}  (t = final-cut seconds; sfx_dir/name.mp3)
import json, subprocess, sys
import numpy as np
S = json.load(open(sys.argv[1])); IN, OUT = sys.argv[2], sys.argv[3]
EV = S['events']; D = S.get('sfx_dir', 'sfx')
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', IN], capture_output=True, text=True).stdout)
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', IN]
for e in EV: args += ['-i', f'{D}/{e[1]}.mp3']
fc = [f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={e[2]}dB,adelay={int(e[0]*1000)}|{int(e[0]*1000)}[e{i}]" for i, e in enumerate(EV)]
fc.append(''.join(f'[e{i}]' for i in range(len(EV))) + f"amix=inputs={len(EV)}:normalize=0:duration=longest[fx]")
if OUT == 'CHECK':
    fc.append(f"[fx]atrim=0:{dur:.3f}[a]"); subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[a]', '-ac', '1', '-ar', '16000', '_fx.wav'], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', IN, '-vn', '-ac', '1', '-ar', '16000', '_voice.wav'], check=True)
    rd = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(float)
    v, x = rd('_voice.wav'), rd('_fx.wav'); n = min(len(v), len(x)); B = 4000
    L = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1)
    bad = [(round(i / 16000, 2), round(L(v[i:i+B]), 1), round(L(v[i:i+B]) - L(x[i:i+B]), 1)) for i in range(0, n - B, B)
           if L(x[i:i+B]) > 30 and L(v[i:i+B]) - L(x[i:i+B]) < 5]
    print('windows under +5 dB (time, voice dB, margin):', bad or 'none'); print('voice dB under ~40 = a pause, acceptable')
else:
    fc.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[v][fx]amix=inputs=2:normalize=0:duration=first,volume={S.get('gain_db', 0)}dB,alimiter=limit=0.95[a]")
    subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
