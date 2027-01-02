"""colour corrections of acted episode 11: NAME -> function on the list of frames; the tools are those of episodes 5 to 10"""
from e10_grade import *
def steel(*boxes,k=(.98,.98,1.02),lo=8):
    """gold or brass (hanging straps, poles) inside the boxes becomes steel; the boxes hold no skin"""
    def go(L):
        R=[]
        for a in L:
            a=a.copy()
            for x0,y0,x1,y1 in boxes:
                h,w=y1-y0,x1-x0; W=np.ones((h,w),np.float32); r=np.linspace(0,1,12,dtype=np.float32)
                if y0>0: W[:12]*=r[:,None]
                if y1<a.shape[0]: W[-12:]*=r[::-1,None]
                if x0>0: W[:,:12]*=r
                if x1<a.shape[1]: W[:,-12:]*=r[::-1]
                q=a[y0:y1,x0:x1].astype(np.float32); b=blur(q,1.2); m=blur(np.clip((b[...,0]-b[...,2]-lo)/10,0,1),1.2)*W; l=(q@np.array([.3,.59,.11],np.float32))[...,None]; a[y0:y1,x0:x1]=mix(q,l*np.array(k,np.float32),m[...,None])
            R.append(a)
        return R
    return go
def rs(P,n=40):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.linspace(0,d[-1],n); return np.c_[np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])]
def keyed(keys,change,feather=5.0):
    """an area drawn by hand in a few frames and moved evenly between them; keys: frame -> (outer line, inner line)"""
    K=sorted(keys); Q={k:np.r_[rs(keys[k][0]),rs(keys[k][1])] for k in K}
    def go(L):
        R=[]
        for i,a in enumerate(L):
            j=max([k for k in K if k<=i]); n=min([k for k in K if k>=i] or [K[-1]]); u=0 if n==j else (i-j)/(n-j); P=Q[j]*(1-u)+Q[n]*u; m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[np.round(P*8).astype(np.int32)],255,cv2.LINE_AA,3); q=a.astype(np.float32); l=(q@np.array([.3,.59,.11],np.float32))[...,None]; c,w=change(q,l); R.append(mix(q,c,(blur(m/255.,feather)*blur(w,1.0))[...,None]))
        return R
    return go
def silver(q,l): d=blur(q[...,0]-q[...,2],1.5); return (l*1.02+4)*np.array([1.045,1.0,.945],np.float32),np.clip((d-3)/8,0,1)*np.clip((112-d)/20,0,1)*.92
ZHOU={0:([(232,440),(228,380),(232,340),(255,300),(300,268),(350,254),(400,256),(440,275),(480,310),(500,350),(505,400),(495,440)],[(480,440),(468,400),(465,365),(440,350),(400,345),(365,350),(330,358),(300,370),(285,400),(275,450),(262,470)]),
18:([(240,470),(232,400),(235,350),(260,310),(300,280),(350,264),(410,262),(450,280),(490,320),(510,370),(512,420),(505,465)],[(490,460),(480,410),(470,385),(440,378),(400,375),(370,370),(330,385),(305,405),(296,450),(285,490)]),
36:([(240,500),(236,430),(232,380),(250,335),(300,298),(350,290),(400,288),(450,300),(490,330),(515,375),(518,430),(512,490)],[(495,490),(490,430),(480,415),(440,410),(400,405),(370,405),(330,420),(305,435),(300,470),(285,520)])}
def noviolet(box,k=(1.14,.98,.86)):
    """a violet or blue cast on skin and a cream collar goes back to warm lamp light"""
    def go(L):
        x0,y0,x1,y1=box; R=[]; h,w=y1-y0,x1-x0; r=np.linspace(0,1,30,dtype=np.float32); W=np.ones((h,w),np.float32); W[:30]*=r[:,None]; W[-30:]*=r[::-1,None]; W[:,:30]*=r; W[:,-30:]*=r[::-1]
        for a in L: a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); b=blur(q,3.0); m=blur(np.clip((b[...,2]-b[...,1]+2)/12,0,1)*np.clip((30-(b[...,0]-b[...,2]))/22,0,1),2.5)*W; l=(q@np.array([.3,.59,.11],np.float32))[...,None]; a[y0:y1,x0:x1]=mix(q,l*np.array(k,np.float32),m[...,None]); R.append(a)
        return R
    return go
def calm(k0,k1,z1=1.06,cx=.5,cy=.45):
    """an empty room: clouds drift over the wall of the filmed take, so the mean of its clean frames k0..k1 stays and the camera moves in slowly; the lamp swings its light very little"""
    def go(L):
        s=np.mean([f.astype(np.float32) for f in L[k0:k1]],0); b=blur(s,1.4); s=s+(s-b)*.7; h,w=s.shape[:2]; R=[]; rng=np.random.default_rng(4); n=len(L)
        for i in range(n):
            t=i/24; u=i/(n-1); u=u*u*(3-2*u)*.4+u*.6; z=1+(z1-1)*u; M=np.float32([[z,0,(1-z)*cx*w],[0,z,(1-z)*cy*h]]); a=cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); g=cv2.GaussianBlur(rng.normal(0,3.2,(h,w)).astype(np.float32),(0,0),.7)[...,None]; R.append((a*(1+.012*np.sin(t*2.1)+.006*np.sin(t*5.3+1))+g).clip(0,255).astype(np.uint8))
        return R
    return go
def nobead(box,n=9,lo=3):
    """a thin bright line on the edge of the nose disappears; larger light stays"""
    def go(L):
        x0,y0,x1,y1=box; R=[]; h,w=y1-y0,x1-x0; r=np.linspace(0,1,10,dtype=np.float32); W=np.ones((h,w),np.float32); W[:10]*=r[:,None]; W[-10:]*=r[::-1,None]; W[:,:10]*=r; W[:,-10:]*=r[::-1]; E=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
        for a in L: a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); l=q.mean(-1); th=np.clip(l-cv2.morphologyEx(l,cv2.MORPH_OPEN,E)-lo,0,None); o=cv2.morphologyEx(q,cv2.MORPH_OPEN,E); m=blur(np.clip(th/7,0,1),.8)*W; a[y0:y1,x0:x1]=mix(q,blur(o,1.0),m[...,None]); R.append(a)
        return R
    return go
def teeth(box,dim=.78,sig=(6.0,1.8),red=19):
    """uneven teeth in an open mouth: what is hardly red between the lips becomes soft from side to side and lies in the shadow of the mouth; lips and skin stay. box: only the mouth"""
    def go(L):
        x0,y0,x1,y1=box; R=[]; E=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)); h,w=y1-y0,x1-x0; r=np.linspace(0,1,10,dtype=np.float32); W=np.ones((h,w),np.float32); W[:10]*=r[:,None]; W[-10:]*=r[::-1,None]; W[:,:10]*=r; W[:,-10:]*=r[::-1]
        for a in L:
            a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); b=blur(q,1.3); k=((b[...,0]-b[...,1]<red)&(b.mean(-1)<108)).astype(np.uint8); k=cv2.morphologyEx(cv2.morphologyEx(k,cv2.MORPH_OPEN,E),cv2.MORPH_CLOSE,E); m=blur(k.astype(np.float32),1.4)*W; f=k.astype(np.float32)[...,None]
            g=cv2.GaussianBlur(q*f,(0,0),sigmaX=sig[0],sigmaY=sig[1])/(cv2.GaussianBlur(f,(0,0),sigmaX=sig[0],sigmaY=sig[1]).reshape(h,w,1)+1e-3); a[y0:y1,x0:x1]=mix(q,(g*.78+q*.22)*dim,m[...,None]); R.append(a)
        return R
    return go
def sheen(q,l): d=blur(q[...,0]-q[...,2],1.5); return q*.5+5,np.clip((34-d)/10,0,1)*np.clip((l[...,0]-22)/16,0,1)
LOCK11=[(362,192),(385,177),(430,172),(470,190),(490,240),(482,290),(452,312),(425,287),(400,257),(376,228)]
GRADE={"yu_unchanged":steel((250,0,420,205),(572,0,704,380)),"zhou_state":keyed(ZHOU,silver),"tao_state":noviolet((255,560,560,880)),"room11":calm(3,24),"yu_true":chain(nobead((305,575,356,670)),teeth((338,690,486,778))),"yu_notrules":keyed({0:(LOCK11[:5],LOCK11[5:])},sheen,4.0)}
