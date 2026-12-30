import sys, subprocess, os, hashlib, json
from cuts import cuts
v = sys.argv[1]; os.makedirs(f'v{v}/seg', exist_ok=True)
L = []
for i, cut in enumerate(cuts(v)):
    (a, b, clip, s, sp, z0, z1, (cx, cy)) = cut
    d = b - a; out = f'segc/{hashlib.md5(json.dumps(cut).encode()).hexdigest()[:12]}.mp4'; L.append(out)
    if os.path.exists(out): continue
    N = max(1, round(d*30)-1)
    Z = f"({z0}+({z1}-{z0})*on/{N})"
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps=30,scale=2160:3840,zoompan=z='{Z}':d=1:s=1080x1920:fps=30:"
          f"x='max(0,min(iw-iw/zoom,{cx*2}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,{cy*2}-ih/zoom/2))',setsar=1,format=yuv420p")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s),'-t',str(d*sp+0.2),'-i',f'src/IMG_{clip}.MOV','-an','-vf',vf,
                    '-t',f'{d:.4f}','-r','30','-c:v','libx264','-crf','15','-preset','fast',out], check=True)
open(f'v{v}/list.txt','w').write(''.join(f"file '../{x}'\n" for x in L))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',f'v{v}/list.txt','-i','vo_t.wav',
                '-filter_complex','[1:a]apad=whole_dur=79.3[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','pcm_s16le','-t','79.3',f'v{v}/broll.mov'],check=True)
print(v, subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v{v}/broll.mov']).decode().strip())
