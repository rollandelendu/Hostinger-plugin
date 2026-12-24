import onnxruntime as ort,numpy as np,cv2,sys
o=ort.SessionOptions();o.intra_op_num_threads=3
s=ort.InferenceSession('models/modnet.onnx',o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
cap=cv2.VideoCapture('src/A.mov');f=0
while True:
    ok,fr=cap.read()
    if not ok:break
    x=cv2.resize(fr,(384,672),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/127.5-1
    m=s.run(None,{n:x.transpose(2,0,1)[None]})[0][0,0]
    cv2.imwrite(f'matte/m{f:05d}.png',(m.clip(0,1)*255).astype(np.uint8)); f+=1
    if f%300==0: print(f,flush=True)
print('done',f)
