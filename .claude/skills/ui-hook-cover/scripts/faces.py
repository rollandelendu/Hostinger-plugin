"""Contact sheet of face crops every 1.5 s, to pick the frame with the strongest expression.
usage: faces.py video.mov out.jpg [crop x y w h]   (default crop 240 600 600 700 = face of a 1080x1920 talking head)"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
x, y, w, h = (sys.argv[3:7] if len(sys.argv) > 6 else (240, 600, 600, 700))
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
d = tempfile.mkdtemp(); ts = [round(0.5 + 1.5 * i, 1) for i in range(int((dur - 0.5) / 1.5) + 1)]
for t in ts:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', f'crop={w}:{h}:{x}:{y},scale=150:175', f'{d}/{t}.jpg'])
S = Image.new('RGB', (1500, 195 * ((len(ts) + 9) // 10)), 'white')
for i, t in enumerate(ts):
    if os.path.exists(f'{d}/{t}.jpg'):
        S.paste(Image.open(f'{d}/{t}.jpg'), ((i % 10) * 150, (i // 10) * 195))
        ImageDraw.Draw(S).text(((i % 10) * 150 + 3, (i // 10) * 195 + 177), str(t), fill='black')
S.save(out)
