"""vfill.py FILE X0 Y0 X1 Y1 : fills a box from the lines above and below it (walls and upright poles stay whole)"""
import sys,cv2,numpy as np
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:]); a=cv2.imread(f).astype(np.float32); t=a[y0-14:y0,x0:x1].mean(0); b=a[y1:y1+14,x0:x1].mean(0); k=np.linspace(0,1,y1-y0)[:,None,None]; p=t*(1-k)+b*k+np.random.default_rng(1).normal(0,1.5,(y1-y0,x1-x0,1))
m=np.zeros(a.shape[:2],np.float32); m[y0+4:y1-4,x0+4:x1 if x1>=a.shape[1] else x1-4]=1; m=cv2.GaussianBlur(m,(0,0),3)[...,None]; q=a.copy(); q[y0:y1,x0:x1]=p; cv2.imwrite(f,(a*(1-m)+q*m).clip(0,255).astype(np.uint8))
