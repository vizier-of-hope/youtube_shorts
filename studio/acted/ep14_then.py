"""e14_then.py : clears the bright reflection lines from the window in the painted start picture of yu_then14 (they glided over her face)"""
import cv2,numpy as np
S="/tmp/claude-0/s/943993868521/scratchpad/"; a=cv2.imread(S+"t2/gen/e14_yu_then14.png").astype(np.float32); H,W=1280,704
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32([(-20,185),(196,185),(184,240),(180,300),(182,350),(204,420),(204,480),(212,560),(225,610),(-20,640)])],255); e=cv2.GaussianBlur((m/255.).astype(np.float32),(0,0),4)[...,None]
hair=cv2.GaussianBlur(((a.mean(-1)<34)&(np.mgrid[:H,:W][1]>150)).astype(np.float32),(0,0),1.2)[...,None]; e=e*(1-hair)
c=np.median(a[400:520,20:140].reshape(-1,3),0); a=a*(1-e)+(c+np.random.default_rng(2).normal(0,1.2,(H,W,1)))*e
cv2.imwrite(S+"wan/start2/e14_yu_then14.png",a.clip(0,255).astype(np.uint8))
