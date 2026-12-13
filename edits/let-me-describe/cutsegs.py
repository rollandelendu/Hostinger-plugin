import subprocess
from concurrent.futures import ThreadPoolExecutor
FPS=24000/1001
S=[tuple(map(float,l.split())) for l in open('segs.txt') if l.strip()]
def run(k):
    s,e=S[k]; s=round(s*FPS)/FPS; n=round((e-s)*FPS); d=n/FPS   # whole frames, audio exactly the same length
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',f'{s:.6f}','-i','src/raw.mov','-frames:v',str(n),
      '-filter_complex',f"[0:v]scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p[v];"
      f"[0:a]atrim=0:{d:.6f},asetpts=PTS-STARTPTS,apad=whole_dur={d:.6f},afade=t=in:d=0.01,afade=t=out:st={d-0.012:.4f}:d=0.012[a]",
      '-map','[v]','-map','[a]','-map_metadata','-1','-c:v','libx264','-crf','20','-preset','medium','-threads','3',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r','24000/1001',
      '-c:a','pcm_s16le','-ar','48000',f'segq/s{k+1:02d}.mov'],check=True)
    return k
import os; os.makedirs('segq',exist_ok=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(run,range(len(S))))
open('list2.txt','w').write(''.join(f"file 'segq/s{k+1:02d}.mov'\n" for k in range(len(S))))
