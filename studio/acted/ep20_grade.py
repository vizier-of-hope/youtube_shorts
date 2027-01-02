"""e20_grade.py : colour and camera work of acted episode 20"""
from e16_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.cvtColor(cv2.imread(f"/tmp/claude-0/s/943993868521/scratchpad/wan/start2/e20_{n}.png"),cv2.COLOR_BGR2RGB).astype(np.float32)
def broken(i,n,a):
    """the last lamp of the wrecked desk stutters and dies"""
    t=i/max(1,n-1); f=1-.42*(np.sin(i*2.1)*np.sin(i*.73)>.45); k=1/(1+np.exp((t-.78)/.02)); return a*(f*(.30+.70*k))
def short(i,n,a): return a*(1+.55*(np.sin(i*1.9)*np.sin(i*.61)>.62)-.12*(np.sin(i*.8)>.4))
def pressed(i,n,a):
    """the light in the cabin sinks while the switch is held"""
    t=i/max(1,n-1); return a*(1-.45/(1+np.exp(-(t-.5)/.03)))
def window(i,n,a):
    """only the tunnel is lit: the frame of the front window and the desk below stay dark"""
    h,w=a.shape[:2]; m=np.zeros((h,w),np.float32); x0,y0,x1,y1=int(.03*w),int(.18*h),int(1.2*w),int(.845*h); cv2.rectangle(m,(x0+70,y0),(x1,y1),1,-1); cv2.rectangle(m,(x0,y0+70),(x1,y1-70),1,-1)
    for y in (y0+70,y1-70): cv2.circle(m,(x0+70,y),70,1,-1)
    m=cv2.GaussianBlur(m,(0,0),7)[...,None]; l=a.mean(-1,keepdims=True); return a*m+l*np.array([.12,.14,.18],np.float32)*(1-m)
def dull(k=.72):
    """the electric blue edge light on faces and clothes becomes a dull night blue, picture by picture"""
    from e20_retouch import calmblue
    return lambda A: [calmblue(x.astype(np.float32),k).clip(0,255).astype(np.uint8) for x in A]
def greycoat(y0):
    """red specks on a grey coat below line y0 -> grey"""
    def g(x):
        a=x.astype(np.float32); k=np.clip((a[...,0]-a[...,2]-4)/10,0,1); k[:y0]*=0; k=cv2.GaussianBlur(k,(0,0),5)[...,None]; l=a.mean(-1,keepdims=True); return (a*(1-k)+l*np.array([1.03,.985,.985],np.float32)*k).clip(0,255).astype(np.uint8)
    return lambda A: [g(x) for x in A]
def andback(take,a,b):
    """only the good first half of a take, forward and then back again: a shouting mouth looks natural in both directions"""
    def go(L):
        from sr import rd
        F=rd(f"/tmp/claude-0/s/943993868521/scratchpad/wan/out/{take}.mp4")[a:b]; S=list(range(len(F)))+list(range(len(F)-2,-1,-1)); return [F[S[i%len(S)]] for i in range(len(L))]
    return go
def notuft(L):
    """a dark reflection above Bei's head looks like a knot of hair: wall colour over it"""
    R=[]
    for x in L:
        a=x.astype(np.float32); s=cv2.GaussianBlur(a,(0,0),3); k=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(k,[np.array([(226,322),(226,246),(258,206),(300,212),(322,244),(306,256),(282,262),(256,284),(240,306)])],255); F=a.copy(); r=s[214,330]
        for y in range(196,330): t=np.clip((np.arange(704)-222)/100,0,1)[:,None]; F[y]=s[y,218]*(1-t)+r*.95*t
        m=cv2.GaussianBlur(k.astype(np.float32)/255,(0,0),4)[...,None]; R.append((a*(1-m)+F*m).clip(0,255).astype(np.uint8))
    return R
def nostreak(L,y0=120,y1=860,r=5):
    """white streaks that flash over dark hair for a picture or two: where a dark spot suddenly lights up, the middle value of its neighbours in time"""
    A=np.stack([x[y0:y1] for x in L]); G=A.mean(-1); R=[x.copy() for x in L]
    for i in range(len(L)):
        a,b=max(0,i-r),min(len(L),i+r+1); m=np.percentile(A[a:b],35,axis=0); g=m.mean(-1); k=((G[i]-g>7)&(g<62)).astype(np.uint8); k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); k=cv2.GaussianBlur(cv2.dilate(k,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),2)[...,None]*(cv2.GaussianBlur((g<75).astype(np.float32),(0,0),2)[...,None]); R[i][y0:y1]=(A[i]*(1-k)+m*k).clip(0,255).astype(np.uint8)
    return R
def doorslide(cam,t0=.16,t1=.62):
    """the door of car four slides open by itself: the panel moves behind the wall, black behind it"""
    def go(L):
        s=G13.pic("door20"); h,w=s.shape[:2]; n=len(L); rng=np.random.default_rng(3); R=[]; x0,x1,y0,y1=305,493,418,866
        m=np.zeros((h,w),np.float32); cv2.fillPoly(m,[np.int32([(306,y0),(490,y0),(494,y1),(309,y1)])],1); m=cv2.GaussianBlur(m,(0,0),.8)[...,None]
        Y,X=np.mgrid[0:h,0:w].astype(np.float32); hole=np.array([5,6,8],np.float32)+np.array([30,30,32],np.float32)*np.clip((Y-800)/70,0,1)[...,None]**2*np.clip(1-np.abs(X-400)/110,0,1)[...,None]
        for i in range(n):
            t=i/(n-1); u=np.clip((t-t0)/(t1-t0),0,1); u=u*u*(3-2*u); dx=u*172+(1.2*np.sin(i*2.4) if 0<u<1 else 0)
            p=cv2.warpAffine(s,np.float32([[1,0,dx],[0,1,0]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); k=cv2.warpAffine(m[...,0],np.float32([[1,0,dx],[0,1,0]]),(w,h))[...,None]
            sh=np.clip(1-(x0+dx-X)/26,0,1)[...,None]*.0; f=hole*(1-sh)*(1-k)+p*k; f=s*(1-m)+f*m
            z,cx,cy,_=cam(i,n); M=cv2.getRotationMatrix2D((cx*w,cy*h),0,z).astype(np.float32); M[0,2]+=w/2-cx*w; M[1,2]+=h/2-cy*h
            R.append((cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101)+rng.normal(0,1.5,(h,w,1))).clip(0,255).astype(np.uint8))
        return R
    return go
def lampsoff(s):
    """the lamps in the car behind the door are out: only the first seats catch some light"""
    h,w=s.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); k=np.clip((Y-600)/260,0,1); k=k*k*(3-2*k)*.62; l=s.mean(-1,keepdims=True); d=(l*np.array([.85,1,1.2],np.float32)*.5+s*.5)
    dark=np.minimum(d,60+d*.1)*.10; return dark*(1-k[...,None])+s*np.array([.8,.9,1],np.float32)*k[...,None]
def glint(s):
    """the floor of the dark car; far back something small lies there"""
    h,w=s.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot((X-430)/300,(Y-470)/250); k=.10+.75*np.exp(-d*d*1.6); a=s*k[...,None]; c=np.zeros((h*2,w*2),np.float32); r=np.random.default_rng(4)
    q=np.array([(430+34*np.cos(t*1.3)*(1+.3*np.sin(t*2.2)),474+9*np.sin(t*1.7)+2*t) for t in np.linspace(0,5.2,60)])*2
    for i,(x,y) in enumerate(q): cv2.ellipse(c,(int(x),int(y)),(3,2),float(r.uniform(0,180)),0,360,float(r.uniform(.35,1)),-1,cv2.LINE_AA)
    c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)[...,None]; return a*(1-c*.8)+np.array([225,232,245],np.float32)*c
def twinkle(i,n,a):
    """the silver flashes as the light passes over it"""
    h,w=a.shape[:2]; t=i/(n-1); e=max(np.exp(-((t-.25)/.07)**2),.8*np.exp(-((t-.68)/.09)**2)); z=1.0+.35*t; x=w/2+(430-.6*w)*z; y=h/2+(474-.42*h)*z; x=w/2+(430-min(max(.6,.5/z),1-.5/z)*w)*z; y=h/2+(474-min(max(.42,.5/z),1-.5/z)*h)*z
    Y,X=np.mgrid[0:h,0:w].astype(np.float32); X-=x; Y-=y; f=np.exp(-np.abs(X)/26-np.abs(Y)/1.6)+np.exp(-np.abs(Y)/34-np.abs(X)/1.6)+.35*np.exp(-np.hypot(X,Y)/16); return a+np.array([215,228,250],np.float32)*(f*e)[...,None]
def shutlight(i,n,a):
    """the strip of light on the inside of the door grows narrow and is gone"""
    h,w=a.shape[:2]; t=i/(n-1); u=np.clip((t-.08)/.42,0,1); wd=(1-u*u)*330; X=np.arange(w,dtype=np.float32); k=1/(1+np.exp((np.abs(X-380)-wd)/(4+wd*.08))) if u<1 else X*0; l=a.mean(-1,keepdims=True)
    return a*(k[None,:,None]*1.15)+l*np.array([.11,.13,.17],np.float32)*(1-k[None,:,None])
def doorshade(i,n,a):
    """the light on the face sinks as the door behind closes; the blue grows dull"""
    from e20_retouch import calmblue
    t=i/(n-1); k=1/(1+np.exp(-(t-.52)/.07)); return calmblue(a.astype(np.float32),.45)*(1-.62*k)*(1+.02*np.sin(i*1.7))
GRADE={"trap20":move("trap20",slow(1.0,1.16,.46,.33),doorshade),"shen_lure":andback("nd_e20_shen_lure_11",40,64),"gu_doubt20":andback("nd_e20_gu_doubt20_12",8,48),"shen_blame":andback("nd_e20_shen_blame_11",8,40),"yu_accused20":andback("nd_e20_yu_accused20_11",8,32),"door20":doorslide(slow(1.25,1.75,.56,.5)),"black20":move("black20",slow(1.05,1.25,.5,.52),prep=lampsoff),"hole20":move("hole20",slow(1.15,1.5,.49,.45)),"shine20":move("shine20",slow(1.0,1.35,.6,.42),twinkle,prep=glint),"shut20":move("shut20",slow(1.0,1.05,.5,.5),shutlight)}
CUT={}
