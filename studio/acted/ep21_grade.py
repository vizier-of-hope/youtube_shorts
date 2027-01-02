"""e21_grade.py : colour and camera work of acted episode 21"""
from e16_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.cvtColor(cv2.imread(f"/tmp/claude-0/s/943993868521/scratchpad/wan/start2/e21_{n}.png"),cv2.COLOR_BGR2RGB).astype(np.float32)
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
    from e21_retouch import calmblue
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
def soft(k=1.): return lambda i,n: k
def sway(z0,z1,cx,cy,d=.012):
    """a camera held in the hand: slowly closer, a little restless"""
    def c(i,n): t=i/max(1,n-1); z=z0+(z1-z0)*t; x=cx+d*np.sin(i*.11)+.4*d*np.sin(i*.31); y=cy+d*.7*np.sin(i*.09+1); return z,min(max(x,.5/z),1-.5/z),min(max(y,.5/z),1-.5/z),.5*np.sin(i*.07)
    return c
def lampsout(s):
    """the lamps of the old car are dead: their glow on the ceiling goes too"""
    l=s.mean(-1,keepdims=True); d=np.minimum(l,70+l*.12); return s*.25+np.minimum(s,d+12)*.75
def torch(path,r=190,amb=.05,dust=90):
    """a pocket light wanders over the picture: path(t) -> x,y as parts of the frame; fine dust floats in it"""
    q=np.random.default_rng(6); P=np.stack([q.uniform(0,704,dust),q.uniform(0,1280,dust),q.uniform(.5,1.7,dust),q.uniform(0,6.3,dust),q.uniform(.3,1,dust)],1)
    def look(i,n,a):
        h,w=a.shape[:2]; t=i/max(1,n-1); x,y=path(t); x*=w; y*=h; Y,X=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot((X-x),(Y-y)*.86)/r; b=np.exp(-d**2.6*.75)*1.25+.28*np.exp(-d*.85); o=a*(amb+b[...,None]*np.array([.96,1,1.06],np.float32))
        m=np.zeros((h,w),np.float32)
        for X0,Y0,s,f,k in P: cv2.circle(m,(int((X0+9*np.sin(f+i*.05)+i*.25)%w),int((Y0+6*np.cos(f+i*.04)+i*.18)%h)),int(round(s)),float(k),-1,cv2.LINE_AA)
        return o+cv2.GaussianBlur(m,(0,0),1.1)[...,None]*120*b[...,None]
    return look
def weaklamp(i,n,a):
    """a single weak lamp above the track flickers"""
    f=1-.42*sum(np.exp(-((i-c)/2.6)**2) for c in (14,21,49))-.03*np.sin(i*.4); h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); g=.35+.95*np.exp(-np.hypot((X-340)/330,(Y-560)/470)**2); return a*g[...,None]*f
def bangs(i,n,a):
    """the door trembles under the blows, the light with it"""
    return a*(1-.10*np.exp(-(i%15)/3.))
def bangcam(i,n): k=np.exp(-(i%15)/2.2); z=1.06+.10*i/max(1,n-1)+.012*k; return z,.5+.004*k*np.sin(i*2.1),.44+.005*k*np.cos(i*2.7),.25*k*np.sin(i*1.9)
def dusty(i,n,a,q=np.random.default_rng(9).uniform(0,1,(70,4))):
    h,w=a.shape[:2]; m=np.zeros((h,w),np.float32)
    for x,y,s,f in q: cv2.circle(m,(int((x*w+8*np.sin(f*6+i*.06)+i*.3)%w),int((y*h-i*.35)%h)),1+int(s*1.6),float(.3+.7*f),-1,cv2.LINE_AA)
    g=cv2.GaussianBlur(a.mean(-1),(0,0),45)[...,None]/255; return a+cv2.GaussianBlur(m,(0,0),1.2)[...,None]*70*(g+.12)*(1-a/255)
def phonelight(i,n,a):
    """the light of the phone wanders: her face brighter and darker, slowly"""
    return a*(.90+.10*np.sin(i*.16)+.03*np.sin(i*.47))
def paleear(L):
    """light shines red through her ear: skin colour instead"""
    R=[]
    for x in L:
        a=x.astype(np.float32); Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32); k=np.exp(-(np.hypot((X-122)/75,(Y-440)/105))**4); r,g,b=a[...,0],a[...,1],a[...,2]
        m=cv2.GaussianBlur((np.clip((r-g*1.45-10)/25,0,1)*k).astype(np.float32),(0,0),3)[...,None]; l=(.3*r+.45*g+.25*b)[...,None]; R.append((a*(1-m)+l*1.25*np.array([1.22,.92,.80],np.float32)*m).clip(0,255).astype(np.uint8))
    return R
def deadlamp(L):
    """no lamp burns on a train that has stood in a shed for three years: the wall next to it covers it"""
    R=[]
    for x in L:
        a=x.astype(np.float32); m=np.zeros(a.shape[:2],np.float32); m[62:205,:84]=1; m=cv2.GaussianBlur(m,(0,0),7)[...,None]; w=cv2.GaussianBlur(a[40:230,104:124],(0,0),3).mean(1); F=a.copy(); F[40:230,:110]=w[:,None]; n=np.random.default_rng(len(R)).normal(0,1.5,a.shape[:2])[...,None]; R.append((a*(1-m)+(F+n)*m).clip(0,255).astype(np.uint8))
    return R
def ghost(L):
    """the reflection next to her head looks like a stranger: the glass is dark there"""
    m=np.zeros((1280,704),np.float32); cv2.fillPoly(m,[np.array([(30,70),(200,70),(200,150),(196,330),(215,520),(150,640),(30,640)])],1); m=cv2.GaussianBlur(m,(0,0),13)[...,None]*.95
    R=[]
    for x in L: a=x.astype(np.float32); w=cv2.GaussianBlur(a[:,2:34],(0,0),12).mean(1)[:,None]; k=np.clip((np.percentile(w.mean(-1)[80:600],20)-28)/25,0,1); w=w*k+np.array([12,10,13],np.float32)*(1-k); R.append((a*(1-m)+w*m).clip(0,255).astype(np.uint8))
    return R
def shade(i,n,a):
    """the lights of the tunnel pass over half of her face"""
    h,w=a.shape[:2]; X=np.arange(w,dtype=np.float32)[None,:,None]; t=i/max(1,n-1); b=np.exp(-((X-(w*(1.5-1.9*t)))/210)**2); return a*(.88+.45*b)
GRADE={"yu_think21":ghost,"shen_cold21":move("shen_cold21",slow(1.0,1.20,.49,.36),shade),"yu_sees21":paleear,"yu_depot21":deadlamp,"yu_lamp21":move("yu_lamp21",sway(1.03,1.15,.5,.34,.009),phonelight),"palm21":move("palm21",bangcam,bangs),"old21":move("old21",sway(1.02,1.16,.5,.5),torch(lambda t:(.22+.58*t,.66-.20*np.sin(t*3.1)),215),prep=lampsout),"depot21":move("depot21",slow(1.0,1.14,.5,.52),weaklamp),"pin21":move("pin21",slow(1.12,1.34,.62,.55),torch(lambda t:(.18+.5*t,.60-.06*t),250,.10,40)),"shen_door21":move("shen_door21",slow(1.0,1.12,.5,.42),dusty)}
CUT={}
