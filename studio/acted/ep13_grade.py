"""colour corrections and camera moves on start pictures of acted episode 13: NAME -> function on the list of frames; the tools are those of episodes 5 to 12"""
from e12_grade import *
def pic(n): return cv2.imread(W0+f"start2/e13_{n}.png")[:,:,::-1].astype(np.float32)
def move(name,cam,look=lambda i,n,a:a,prep=lambda s:s):
    """the start picture with a camera: cam(i,n) -> zoom, centre x, centre y, turn in degrees; look(i,n,frame) -> light"""
    def go(L):
        s=prep(pic(name)); h,w=s.shape[:2]; n=len(L); rng=np.random.default_rng(3); R=[]
        for i in range(n):
            K=[]
            for u in (0,.25,.5):                                   # open shutter
                z,cx,cy,r=cam(i+u,n); M=cv2.getRotationMatrix2D((cx*w,cy*h),r,z).astype(np.float32); M[0,2]+=w/2-cx*w; M[1,2]+=h/2-cy*h; K.append(cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101))
            R.append((look(i,n,np.mean(K,0))+rng.normal(0,1.5,(h,w,1))).clip(0,255).astype(np.uint8))
        return R
    return go
def shake(i,a,t=5): return a*np.exp(-i/t)*np.sin(i*1.9), a*np.exp(-i/t)*np.cos(i*2.3)
def polecam(i,n): dx,dy=shake(i,.03,6); z=1.52+.4*(1-np.exp(-i/4))+.0012*i; return z,max(.5/z,.44)+dx*.6-.02,.345+dy*.6,1.6*np.exp(-i/6)*np.sin(i*1.7)
def slow(z0,z1,cx,cy,k=0):
    def c(i,n): dx,dy=shake(i,k); z=z0+(z1-z0)*i/(n-1); return z,min(max(cx,.5/z),1-.5/z)+dx,min(max(cy,.5/z),1-.5/z)+dy,0
    return c
def palm(s):
    """natural skin instead of white with red fingertips; a calm floor without glitter"""
    m=np.zeros(s.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32([(104,1066),(165,955),(290,872),(330,836),(420,846),(500,884),(524,930),(455,1030),(290,1120),(165,1100)])],255)
    r,g,b=s[...,0],s[...,1],s[...,2]; v=.5*r+.3*g+.2*b; x=blur((m/255.).astype(np.float32),3)*np.clip((v-9)/9,0,1)*blur(np.clip((r-b-6)/12,0,1),1.5); y,q=np.mgrid[:s.shape[0],:s.shape[1]]
    f=np.clip((y-300)/200,0,1)*(1-np.clip((r-b-30)/25,0,1))*(1-cv2.dilate((m/255.).astype(np.float32),np.ones((15,15)))); f=blur(f.astype(np.float32),2)[...,None]*.8
    o=mix(s,cv2.GaussianBlur(s,(0,0),3.2),f); return mix(o,np.stack([v*.97+5,v*.83+3,v*.78+4],-1),x[...,None])
def clean(s):
    m=np.zeros(s.shape[:2],np.float32); m[375:478,82:186]=1; c=np.median(s[490:560,90:170].reshape(-1,3),0); return mix(s,np.broadcast_to(c,s.shape),blur(m,7)[...,None])
def warn(i,n,a):
    k=.6*np.clip((i-6)/5,0,1)*(.5-.5*np.cos((i-6)*2*np.pi/20)); return a*(1-k)+a*np.array([1.05,.42,.38],np.float32)*k
def blackhair(E1,E2,g=.74):
    """black hair inside the oval E1 but not in the face oval E2: (cx,cy,rx,ry)"""
    def go(L):
        y,x=np.mgrid[:L[0].shape[0],:L[0].shape[1]]; I=lambda e: ((x-e[0])/e[2])**2+((y-e[1])/e[3])**2<1; E=blur((I(E1)&~I(E2)).astype(np.float32),18)[...,None]; R=[]
        for a in L: q=a.astype(np.float32); l=q.mean(-1,keepdims=True); R.append(mix(q,l*g*np.array([1,.99,1.02],np.float32),E*np.clip((125-l)/45,0,1)))
        return R
    return go
def yellowcoat(L):
    """the rain jacket turned brown: yellow again; skin has far less yellow in it"""
    R=[]; y,x=np.mgrid[:1280,:704]; low=np.maximum(np.clip((y-640)/60,0,1),np.clip((235-x)/40,0,1)).astype(np.float32); neck=blur(((((x-335)/115.)**2+((y-575)/105.)**2)<1).astype(np.float32),20)[...,None]
    for a in L:
        q=a.astype(np.float32); r,g,b=q[...,0],q[...,1],q[...,2]; l=.45*r+.45*g+.1*b; m=blur((low*np.clip((g-b-24)/16,0,1)*np.clip((r-g+4)/8,0,1)).astype(np.float32),2)[...,None]
        s=np.clip((r-g-12)/14,0,1)*np.clip((g-b-22)/16,0,1)*np.clip((165-g)/25,0,1); q=mix(q,np.stack([r,g*.93,np.maximum(b,r*.62)],-1),blur(s.astype(np.float32),3)[...,None]*neck*.8); n=np.stack([np.minimum(l*1.42,l*.8+88),np.minimum(l*1.08,l*.7+52),l*.16],-1); R.append(mix(q,n,m*.85))
    return R
def nogreen(box):
    """green or yellow teeth inside the box: their own brightness without the tint; lips are red and stay"""
    def go(L):
        x0,y0,x1,y1=box; h,w=y1-y0,x1-x0; r=np.linspace(0,1,14,dtype=np.float32); W=np.ones((h,w),np.float32); W[:14]*=r[:,None]; W[-14:]*=r[::-1,None]; W[:,:14]*=r; W[:,-14:]*=r[::-1]; R=[]
        for a in L: a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); b=blur(q,1.2); m=np.clip((14-(b[...,0]-b[...,1]))/10,0,1)*W; v=q.mean(-1,keepdims=True)*np.array([1.06,.99,.93],np.float32); a[y0:y1,x0:x1]=mix(q,v,blur(m.astype(np.float32),1.2)[...,None]); R.append(a)
        return R
    return go
GRADE={"shen_doctor":nogreen((290,620,480,745)),"bei_say":blackhair((355,300,330,225),(350,600,235,205),.66),"bei_dead":chain(quiet((0,0,150,560)),quiet((0,60,212,300)),quiet((0,430,118,720)),blackhair((345,300,190,130),(365,400,95,100),.62)),"bei_past13":yellowcoat,"bei_three":blackhair((350,330,300,230),(385,560,165,235),.58),"pole13":move("pole13",polecam,prep=clean),"red_floor":move("red_floor",slow(1.0,1.1,.4,.72),lambda i,n,a:a*.93,palm),"cake_floor":move("cake_floor",slow(1.02,1.12,.62,.55,.02)),"alarm13":move("alarm13",slow(1.02,1.16,.6,.42,.008),warn)}
