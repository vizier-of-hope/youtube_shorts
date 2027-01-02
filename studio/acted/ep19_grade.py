"""e19_grade.py : colour and camera work of acted episode 19"""
from e16_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.cvtColor(cv2.imread(f"/tmp/claude-0/s/943993868521/scratchpad/wan/start2/e19_{n}.png"),cv2.COLOR_BGR2RGB).astype(np.float32)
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
    from e19_retouch import calmblue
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
def lightsout(i,n,a):
    """one flicker, then the lamps die from the far end to the front"""
    t=i/max(1,n-1); f=1-.6*np.exp(-((t-.12)/.03)**2); H,W=a.shape[:2]
    Y,X=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(X-640*W/704,Y-620*H/1280)/(W/704); R=30*(1200/30)**np.clip((t-.25)/.5,0,1) if t>.25 else 0
    d=1/(1+np.exp(-(R-r)/(18+.12*r)))[...,None]; cold=a.mean(-1,keepdims=True)*np.array([.075,.095,.13],np.float32)+a*.03
    return (a*(1-d)+cold*d)*f
GRADE={"shen_back19":move("shen_back19",slow(1.0,1.07,.5,.4)),"eyes19":move("eyes19",slow(1.0,1.16,.5,.5)),"phone19":move("phone19",slow(1.02,1.12,.53,.45)),"dark19":move("dark19",slow(1.02,1.08,.8,.49),lightsout),"listen19":andback("nd_e19_listen19_11",8,31),"tao_listen19":andback("nd_e19_tao_listen19_11",8,38),"yu_heard19":andback("nd_e19_yu_heard19_11",8,58)}
CUT={}
