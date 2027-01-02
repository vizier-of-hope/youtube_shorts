import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *; from sr import rd as film
a=film(W+"out/E9S_yu_home.mp4")[-1].astype(np.float32); cv2.imwrite(W+"still_orig/e9_yu_home.png",a[:,:,::-1].astype(np.uint8))
a=neutral(plain(a,[(40,100),(106,104),(102,168),(28,162)]))
H=[(300,250),(318,205),(370,184),(440,184),(500,210),(535,260),(546,330),(535,390),(575,430),(602,500),(606,610),(600,602),(566,545),(535,488),(505,462),(499,400),(480,345),(465,400),(449,408),(420,385),(385,325),(352,250),(330,222)]
l=a.mean(-1,keepdims=True); s=a[...,0]-a[...,2]; n=(l*.52+4)*np.array([.99,.98,1.03],np.float32); m=poly(a,[H],2.5)*soft(np.clip((62-s)/14,0,1)*np.clip((150-l[...,0])/22,0,1),1.0); a=a*(1-m)+n*m
C=[(505,478),(560,540),(640,660),(645,800),(620,1190),(560,1210),(480,1280),(165,1280),(165,1130),(210,1050),(240,700),(265,650),(350,560),(330,700),(400,680)]
m=poly(a,[C],3)*.9; g=a*np.array([.80,.80,.81],np.float32); a=a*(1-m)+g*m
for p in ("still","start2"): cv2.imwrite(W+p+"/e9_yu_home.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
b=a.clip(0,255).astype(np.uint8)[:,:,::-1]; cv2.imwrite(W+"x14.jpg",np.hstack([b,cv2.resize(b[150:650,200:660],(1178,1280),interpolation=cv2.INTER_CUBIC)]),[1,90])
