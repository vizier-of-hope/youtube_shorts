"""colour corrections of acted episode 12: NAME -> function on the list of frames; the tools are those of episodes 5 to 11"""
from e11_grade import *
W0="/tmp/claude-0/s/943993868521/scratchpad/wan/"
def push(name,z0=1.0,z1=1.09,cx=.5,cy=.78):
    """the start picture itself with a slow push in: filmed candles light themselves"""
    def go(L):
        s=cv2.imread(W0+f"start2/e12_{name}.png")[:,:,::-1].astype(np.float32); h,w=s.shape[:2]; R=[]; rng=np.random.default_rng(3)
        for i in range(len(L)): t=i/24; z=z0+(z1-z0)*i/(len(L)-1); M=np.float32([[z,0,(1-z)*cx*w],[0,z,(1-z)*cy*h]]); a=cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); R.append((a*(.94+.09*i/len(L))+rng.normal(0,1.5,(h,w,1))).clip(0,255).astype(np.uint8))
        return R
    return go
def redcoat(L):
    """the faded coat around the cake as deep red as in the other shots; the shiny ribbon and the warm lights stay"""
    R=[]
    for a in L:
        q=a.astype(np.float32); r,g,b=q[...,0],q[...,1],q[...,2]; m=np.clip((r-g-14)/14,0,1)*np.clip((b-g+10)/10,0,1)*np.clip((175-r)/25,0,1); m=blur(m.astype(np.float32),1.5)[...,None]; l=q.mean(-1); R.append(mix(q,np.stack([r*1.08,g*.42,b*.45],-1),m))
    return R
def screen(P,sig=26):
    """a phone screen without signs: only its soft colours"""
    def go(L):
        R=[]; m=np.zeros(L[0].shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(P)],255); f=(m/255.).astype(np.float32); d=cv2.GaussianBlur(f,(0,0),sig)[...,None]+1e-3; e=cv2.GaussianBlur(f,(0,0),1.6)[...,None]
        for a in L: q=a.astype(np.float32); R.append(mix(q,cv2.GaussianBlur(q*f[...,None],(0,0),sig)/d,e))
        return R
    return go
def quiet(box,f=24):
    """a solid wall over which lights glide: the wall as it looks most of the time"""
    def go(L):
        x0,y0,x1,y1=box; M=np.median(np.stack([a[y0:y1,x0:x1] for a in L]),0).astype(np.float32); h,w=M.shape[:2]; k=np.ones((h,w),np.float32); r=np.linspace(0,1,f,dtype=np.float32); k[:f]*=r[:,None]; k[-f:]*=r[::-1,None]; k[:,-f:]*=r[::-1]
        for i,a in enumerate(L): a=a.copy(); a[y0:y1,x0:x1]=mix(a[y0:y1,x0:x1].astype(np.float32),M,k[...,None]); L[i]=a
        return L
    return go
def skin(P,col=42,k=.85):
    """soft skin inside P (the pores of a hard lit close-up); edges stay"""
    def go(L):
        m=np.zeros(L[0].shape[:2],np.uint8); [cv2.fillPoly(m,[np.int32(p)],255) for p in P]; m=blur((m/255.).astype(np.float32),12)[...,None]*k
        return [mix(a.astype(np.float32),cv2.bilateralFilter(cv2.medianBlur(a,7),13,col,9).astype(np.float32),m) for a in L]
    return go
GRADE={"yu_ear12":skin([[(100,520),(200,500),(330,480),(395,470),(400,640),(330,680),(330,760),(240,790),(180,720),(110,640)],[(500,500),(640,480),(680,560),(650,760),(600,800),(530,690)]]),"yu_which12":quiet((0,560,172,860)),"yu_night12":screen([(338,988),(704,940),(704,1078),(508,1100)]),"plates12":push("plates12"),"cake12":redcoat}
