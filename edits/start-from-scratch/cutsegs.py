# Frame-exact cut. Video: whole frames at 30 fps. Audio: no processing, only a 10 ms fade at each
# cut point to stop clicks, trimmed/padded to exactly the video length so lip sync cannot drift.
import subprocess, os
from concurrent.futures import ThreadPoolExecutor
FPS=30
S=[tuple(map(float,l.split())) for l in open('segs.txt') if l.strip()]
def run(k):
    s,e=S[k]; s=round(s*FPS)/FPS; n=round((e-s)*FPS); d=n/FPS
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',f'{s:.6f}','-i','src/raw.mov','-frames:v',str(n),
      '-filter_complex',f"[0:a]atrim=0:{d:.6f},asetpts=PTS-STARTPTS,apad=whole_dur={d:.6f},afade=t=in:d=0.01,afade=t=out:st={d-0.01:.4f}:d=0.01[a]",
      '-map','0:v','-map','[a]','-map_metadata','-1','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-threads','3',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r','30',
      '-c:a','pcm_s16le','-ar','44100',f'seg/s{k+1:02d}.mov'],check=True)
os.makedirs('seg',exist_ok=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(run,range(len(S))))
open('list.txt','w').write(''.join(f"file 'seg/s{k+1:02d}.mov'\n" for k in range(len(S))))
