"""e9_line.py : the hair correction ends softly at the neck, so the coat below has no edge; still + start2"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
import cv2,numpy as np
END=dict(yu_home=400,yu_away=400,yu_yield=760,yu_name9=800,yu_heart=640,yu_three=560,yu_done=700,gu_search=560,shen_rules=600,shen_soft=560,shen_white=900,shen_look=900,bei_sister=700)
R2=lambda p: cv2.imread(p)[:,:,::-1].astype(np.float32)
for n,y in END.items():
    o=R2(W+f"still_orig/e9_{n}.png"); s=R2(W+f"still/e9_{n}.png"); b=neutral(o)
    if n in("yu_name9","gu_search"): b=b*np.array([1.02,1,.93],np.float32)
    w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]
    t=b*(1-w)+s*w
    if n=="shen_soft": t[:560]=s[:560]
    for p in (W+f"still/e9_{n}.png",W+f"start2/e9_{n}.png"):
        a=R2(p); r=a+(t-s); cv2.imwrite(p,r.clip(0,255).astype(np.uint8)[:,:,::-1])
    e=np.abs(np.diff(t[812:828].mean((1,2)))).max(); e0=np.abs(np.diff(s[812:828].mean((1,2)))).max(); print(n,"edge",round(float(e0),2),"->",round(float(e),2))
for n in("yu_name9","tao_kill"): cv2.imwrite(W+f"start2/e9_{n}.png",cv2.imread(W+f"still/e9_{n}.png"))
L=[cv2.resize(cv2.imread(W+f"start2/e9_{n}.png"),(352,640),interpolation=cv2.INTER_AREA) for n in("yu_home","yu_away","yu_yield","yu_name9","yu_three","yu_done","tao_kill")]
cv2.imwrite(W+"x14.jpg",np.hstack(L),[1,92])
