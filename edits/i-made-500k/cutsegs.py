import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S=[tuple(map(float,l.split())) for l in open('segs.txt') if l.strip()]
def run(k):
    a,b=S[k]; d=round(b-a,3)
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',str(a),'-i','src/raw.mov','-t',str(d),'-filter_complex',
      f"[0:v]scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p[v];[0:a]afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[a]",
      '-map','[v]','-map','[a]','-map_metadata','-1','-c:v','libx264','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-preset','medium','-threads','4','-c:a','pcm_s16le',f'segp/s{k+1}.mov'],check=True)
    return k
with ThreadPoolExecutor(3) as ex: print(list(ex.map(run,range(len(S)))))
open('list.txt','w').write(''.join(f"file 'segp/s{k+1}.mov'\n" for k in range(len(S))))
