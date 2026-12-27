# cardaudio.py card.mov out.mov t_play gain_db a1 b1 [a2 b2 ...]  -> same video, audio = silence(t_play) + clip parts (+pad to video length)
import sys, subprocess
C, OUT, TP, G = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); R = list(map(float, sys.argv[5:]))
P = list(zip(R[0::2], R[1::2]))
vd = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', C], capture_output=True, text=True).stdout)
args = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', C]
for a, b in P: args += ['-ss', f'{a:.3f}', '-t', f'{b-a:.3f}', '-i', 'ig/jh.mp4']
fc = f"anullsrc=r=48000:cl=stereo:d={TP:.4f}[s];" + ''.join(
    f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,volume={G}dB,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02:.3f}:d=0.02[p{i}];" for i, (a, b) in enumerate(P))
fc += '[s]' + ''.join(f'[p{i}]' for i in range(len(P))) + f"concat=n={len(P)+1}:v=0:a=1,apad[a]"
subprocess.run(args + ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'pcm_s16le', '-t', f'{vd:.6f}', OUT], check=True)
