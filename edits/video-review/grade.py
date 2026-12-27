import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
L='grade/look.cube'
def run(n):
    o=f'segG/{n}.mov'
    if os.path.exists(o): return
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'seg/{n}.mov','-vf',f'lut3d={L}:interp=tetrahedral','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','copy',o],check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(run,[n for n,_,_ in json.load(open('segs.json'))]))
