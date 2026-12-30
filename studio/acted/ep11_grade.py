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
GRADE={"yu_unchanged":steel((250,0,420,205),(572,0,704,380)),"zhou_state":keyed(ZHOU,silver),"tao_state":noviolet((255,560,560,880))}
