# matte.py : person(rgb uint8) -> 0..1 mask of the people in the picture (MODNet, 2 threads so the generator keeps its speed)
import numpy as np,cv2,openvino as ov
import threading
_M=None; _L=threading.Lock()
def person(a,side=768):
    global _M
    h,w=a.shape[:2]
    with _L:
      if _M is None: c=ov.Core(); _M=c.compile_model(c.read_model('/tmp/claude-0/s/943993868521/scratchpad/wan/modnet.onnx'),'CPU',{'INFERENCE_NUM_THREADS':2})
    k=side/max(h,w); W,H=max(32,round(w*k/32)*32),max(32,round(h*k/32)*32); x=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1
    with _L: y=np.array(_M([x.transpose(2,0,1)[None]])[0][0,0])
    return cv2.resize(y,(w,h),interpolation=cv2.INTER_LINEAR).clip(0,1)
