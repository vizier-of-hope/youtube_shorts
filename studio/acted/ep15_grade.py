"""e15_grade.py : colour and camera work of acted episode 15"""
from e13_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.cvtColor(cv2.imread(f"/tmp/claude-0/s/943993868521/scratchpad/wan/start2/e15_{n}.png"),cv2.COLOR_BGR2RGB).astype(np.float32)
def lightsout(i,n,a):
    """two flickers, then the lamps die from the far end to the front"""
    t=i/max(1,n-1); f=1-.55*np.exp(-((t-.10)/.022)**2)-.7*np.exp(-((t-.2)/.022)**2); H,W=a.shape[:2]
    Y,X=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(X-512*W/704,Y-652*H/1280)/(W/704); R=30*(1200/30)**np.clip((t-.3)/.55,0,1) if t>.3 else 0
    d=1/(1+np.exp(-(R-r)/(18+.12*r)))[...,None]; cold=a.mean(-1,keepdims=True)*np.array([.075,.095,.13],np.float32)+a*.03
    return (a*(1-d)+cold*d)*f
def paleskin(s):
    """the neck and hand of the chain picture get the pale skin of Dr Shen; blue glare in the hair turns grey"""
    l=s.mean(-1,keepdims=True); d=s[...,0]-s[...,2]; b=s[...,2]-s[...,0]; Y,X=np.mgrid[0:s.shape[0],0:s.shape[1]]; k=((X>130)&(X<610)&((Y<820)|((X>80)&(Y>700)))).astype(np.float32)
    m=cv2.GaussianBlur(np.clip((d-20)/16,0,1)*k,(0,0),5)[...,None]; q=255*(l/255)**.64; t=q+(s-l)*.62*(q/np.maximum(l,8))**.35; g=cv2.GaussianBlur(np.clip((b-8)/14,0,1).astype(np.float32),(0,0),3)[...,None]
    s=s*(1-m)+(t*np.array([.985,1.0,1.02],np.float32))*m; return s*(1-g)+s.mean(-1,keepdims=True)*.8*g
def night(k=.6): return lambda L:[(a.astype(np.float32)*k*np.array([.86,.96,1.1],np.float32)).clip(0,255).astype(np.uint8) for a in L]
def passer(L):
    """a black person, close and out of focus, walks past the window of the dark carriage from left to right (figure drawn from the start picture, window from the end of the rehearsal)"""
    bg=cv2.resize(L[-1],(704,1280)).astype(np.float32); s=G13.pic("shadow15"); n=len(L); rng=np.random.default_rng(4); R=[]
    P=np.float32([(200,35),(250,42),(282,75),(290,120),(272,160),(300,205),(325,260),(340,330),(346,660),(96,660),(105,500),(118,410),(150,370),(180,300),(150,260),(190,205),(162,205),(151,182),(155,166),(143,154),(152,130),(143,95),(152,58)])*2
    P[:,0]=704-P[:,0]                                              # he looks where he goes: to the right
    r=bg[:,500:640].mean(1,keepdims=True); r=cv2.GaussianBlur(np.repeat(r,704,1),(0,0),14)*(.94+.06*np.sin(np.arange(704)/90.))[None,:,None]; w=np.zeros((1280,704),np.uint8)   # the window without the ghost of the figure
    cv2.rectangle(w,(290,205),(704,1055),255,-1); cv2.rectangle(w,(205,290),(704,970),255,-1); cv2.circle(w,(290,290),85,255,-1); cv2.circle(w,(290,970),85,255,-1); w=cv2.GaussianBlur(w.astype(np.float32)/255,(0,0),4)[...,None]; bg=bg*(1-w)+r*w
    bg=cv2.GaussianBlur(bg,(0,0),3.2); bg=bg.mean(-1,keepdims=True)*.45+bg*.55; bg=bg*np.array([.34,.40,.47],np.float32); yy=np.linspace(.75,1.05,1280)[:,None,None]
    for i in range(n):
        t=i/(n-1); K=0
        for u in (0,.33,.66):
            z=1.34; x=-640+1300*((i+u)/(n-1)); y=70+9*np.sin((i+u)*.42); Q=(P-[352,0])*z+[352+x,y]; m=np.zeros((1280,704),np.uint8); cv2.fillPoly(m,[np.int32(Q*16)],255,cv2.LINE_AA,4); K=K+m.astype(np.float32)/765
        m=cv2.GaussianBlur(K,(0,0),9)[...,None]; a=bg*yy*(.92+.08*np.sin(i*.5+1)); a=a*(1-m)+np.array([5,6,8],np.float32)*m; dx=int(round(2*np.sin(i*.3)))
        R.append((np.roll(a,dx,1)+rng.normal(0,1.6,(1280,704,1))).clip(0,255).astype(np.uint8))
    return R
def noblue(box):
    """a blue strand that lies across brown hair takes the dark brown of the hair"""
    x0,y0,x1,y1=box
    def go(L):
        R=[]; e=np.zeros((1280,704),np.float32); e[y0:y1,x0:x1]=1; e=cv2.GaussianBlur(e,(0,0),9)[...,None]
        for a in L:
            a=a.astype(np.float32); m=cv2.GaussianBlur(np.clip((a[...,2]-a[...,0]+4)/6,0,1),(0,0),3)[...,None]*e; l=a.mean(-1,keepdims=True); R.append((a*(1-m)+np.minimum(l*.75,24)*np.array([1.5,.85,.65],np.float32)*m).clip(0,255).astype(np.uint8))
        return R
    return go
GRADE={"gu_exactly":blackhair((360,235,150,130),(372,390,108,125),.7),"bei_apart":blackhair((430,400,190,130),(425,560,105,125),.72),"tao_hide":noblue((345,285,540,390)),"straps15":night(.62),"shadow15":passer,"shen_chain":move("shen_chain",slow(1.04,1.3,.55,.5),prep=paleskin),"lights15":move("lights15",slow(1.02,1.1,.6,.495),lightsout),"lipstick15":move("lipstick15",slow(1.05,1.34,.63,.60))}
