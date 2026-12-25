# Frame-accurate cut of the GRADED file. Audio untouched (10 ms fades at joins), x264 crf17, BT.709.
# usage: cutsegs.py graded.mov segs.txt out.mov [offset_s]
#   segs.txt holds source times measured on the file you transcribed. If you transcribed the raw and cut the graded,
#   pass the offset (graded = raw + offset), found by audio cross-correlation (see SKILL.md). Frame rate is read from the file.
import subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
SRC, SEGS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; OFF = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout.strip()
n_, _, d_ = r.partition('/'); FPS = float(n_) / float(d_ or 1)
S = [tuple(map(float, l.split()[:2])) for l in open(SEGS) if l.strip()]
os.makedirs('segs_out', exist_ok=True)
def run(k):
    s, e = S[k]; s += OFF; e += OFF; s = round(s * FPS) / FPS; n = round((e - s) * FPS); d = n / FPS
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-ss', f'{s:.6f}', '-i', SRC, '-frames:v', str(n),
      '-filter_complex', f"[0:a]atrim=0:{d:.6f},asetpts=PTS-STARTPTS,apad=whole_dur={d:.6f},afade=t=in:d=0.01,afade=t=out:st={d-0.01:.4f}:d=0.01[a]",
      '-map', '0:v', '-map', '[a]', '-map_metadata', '-1', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-threads', '3',
      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-r', r,
      '-c:a', 'pcm_s16le', '-ar', '48000', f'segs_out/s{k+1:02d}.mov'], check=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(run, range(len(S))))
open('segs_out/list.txt', 'w').write(''.join(f"file 's{k+1:02d}.mov'\n" for k in range(len(S))))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'segs_out/list.txt', '-c', 'copy', OUT], check=True)
