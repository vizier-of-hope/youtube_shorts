"""peek.py OUT FILE FRAME.. : single pictures of a long film, without loading the film"""
import sys,cv2,numpy as np
o,f=sys.argv[1:3]; c=cv2.VideoCapture(f); R=[]
for k in map(int,sys.argv[3:]):
    c.set(cv2.CAP_PROP_POS_FRAMES,k); ok,x=c.read(); x=cv2.resize(x,(300,533)); cv2.putText(x,str(k),(6,525),0,.7,(0,255,255),2); R.append(x)
while len(R)%8: R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+8]) for i in range(0,len(R),8)]))
