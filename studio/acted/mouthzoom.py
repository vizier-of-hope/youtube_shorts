"""mouthzoom.py OUT W PATH:x0,y0,x1,y1:k0-k1-step .. : every mouth picture of a finished clip or take, large"""
import sys,cv2,numpy as np
out,W=sys.argv[1],int(sys.argv[2]); R=[]
for s in sys.argv[3:]:
    p,b,k=s.split(":"); x0,y0,x1,y1=map(int,b.split(",")); a,e,st=map(int,k.split("-")); c=cv2.VideoCapture(p); F=[]
    while 1:
        o,f=c.read()
        if not o: break
        F.append(f)
    L=[]
    for i in range(a,min(e,len(F)-1)+1,st): g=cv2.resize(F[i][y0:y1,x0:x1],(W,int((y1-y0)*W/(x1-x0))),interpolation=3); cv2.putText(g,str(i),(4,18),0,.55,(0,255,255),1); L.append(g)
    n=2400//W
    while len(L)%n: L.append(L[0]*0)
    R+= [np.hstack(L[i:i+n]) for i in range(0,len(L),n)]
w=max(r.shape[1] for r in R); cv2.imwrite(out,np.vstack([np.pad(r,((0,0),(0,w-r.shape[1]),(0,0))) for r in R]))
