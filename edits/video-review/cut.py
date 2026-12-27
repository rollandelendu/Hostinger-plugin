import json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
S=json.load(open('segs.json')); SRC='src/vr.mov'; R='30000/1001'; FPS=30000/1001
os.makedirs('seg',exist_ok=True)
def run(g):
    n,s,e=g; s=round(s*FPS)/FPS; k=round((e-s)*FPS); d=k/FPS
    out=f'seg/{n}.mov'
    if os.path.exists(out): return
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',f'{s:.6f}','-t',f'{d+0.5:.3f}','-i',SRC,'-frames:v',str(k),
      '-filter_complex',f"[0:v]scale=1080:1920,setsar=1[v];[0:a]atrim=0:{d:.6f},asetpts=PTS-STARTPTS,apad=whole_dur={d:.6f},afade=t=in:d=0.012,afade=t=out:st={d-0.012:.4f}:d=0.012,aformat=channel_layouts=stereo[a]",
      '-map','[v]','-map','[a]','-map_metadata','-1','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-threads','3',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r',R,'-c:a','pcm_s16le','-ar','48000',out],check=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(run,S))
print('done',len(S))
