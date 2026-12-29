"""colour corrections of acted episode 5: NAME -> function on the list of frames"""
import numpy as np,cv2
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
def mix(A,B,m): return (A*(1-m)+B*m).clip(0,255).astype(np.uint8)
def blackhair(box,end=None):
    """grey streaks in black hair become dark again; box: x0,y0,x1,y1 around the hair at the start, end: the same at the end of the shot"""
    def go(L):
        R=[]
        for i,a in enumerate(L):
            t=i/max(1,len(L)-1); x0,y0,x1,y1=[int(u+(v-u)*t) for u,v in zip(box,end or box)]; a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); hi=q.max(-1); sat=(hi-q.min(-1))/(hi+1); m=(sat<.25)&(hi>42)&(hi<232); m=soft(m,2)*soft(np.pad(np.ones((y1-y0-24,x1-x0-24)),12),7); lum=q.mean(-1,keepdims=True); a[y0:y1,x0:x1]=mix(q,q*np.clip(.30+14/(lum+1),.30,1),m); R.append(a)
        return R
    return go
def bluesigns(L):
    """the invented letters on the blue strips of the wall disappear: only the blue stays"""
    R=[]
    for a in L:
        a=a.copy(); q=a[330:470].astype(np.float32); b=((q[...,2]>95)&(q[...,2]-q[...,0]>55)).astype(np.uint8); b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); c=cv2.morphologyEx(np.pad(b,20),cv2.MORPH_CLOSE,np.ones((9,27),np.uint8))[20:-20,20:-20]
        if b.sum()>60:
            w=b.astype(np.float32)[...,None]; f=cv2.GaussianBlur(q*w,(0,0),14)/(cv2.GaussianBlur(w,(0,0),14)[...,None]+1e-3); a[330:470]=mix(q,f,soft(c,1.0))
        R.append(a)
    return R
def brownstreak(box,end,off=(.2,.42),wisp=None):
    """a silvery light streak in brown hair becomes brown hair; box as in blackhair"""
    def go(L):
        R=[]
        for i,a in enumerate(L):
            t=i/max(1,len(L)-1); x0,y0,x1,y1=[int(u+(v-u)*t) for u,v in zip(box,end)]; a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); lum=q.mean(-1,keepdims=True); d=q[...,0]-q[...,2]
            m=1/(1+np.exp((d-8)/3)); m=soft(m*(lum[...,0]>48),1.6)*soft(np.pad(np.ones((y1-y0-20,x1-x0-20)),10),6); b=(lum*.46+6)*np.array([1.34,.92,.74],np.float32); k=float(np.clip((off[1]-t)/(off[1]-off[0]),0,1)); a[y0:y1,x0:x1]=mix(q,b,m*k)
            if wisp and t>.22:          # pale strands floating beside the head
                x0,y0,x1,y1=wisp; q=a[y0:y1,x0:x1]; o=cv2.GaussianBlur(cv2.morphologyEx(q,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),(0,0),2.5).astype(np.float32); w=soft(np.pad(np.ones((y1-y0-24,x1-x0-24)),12),6)*min(1,(t-.22)/.08); a[y0:y1,x0:x1]=mix(q.astype(np.float32),o,w)
            R.append(a)
        return R
    return go
def rub(box,k,dark):
    """letters inside a small box disappear: bright ones on dark (dark=True) or dark ones on bright"""
    x0,y0,x1,y1=box; w=soft(np.pad(np.ones((y1-y0-8,x1-x0-8)),4),2)
    def go(L):
        R=[]
        for a in L: a=a.copy(); q=a[y0:y1,x0:x1]; o=cv2.morphologyEx(q,cv2.MORPH_OPEN if dark else cv2.MORPH_CLOSE,np.ones((k,k),np.uint8)); a[y0:y1,x0:x1]=mix(q.astype(np.float32),cv2.GaussianBlur(o,(0,0),3).astype(np.float32),w); R.append(a)
        return R
    return go
def greyceiling(L):
    """the red light on the station ceiling becomes neutral"""
    R=[]
    for a in L: a=a.copy(); q=a[:300].astype(np.float32); l=q.mean(-1,keepdims=True); m=np.clip((q[...,0]-q[...,2]-14)/22,0,1); m[250:]*=np.linspace(1,0,50)[:,None]; a[:300]=mix(q,l*np.array([1.0,.97,.98],np.float32)*.8,soft(m,2)); R.append(a)
    return R
def chain(*F):
    def go(L):
        for f in F: L=f(L)
        return L
    return go
def realtear(path,strip,run,look=1.0):
    """a stiff bead-like tear is taken off the cheek and a thin tear that runs down is drawn instead.
    path: the line of the old tear in the first frame (x,y).. ; strip: half width that is cleaned ; run: the line of the new one"""
    def go(L):
        A0=cv2.cvtColor(L[0],cv2.COLOR_RGB2GRAY); xs=[p[0] for p in path]; ys=[p[1] for p in path]; bx0,bx1,by0,by1=min(xs)-70,max(xs)+70,min(ys)-30,max(ys)+30; T=A0[by0:by1,bx0:bx1]; R=[]; N=len(L); off=[]
        for a in L:
            g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)[by0-30:by1+30,bx0-30:bx1+30]; r=cv2.matchTemplate(g,T,cv2.TM_CCOEFF_NORMED); _,_,_,m=cv2.minMaxLoc(r); off.append((m[0]-30,m[1]-30))
        off=np.array(off,np.float32); k=np.ones(5)/5; off=np.stack([np.convolve(np.pad(off[:,j],2,mode="edge"),k,"valid") for j in (0,1)],1)
        py=np.array(ys,np.float32); px=np.array(xs,np.float32); ry=np.array([p[1] for p in run],np.float32); rx=np.array([p[0] for p in run],np.float32)
        for i,a in enumerate(L):
            f=a.astype(np.float32); dx,dy=off[i]; y0,y1=int(py[0]+dy)-12,int(py[-1]+dy)+14; H=y1-y0; q=f[y0:y1].copy(); fill=q.copy(); m=np.zeros(q.shape[:2],np.float32); lf=np.zeros((H,3),np.float32); rt=lf.copy(); cx=np.interp(np.arange(y0,y1)-dy,py,px)+dx
            for j in range(H): c=int(round(cx[j])); lf[j]=q[j,c-strip-7:c-strip].mean(0); rt[j]=q[j,c+strip:c+strip+7].mean(0)
            lf=cv2.GaussianBlur(lf[:,None],(1,0),1,sigmaY=5)[:,0] if False else np.stack([np.convolve(np.pad(lf[:,z],8,mode="edge"),np.ones(17)/17,"valid") for z in range(3)],1); rt=np.stack([np.convolve(np.pad(rt[:,z],8,mode="edge"),np.ones(17)/17,"valid") for z in range(3)],1)
            for j in range(H):
                c=int(round(cx[j])); u=np.linspace(0,1,2*strip)[:,None]; fill[j,c-strip:c+strip]=lf[j]*(1-u)+rt[j]*u; m[j,c-strip+3:c+strip-3]=1
            m[:6]=0; m[-6:]=0; m=soft(m,3); rng=np.random.default_rng(i); fill+=rng.normal(0,1.1,fill.shape[:2])[...,None]; f[y0:y1]=q*(1-m)+fill*m
            t=i/max(1,N-1); s_=min(1,max(0,(t-.04)/.86)); s_=s_*.55+.45*s_**2.2; head=ry[0]+(ry[-1]-ry[0])*(.16+.84*s_); Y,X=np.mgrid[0:f.shape[0],0:f.shape[1]].astype(np.float32); yy0,yy1=int(ry[0])-40,int(ry[-1])+40; Y=Y[yy0:yy1]; X=X[yy0:yy1]; q=f[yy0:yy1]
            line=np.interp(Y[:,0]-dy,ry,rx)+dx+1.2*np.sin((Y[:,0]-dy)/17); d=X-line[:,None]; v=Y-dy; inside=1/(1+np.exp(-(v-ry[0])/3))*1/(1+np.exp((v-head)/2)); w=2.5+.9*np.sin(v/23.0+1)+.5*np.sin(v/9.0); fade=.16+.84*np.exp(-((head-v).clip(0)/46)**1.4)+.35*np.exp(-((v-ry[0])/22)**2); patchy=(.45+.35*np.sin(v/13.0+.6)+.25*np.sin(v/5.3)).clip(.08,1)
            body=np.exp(-(d/w)**2)*inside*fade; edge=np.exp(-((d-w*1.15)/1.3)**2)*inside*fade*patchy; gl=np.exp(-((d+.7)/.9)**2)*inside*fade*patchy
            e=((d/5.0)**2+((v-head+6)/8.6)**2).clip(0,40); drop=1/(1+np.exp((e-1)*5)); rim=np.exp(-((e-1)/.35)**2)*(v>head-5); spec=np.exp(-((d+1.4)/1.3)**2-((v-head+9)/2.2)**2); low=np.exp(-((d-.6)/2.4)**2-((v-head+1.2)/1.5)**2)
            q=q*(1+look*(
                .07*body-.09*edge+.06*drop-.16*rim))[...,None]+look*(24*gl+22*low*drop+125*spec)[...,None]; f[yy0:yy1]=q; R.append(f.clip(0,255).astype(np.uint8))
        return R
    return go
def darker(box,test,k,fade=14):
    """pixels of the hair that pass the test become k times as bright and lose colour"""
    x0,y0,x1,y1=box; w=soft(np.pad(np.ones((y1-y0-2*fade,x1-x0-2*fade)),fade),fade*.5)
    def go(L):
        R=[]
        for a in L: a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); l=q.mean(-1,keepdims=True); m=soft(test(q,l[...,0]),1.8); t=(l*.75+q*.25); a[y0:y1,x0:x1]=mix(q,t*np.clip(k+9/(l+1),k,1),m*w); R.append(a)
        return R
    return go
def cctv(L):
    """the picture on the monitor becomes a grey surveillance picture with fine lines and a little noise"""
    P=np.array([(246,423),(590,429),(603,740),(258,766)],np.int32); m=np.zeros(L[0].shape[:2],np.uint8); cv2.fillConvexPoly(m,P,1); m=soft(m,1.5); R=[]; ln=1-.07*(np.arange(L[0].shape[0])%4<2)[:,None,None]
    for i,a in enumerate(L):
        q=a.astype(np.float32); g=q@np.array([.3,.59,.11],np.float32); g=g[...,None]*np.array([.93,1.0,.97],np.float32)*ln*(1+.025*np.sin(i*2.1)); n=np.random.default_rng(i).normal(0,5,(g.shape[0]//2+1,g.shape[1]//2+1)).astype(np.float32); g+=cv2.resize(n,(g.shape[1],g.shape[0]))[...,None]; R.append(mix(q,g,m))
    return R
def tracked(polys,change,feather=1.6,area=None):
    """the hair inside hand drawn outlines (clip frame 0) is changed; the outlines follow the head. change(q,l) -> new pixels, weight"""
    def go(L):
        g0=cv2.cvtColor(L[0],cv2.COLOR_RGB2GRAY); h,w=g0.shape; m=np.zeros((h,w),np.uint8)
        for P in ([area] if area else polys): cv2.fillPoly(m,[np.array(P,np.int32)],255)
        p=cv2.goodFeaturesToTrack(g0,220,.01,6,mask=m); M=np.eye(3); T=[M]; a=g0
        for f in L[1:]:
            b=cv2.cvtColor(f,cv2.COLOR_RGB2GRAY); n,ok,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(25,25),maxLevel=3); ok=ok[:,0]==1; A,_=cv2.estimateAffinePartial2D(p[ok],n[ok],ransacReprojThreshold=2); M=np.vstack([A,[0,0,1]])@M; T.append(M); p=n[ok]; a=b
            if len(p)<60: v=cv2.warpAffine(m,M[:2],(w,h)); p=cv2.goodFeaturesToTrack(b,220,.01,6,mask=v)
        R=[]
        for f,M in zip(L,T):
            v=np.zeros((h,w),np.uint8)
            for P in polys: cv2.fillPoly(v,[np.round((np.c_[np.array(P,float),np.ones(len(P))]@M[:2].T)*8).astype(np.int32)],255,cv2.LINE_AA,3)
            q=f.astype(np.float32); l=q.mean(-1,keepdims=True); n,k=change(q,l); R.append(mix(q,n,soft(v/255.,feather)*soft(k,1.2)))
        return R
    return go
def black(q,l):
    """bleached strands become black hair with a faint shine"""
    return (l*.8+q*.2)*np.clip(.27+7/(l+1),.27,1),np.clip((l[...,0]-22)/20,0,1)
def unred(q,l):
    """reddish brown hair becomes black hair"""
    d=q[...,0]-q[...,2]; return (l*.88+q*.12)*np.array([.80,.78,.80],np.float32),np.clip((d-4)/8,0,1)
def dye(q,l):
    """grey sheen on black hair becomes a soft dark shine; skin, coat and lamps are left alone (they are warm or bright)"""
    d=np.abs(q[...,0]-q[...,2]); return (l*.8+q*.2)*np.clip(.46+9/(l+1),.46,1),np.clip((26-d)/10,0,1)*np.clip((l[...,0]-24)/16,0,1)*np.clip((175-l[...,0])/20,0,1)
def nofigure(box):
    """a small blurred figure far away in the aisle disappears: the light floor and wall around it flow in; the brown hair in front stays"""
    x0,y0,x1,y1=box; W=soft(np.pad(np.ones((y1-y0-20,x1-x0-20)),10),5)
    def go(L):
        R=[]
        for a in L:
            a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); l=q.mean(-1); w=(cv2.GaussianBlur(((q[...,0]-q[...,2])>8).astype(np.float32),(0,0),1.6)>.5).astype(np.uint8); n,lab=cv2.connectedComponents(w); keep=np.zeros(n,bool); keep[np.unique(lab[-1])]=True; keep[np.unique(lab[:,-1])]=True; keep[0]=False
            hair=soft(cv2.dilate(keep[lab].astype(np.uint8),np.ones((3,3),np.uint8)),1.6); warmfig=((w==1)&~keep[lab]); lit=((l>112)&(hair[...,0]<.2)&(cv2.dilate(warmfig.astype(np.uint8),np.ones((9,9),np.uint8))==0)).astype(np.float32)[...,None]
            f=cv2.GaussianBlur(q*lit,(0,0),15)/(cv2.GaussianBlur(lit,(0,0),15)[...,None]+1e-3); k=soft(cv2.dilate(((l<120)|warmfig).astype(np.uint8),np.ones((11,11),np.uint8)),3); a[y0:y1,x0:x1]=mix(q,f,k*(1-hair)*W); R.append(a)
        return R
    return go
def keyed(keys,change,feather=1.6,strength=1.0):
    """as tracked, but the outline is given by hand at several moments: {time 0..1: points}, always the same number of points"""
    T=sorted(keys); K=np.array([keys[t] for t in T],float)
    def go(L):
        R=[]
        for i,f in enumerate(L):
            t=i/max(1,len(L)-1); P=np.stack([[np.interp(t,T,K[:,v,c]) for c in (0,1)] for v in range(K.shape[1])]); v=np.zeros(f.shape[:2],np.uint8); cv2.fillPoly(v,[np.round(P*8).astype(np.int32)],255,cv2.LINE_AA,3); q=f.astype(np.float32); l=q.mean(-1,keepdims=True); n,k=change(q,l); R.append(mix(q,n,strength*soft(v/255.,feather)*soft(k,1.2)))
        return R
    return go
def tail(q,l):
    """brown or blond strands become black hair with a soft shine"""
    d=q[...,0]-q[...,2]; n=np.minimum(l,l*.3+13); return (n*.93+q*n/(l+1)*.07)*np.array([1.0,.97,1.0],np.float32),np.clip((d-7)/8,0,1)
def crown(q,l):
    d=q[...,0]-q[...,2]; return (l*.9+q*.1)*.82,np.clip((d-3)/7,0,1)*np.clip((118-l[...,0])/22,0,1)
def push(cx,cy,z):
    """a slow camera move towards a point: the picture grows z times until the end"""
    def go(L):
        R=[]; h,w=L[0].shape[:2]
        for i,a in enumerate(L): t=i/max(1,len(L)-1); k=1+(z-1)*(t*t*(3-2*t)*.5+t*.5); M=np.float32([[k,0,cx*(1-k)],[0,k,cy*(1-k)]]); R.append(cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE))
        return R
    return go
def dying(screen,keys,col=(70,98,150)):
    """a broken phone: the screen lights up, stutters and dies. screen: its corners; keys: {frame: brightness}"""
    def go(L):
        h,w=L[0].shape[:2]; m=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(m,np.array(screen,np.int32),1,cv2.LINE_AA); S=soft(m,1.3); H=cv2.GaussianBlur(m.astype(np.float32),(0,0),46)[...,None]*(1-S); T=sorted(keys); R=[]; Y=np.arange(h)[:,None,None]
        for i,a in enumerate(L):
            f=float(np.interp(i,T,[keys[t] for t in T])); q=a.astype(np.float32); c=np.array(col,np.float32); lines=1-.12*((Y+i*5)%14<3)
            R.append((q+c*f*S*lines*(.72+.28*(q.mean(-1,keepdims=True)/90).clip(0,1))+c*f*.34*H*(q/110).clip(.1,1)).clip(0,255).astype(np.uint8))
        return R
    return go
SCREEN=[(56,992),(458,824),(676,838),(474,1096)]
STUTTER={0:.75,5:.8,6:.15,9:.1,10:.9,15:.85,16:.3,18:.7,24:.62,25:.05,31:.04,32:.6,35:.5,36:.08,44:.05,45:.42,47:.3,48:.02,54:0,69:0}
BEI_HAIR=[(430,250),(431,175),(452,118),(444,72),(500,52),(590,52),(704,84),(704,240),(652,236),(624,268),(612,235),(600,196),(560,176),(510,180),(470,200),(446,250)]
def strands(q,l):
    """only the dark strands lose their brown; the lighter skin between them keeps its colour"""
    d=q[...,0]-q[...,2]; Y=np.arange(l.shape[0])[:,None]; lim=np.where(Y<150,110,66); return (l*.9+q*.1)*.84,np.clip((d-3)/7,0,1)*np.clip((lim-l[...,0])/16,0,1)
QING=[(399,404),(440,402),(462,412),(482,450),(490,509),(502,580),(508,638),(528,690),(530,734),(500,754),(440,748),(352,736),(338,640),(330,590),(328,533),(348,450)]
def qinghair(q,l):
    """brown hair becomes black; the red of the coat (hardly any green in it) is left alone"""
    r,g,b=[q[...,j] for j in range(3)]; n=np.minimum(l,l*.36+10); return n*np.array([1.0,.97,1.02],np.float32),np.clip((r-b-5)/7,0,1)*np.clip((g/(r+1)-.34)/.10,0,1)
QHEAD=[(399,404),(440,402),(462,412),(480,450),(486,509),(492,575),(470,590),(400,590),(334,588),(328,533),(348,450)]
def qinghead(q,l):
    """the same for the head alone, where there is no coat: also the reddest strands"""
    n=np.minimum(l,l*.40+9); return n*np.array([1.03,.97,.99],np.float32),np.clip((q[...,0]-q[...,2]-3)/6,0,1)
def noglow(box):
    """a green shimmer on the dark side of the red coat disappears"""
    x0,y0,x1,y1=box; W=soft(np.pad(np.ones((y1-y0-20,x1-x0-20)),10),5)
    def go(L):
        R=[]
        for a in L: a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); m=soft(np.clip((np.maximum(q[...,1],q[...,2])-q[...,0]*.9-1)/6,0,1),2.2); n=np.stack([q[...,1]*.30+4,q[...,1]*.05+2,q[...,1]*.06+3],-1); a[y0:y1,x0:x1]=mix(q,n,m*W); R.append(a)
        return R
    return go
def bluetrain(poly):
    """the red paint of the train becomes blue; its lamps and the yellow line stay"""
    def go(L):
        m=np.zeros(L[0].shape[:2],np.uint8); cv2.fillPoly(m,[np.array(poly,np.int32)],1); m=soft(m,4); R=[]
        for a in L:
            q=a.astype(np.float32); r,g,b=[q[...,j] for j in range(3)]; w=np.clip((r-np.maximum(g,b)-3)/7,0,1)*np.clip((.86-g/(r+1))/.10,0,1)*np.clip((215-r)/30,0,1); n=np.stack([b*.75,g*.8+r*.22,r*.80+b*.1],-1); R.append(mix(q,n,m*soft(w,1.2)))
        return R
    return go
def ink(q,l):
    """wet red ink on the skin: deep red, the light still glides over it"""
    g=np.clip((l[...,0:1]-168)/60,0,1); n=np.concatenate([l*.92+14,l*.05+3,l*.09+6],-1); return n*(1-.45*g)+np.array([236,120,120],np.float32)*.45*g,np.clip((q[...,0]-q[...,2]-8)/14,0,1)*.93
INK=[[(268,560),(275,562),(287,572),(293,590),(297,603),(293,613),(286,616),(279,613),(273,603),(267,590),(263,574)],[(336,566),(342,563),(350,570),(354,585),(356,600),(353,607),(347,611),(340,608),(336,599),(333,585)]]
HAND=[(180,690),(215,600),(240,600),(262,558),(295,560),(330,560),(357,565),(370,680),(445,680),(445,740),(400,860),(270,870)]
BEI2=[(262,340),(266,302),(288,277),(288,252),(308,236),(345,234),(356,217),(386,211),(420,221),(468,236),(494,258),(504,284),(530,310),(537,345),(536,400),(500,402),(470,410),(452,390),(430,375),(400,365),(370,345),(340,365),(315,335),(290,375),(275,400)]
BRAID_Y=[515,530,550,575,600,625,650,675,700,725,750,775,800,850,875]
BRAID={0:[125,107,74,52,42,38,38,42,50,57,45,35,31,34,37],16:[128,112,84,57,48,46,52,61,75,73,57,48,41,44,47],34:[130,116,93,70,57,54,55,61,75,72,59,50,48,55,58],44:[128,110,90,70,58,55,56,65,79,81,65,56,54,60,63],56:[125,107,82,64,60,58,62,71,85,80,62,57,56,62,65],68:[130,115,93,72,63,63,65,77,93,85,68,62,60,68,71]}
def emptyseat(L):
    """a stranger sits behind the braid and is uncovered when the head moves: the wall and the seat of the first frame are put there"""
    y0,y1,W=515,860,135; ys=np.arange(y0,y1); E=lambda f: np.interp(ys,BRAID_Y,[np.interp(f,sorted(BRAID),[BRAID[k][j] for k in sorted(BRAID)]) for j in range(len(BRAID_Y))]); f0=L[0][y0:y1,:W].astype(np.float32); e0=E(0); P=f0.copy(); top=718; smooth=lambda v,n: np.stack([np.convolve(np.pad(v[:,c],n,mode="edge"),np.ones(2*n+1)/(2*n+1),"valid") for c in range(3)],1)
    wall=smooth(f0[:,24:33].mean(1),12); blue=np.stack([f0[j,max(2,int(e0[j])-16):max(8,int(e0[j])-6)].mean(0) for j in range(len(ys))]); jt=top-y0; blue[:jt+22]=blue[jt+22:jt+34].mean(0); blue=smooth(blue,10); wall[ys>685]=wall[(ys>660)&(ys<=685)].mean(0)
    n=np.random.default_rng(4).normal(0,1.6,(y1-y0,W)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.8)[...,None]*1.6
    for j,y in enumerate(ys):
        x=np.arange(W); k=1/(1+np.exp((y-top-2.5*np.sin(x/31.0))/-1.6)); f=wall[j]*(1-k[:,None])+blue[j]*k[:,None]; c=int(e0[j])-7; a=np.clip((x-c+5)/5.0,0,1)[:,None]; P[j]=f0[j]*(1-a)+(f+n[j])*a
    ref=f0[25:85,16:30].mean(); R=[]; X=np.arange(W)[None,:]
    for i,a in enumerate(L):
        a=a.copy(); q=a[y0:y1,:W].astype(np.float32); e=E(i*68/max(1,len(L)-1)); m=1/(1+np.exp((X-e[:,None]+1.5)/1.1)); m=m*np.clip((ys-y0)/14.0,0,1)[:,None]*np.clip((y1-ys)/10.0,0,1)[:,None]; g=q[25:85,16:30].mean()/ref; a[y0:y1,:W]=mix(q,P*g,m[...,None].astype(np.float32)); R.append(a)
    return R
def plainwall(box):
    """blurred letters on the light wall behind the actress disappear; the black hair in front stays"""
    x0,y0,x1,y1=box; W=soft(np.pad(np.ones((y1-y0-20,x1-x0-10)),((10,10),(0,10))),5)
    def go(L):
        R=[]
        for a in L:
            a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); l=q.mean(-1); d=(l<92).astype(np.uint8); d[:,:120]=0; hair=soft(cv2.dilate(d,np.ones((5,5),np.uint8)),1.5); b=cv2.GaussianBlur(l,(0,0),2); w=((b>158)&(cv2.erode((l>=100).astype(np.uint8),np.ones((9,9),np.uint8))>0)).astype(np.float32)[...,None]; w=cv2.erode(w,np.ones((5,5),np.uint8))[...,None]; f=q*0; v=np.zeros(w.shape,np.float32)
            for sg,k in ((14,1.),(34,.05),(80,.002)): z=cv2.GaussianBlur(w,(0,0),sg)[...,None]*k; f+=cv2.GaussianBlur(q*w,(0,0),sg)*k; v+=z
            f/=v+1e-6; a[y0:y1,x0:x1]=mix(q,f,W*(1-hair)); R.append(a)
        return R
    return go
YU_FACE=[(375,120),(290,200),(215,330),(180,420),(205,520),(260,620),(330,700),(450,750),(520,690),(552,590),(572,480),(606,360),(560,220),(460,130)]
def lesspurple(L):
    """the violet light becomes the cool grey of the other shots on the wall, and warm light on the skin"""
    f=np.zeros(L[0].shape[:2],np.uint8); cv2.fillPoly(f,[np.array(YU_FACE,np.int32)],1); F=soft(f,9); R=[]
    for a in L:
        q=a.astype(np.float32); l=(q@np.array([.3,.59,.11],np.float32))[...,None]; r,g,b=[q[...,c] for c in range(3)]; m=np.clip((np.minimum(r,b)-g-4)/10,0,1)[...,None]*(1-F); k=np.clip((b-g+16)/22,0,1)[...,None]*F*np.clip((l-40)/30,0,1); n=l*np.array([.985,1.0,1.055],np.float32)*(1-F)+l*np.array([1.20,.95,.82],np.float32)*F
        R.append(mix(q,n,cv2.GaussianBlur(np.maximum(m,k)[...,0],(0,0),2.5)[...,None]*(.8+.05*F)))
    return R
Q_LEFT=[(482,300),(440,304),(414,330),(399,365),(384,410),(367,460),(351,510),(349,560),(354,602),(432,592),(427,545),(419,500),(414,450),(416,400),(424,365),(445,340),(478,325)]
Q_RIGHT=[(484,299),(520,293),(556,310),(591,350),(616,400),(633,460),(646,520),(661,570),(690,612),(690,640),(556,640),(547,600),(562,570),(580,540),(581,500),(575,470),(562,440),(549,410),(541,380),(531,350),(510,330),(490,320)]
Q_LOW1=[(300,610),(354,598),(440,592),(436,640),(430,720),(410,780),(375,830),(372,880),(392,905),(385,965),(300,965)]; Q_LOW2=[(546,600),(690,602),(703,640),(703,900),(690,965),(608,965),(600,900),(595,800),(560,740),(540,700)]
def raven(q,l):
    """brown shine becomes the shine of black hair"""
    n=np.minimum(l,l*.62+7); return n*np.array([.99,.97,1.03],np.float32),np.clip((q[...,0]-q[...,2]-2)/6,0,1)
def ravencoat(q,l):
    n,w=raven(q,l); return n,w*np.clip((q[...,1]/(q[...,0]+1)-.50)/.10,0,1)
def deepcoat(y0):
    """the washed out red of the coat becomes as deep as in the wide shot; a blue spark at the edge of the picture goes out"""
    def go(L):
        R=[]
        for a in L:
            q=a.astype(np.float32); r,g,b=[q[...,j] for j in range(3)]; w=np.clip((r-g-14)/16,0,1)*np.clip((.60-g/(r+1))/.10,0,1); w[:y0]=0; w[y0:y0+14]*=np.linspace(0,1,14)[:,None]; o=mix(q,np.stack([r*.94,g*.50,b*.54],-1),soft(w,1.2)); q=o.astype(np.float32); z=np.clip((q[...,2]-q[...,0]-12)/14,0,1); z[:,:660]=0; z[:540]=0; z[680:]=0; R.append(mix(q,q*.16+np.array([2,3,8],np.float32),soft(z,2)))
        return R
    return go
SHEN=[(252,470),(246,420),(262,378),(290,336),(330,303),(370,283),(408,282),(440,306),(463,330),(482,380),(487,440),(472,440),(458,392),(441,352),(412,331),(380,331),(340,349),(311,388),(298,428),(280,470)]
def shenhair(q,l): return (l*.9+q*.1)*.74,np.clip((q[...,0]-q[...,2]-2)/6,0,1)*np.clip((92-l[...,0])/16,0,1)
def lightsout(box,a_,b_):
    """after the platform has passed, nothing but black is outside: lights that come back in this part of the window are put out"""
    x0,y0,x1,y1=box; W=soft(np.pad(np.ones((y1-y0-16,x1-x0-16)),8),4)
    def go(L):
        R=[]
        for i,a in enumerate(L):
            t=i/max(1,len(L)-1); k=float(np.clip((t-a_)/(b_-a_),0,1)); k=k*k*(3-2*k)
            if k>0: a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); l=q.mean(-1,keepdims=True); w=np.maximum(np.clip((q[...,0]-q[...,2]-6)/8,0,1),np.clip((l[...,0]-46)/14,0,1)*(q[...,2]<q[...,0]+14)); a[y0:y1,x0:x1]=mix(q,np.minimum(l,l*.12+15)*np.array([.96,.96,1.1],np.float32),soft(w,2)*W*k)
            R.append(a)
        return R
    return go
GRADE={"phone_floor":chain(dying(SCREEN,STUTTER),push(400,940,1.09)),"look2":tracked([BEI_HAIR],strands,2.4),"ghost":push(550,722,1.10),
"red_platform":chain(tracked([QING],qinghair,2.0),tracked([QHEAD],qinghead,3.0,QING),noglow((380,1060,500,1280)),bluetrain([(0,380),(322,380),(318,560),(282,598),(250,642),(190,694),(112,762),(0,850)])),
"yu_ink":tracked(INK,ink,2.6,HAND),"bei_her":tracked([BEI2],dye,2.6),
"tao_no":emptyseat,"yu_see":chain(plainwall((0,70,205,330)),lesspurple),"red_close":chain(tracked([Q_LEFT],raven,2.2),tracked([Q_RIGHT],raven,2.2),tracked([Q_LOW1],ravencoat,2.2),tracked([Q_LOW2],ravencoat,2.2),deepcoat(590)),
"silent":tracked([SHEN],shenhair,2.2),"dark_again":lightsout((112,470,612,732),.22,.32)}
