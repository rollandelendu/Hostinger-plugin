import sys, subprocess
D = sys.argv[1]
seq = ['pz1','pz2','pz1','pz3','pz2','pz1','pz3','pz2']   # ~83 s
args=[]; f=''
for i,n in enumerate(seq): args += ['-i', f'{D}/sfx/{n}.mp3']; f += f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo[l{i}];'
n=len(seq); args += ['-stream_loop','3','-i', f'{D}/sfx/tick.mp3']
f += ''.join(f'[l{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,atrim=0:80,afade=t=in:d=1.0,afade=t=out:st=77.8:d=1.6[m];'
# countdown ticks: hook, the maths, "we don't have time"
on = "between(t,0,7.25)+between(t,22.9,41.8)+between(t,56.9,60.7)"
f += f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:80,volume=15dB,volume='if({on},1,0)':eval=frame,lowpass=f=9000[t];"
f += '[m][t]amix=inputs=2:normalize=0[a]'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+args+['-filter_complex',f,'-map','[a]',f'{D}/music.wav'],check=True)
