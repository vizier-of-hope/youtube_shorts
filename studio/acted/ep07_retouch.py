"""e7_retouch.py : start pictures of acted episode 7: the watch shows 00:58, violet light becomes neutral, hair black; still_orig -> still"""
import cv2,numpy as np
W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; R=np.random.default_rng(7)
rd=lambda n: cv2.imread(W+f"still_orig/e7_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e7_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
soft=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
def poly(a,P,s=2.2): m=np.zeros(a.shape[:2],np.uint8); [cv2.fillPoly(m,[np.array(p,np.int32)],1) for p in P]; return soft(m,s)
def black(a,P,lim=115): l=a.mean(-1,keepdims=True); n=np.minimum(l,l*.62+7)*np.array([.99,.97,1.03],np.float32); w=np.clip((a[...,0]-a[...,2]-2)/6,0,1)*np.clip((lim-l[...,0])/20,0,1); m=poly(a,P)*soft(w,1.2); return a*(1-m)+n*m
def neutral(a): l=(a@np.array([.3,.59,.11],np.float32))[...,None]; r,g,b=[a[...,c] for c in range(3)]; m=soft(np.clip((np.minimum(r,b)-g-3)/9,0,1)*np.clip((22-(r-b))/10,0,1),2); return a*(1-m*.9)+l*np.array([.985,1.0,1.045],np.float32)*m*.9
def watch(a,sec=212):
    h,w=a.shape[:2]; y,x=np.mgrid[:h,:w].astype(np.float32); c=np.array([378.,579.]); r=np.hypot(x-c[0],y-c[1]); l=a.mean(-1); D=-5.5
    e=np.zeros((h,w),np.uint8); e[r<83]=1; cv2.fillPoly(e,[np.array([(428,522),(468,494),(484,508),(456,542),(436,540)],np.int32)],1); cv2.fillPoly(e,[np.array([(359,652),(350,650),(341,690),(352,693)],np.int32)],1)
    k=((l>222)&(r<116)).astype(np.float32); f=cv2.GaussianBlur(a*k[...,None],(0,0),22)/(cv2.GaussianBlur(k,(0,0),22)[...,None]+1e-3)+cv2.GaussianBlur(R.normal(0,1.6,(h,w)).astype(np.float32),(0,0),.7)[...,None]; m=soft(e,.9); a=a*(1-m)+f*m
    K=8; M=np.zeros((300*K,300*K),np.uint8); o=np.array([228.,429.])
    def P(ang,d,side=0): t=np.radians(ang+D); u=np.array([np.sin(t),-np.cos(t)]); v=np.array([-u[1],u[0]]); return (c+u*d+v*side-o)*K
    def hand(ang,tail,tip,w0,w1): cv2.fillPoly(M,[np.round([P(ang,-tail,w0),P(ang,tip,w1),P(ang,tip,-w1),P(ang,-tail,-w0)]).astype(np.int32)],255)
    hand(60,-86,116,4,4); hand(29,10,54,4.6,3.4); hand(348,12,90,3.6,2.4); hand(sec,18,98,1.0,.7); cv2.circle(M,tuple(np.round((c-o)*K).astype(int).tolist()),7*K,255,-1)
    s=np.zeros((h,w),np.float32); s[429:729,228:528]=cv2.resize(M,(300,300),interpolation=cv2.INTER_AREA)/255.; sh=np.roll(cv2.GaussianBlur(s,(0,0),2.2),(3,2),(0,1))[...,None]*(r<118)[...,None]; a=a*(1-.22*sh); s=cv2.GaussianBlur(s,(0,0),.55)[...,None]; a=a*(1-s)+np.array([24,23,28],np.float32)*s
    q=poly(a,[[(0,0),(704,0),(704,215),(560,250),(330,290),(255,410),(228,520),(228,640),(290,1000),(340,1280),(0,1280)]],9)*np.clip((a[...,0]-a[...,1]-6)/14,0,1)[...,None]; return a*(1-q)+a*np.array([1.02,.86,.58],np.float32)*q
if __name__=="__main__":
    wr("watch7",watch(rd("watch7")))
    for n in ("zhou_twelve","zhou_guess","zhou_cry","zhou_rail"): wr(n,neutral(rd(n)))
    a=rd("yu_know"); m=np.zeros(a.shape[:2],np.float32); m[905:1225,:46]=np.clip((a[905:1225,:46,0]-a[905:1225,:46,2]-8)/14,0,1); m=soft(cv2.dilate(m,np.ones((11,11),np.uint8)),3); t=np.clip((np.arange(a.shape[0])-1060)/70,0,1)[:,None,None]; g=np.array([142,137,137],np.float32)*(1-t)+np.array([80,80,74],np.float32)*t; a=a*(1-m)+(g+R.normal(0,2,a.shape[:2])[...,None])*m; z=np.zeros(a.shape[:2],np.float32); z[880:1280,:44]=1; z=soft(z,9); a=a*(1-z)+(cv2.GaussianBlur(a,(0,0),26)+R.normal(0,2,a.shape[:2])[...,None])*z
    wr("yu_know",black(a,[[(270,135),(300,98),(335,106),(347,130),(400,143),(442,180),(472,230),(480,290),(460,335),(455,280),(430,240),(400,225),(370,240),(330,290),(300,350),(285,300),(262,288),(243,308),(238,350),(250,370),(255,400),(235,420),(190,440),(150,490),(122,512),(128,440),(158,360),(188,290),(208,200),(228,160)]]))
    L=[cv2.resize(cv2.imread(W+f"still/e7_{n}.png"),(400,727),interpolation=cv2.INTER_AREA) for n in ("yu_know","zhou_twelve","zhou_guess","zhou_cry","zhou_rail","brake7")]; b=cv2.resize(cv2.imread(W+"still/e7_watch7.png")[330:830,130:650],(756,727),interpolation=cv2.INTER_CUBIC); cv2.imwrite(W+"x7.jpg",np.hstack(L+[b]),[1,91])
