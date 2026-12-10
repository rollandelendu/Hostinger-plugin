"""Cut him out of a frame with BiRefNet-lite (ONNX, CPU). Writes mask.png, cutout.png and maskchk.jpg (on green).
usage: cutout.py frame.png out_dir
The model (224 MB) is downloaded once to ~/.cache/ui-hook-cover/birefnet.onnx from huggingface.co."""
import os, subprocess, sys
import numpy as np, onnxruntime as ort
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
model = os.path.expanduser('~/.cache/ui-hook-cover/birefnet.onnx')
if not os.path.exists(model):
    os.makedirs(os.path.dirname(model), exist_ok=True)
    subprocess.run(['curl', '-sSL', '-o', model, 'https://huggingface.co/onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx'], check=True)
s = ort.InferenceSession(model, providers=['CPUExecutionProvider']); inp = s.get_inputs()[0].name
im = Image.open(src).convert('RGB'); W, H = im.size
x = np.asarray(im.resize((1024, 1024), Image.BICUBIC)).astype(np.float32) / 255
x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
m = 1 / (1 + np.exp(-s.run(None, {inp: x})[-1][0, 0]))
M = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); M.save(f'{out}/mask.png')
c = im.copy(); c.putalpha(M); c.save(f'{out}/cutout.png')
chk = Image.new('RGB', (W, H), (0, 200, 0)); chk.paste(im, (0, 0), M); chk.resize((W // 2, H // 2)).save(f'{out}/maskchk.jpg')
