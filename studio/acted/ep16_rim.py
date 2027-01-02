"""e16_rim.py : the blue edge light on the old man's face in the tea house becomes a dim warm one"""
import cv2,numpy as np; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"
for n in ("qin_ill",):
    p=W+f"start2/e16_{n}.png"; a=cv2.imread(W+f"e16_{n}_rim0.png").astype(np.float32); b,g,r=a[...,0],a[...,1],a[...,2]
    m=np.clip((b-r-2)/22,0,1); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),4)[...,None]; h,w=m.shape[:2]; m=m*np.clip((.47*h-np.arange(h,dtype=np.float32))/40,0,1)[:,None,None]; l=a.mean(-1,keepdims=True)
    a=a*(1-m)+np.minimum(l,26+l*.32)*np.array([.80,.95,1.2],np.float32)*m; cv2.imwrite(p,a.clip(0,255))
