"""e13_hair.py : darkens Cheng Bei's hair in the painted start picture of bei_say (the film light turned it brown)"""
import sys; sys.path.insert(0,"/tmp/claude-0/s/943993868521/scratchpad/wan")
from e13_retouch import *
G="/tmp/claude-0/s/943993868521/scratchpad/t2/gen/e13_bei_say.png"; P="/tmp/claude-0/s/943993868521/scratchpad/wan/start2/e13_bei_say.png"
a=cv2.imread(G)[:,:,::-1].astype(np.float32); l=a.mean(-1,keepdims=True); y,x=np.mgrid[:1280,:704]
E=((((x-355)/330.)**2+((y-300)/215.)**2)<1)&~((((x-350)/235.)**2+((y-600)/205.)**2)<1)
E=soft(E.astype(np.float32),18); E=E if E.ndim==3 else E[...,None]; d=np.clip((105-l)/45,0,1); m=E*d
b=(a*(1-m)+(l*.72*np.array([1,.99,1.02],np.float32))*m).clip(0,255).astype(np.uint8); cv2.imwrite(P,b[:,:,::-1])
