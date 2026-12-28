"""colour corrections of acted episode 4: NAME -> function on the list of frames"""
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
QUIFF=[(333, 215), (331, 227), (334, 248), (348, 244), (361, 235), (373, 228), (394, 220), (417, 218), (444, 224), (465, 227), (482, 235), (493, 244), (490, 262), (488, 281), (493, 296), (505, 292), (508, 262), (505, 208), (494, 206), (482, 214), (482, 192), (475, 179), (455, 167), (432, 162), (405, 160), (382, 165), (361, 172), (348, 183), (338, 200)]
TOP=[(290, 221), (352, 215), (365, 220), (415, 218), (478, 228), (504, 242), (491, 263), (491, 313), (478, 348), (465, 382), (440, 409), (415, 430), (406, 435), (398, 407), (378, 399), (340, 400), (309, 400), (293, 410), (287, 485), (174, 460), (170, 366), (196, 294), (234, 251)]
TAIL=[(143, 494), (168, 493), (190, 510), (182, 560), (190, 591), (229, 624), (209, 654), (195, 679), (199, 704), (210, 722), (174, 760), (140, 879), (84, 879), (85, 660), (95, 591), (114, 538)]
def dye(q,l):
    """grey sheen on black hair becomes a soft dark shine; skin, coat and lamps are left alone (they are warm or bright)"""
    d=np.abs(q[...,0]-q[...,2]); return (l*.8+q*.2)*np.clip(.46+9/(l+1),.46,1),np.clip((26-d)/10,0,1)*np.clip((l[...,0]-24)/16,0,1)*np.clip((175-l[...,0])/20,0,1)
SHEN2=[(-90,300),(60,292),(140,286),(250,296),(300,330),(302,392),(262,404),(238,428),(208,462),(152,512),(142,560),(128,604),(60,598),(0,584),(-90,584)]
SHEN2A=[(20,330),(200,345),(200,440),(140,500),(130,585),(20,560)]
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
CALM={0:[(514,384),(592,396),(602,480),(600,605),(545,592),(482,532),(478,500),(512,410)],.22:[(524,382),(602,396),(612,480),(612,605),(552,592),(497,530),(490,500),(524,408)],.3:[(526,382),(604,392),(614,480),(612,610),(556,592),(500,528),(497,490),(518,420)],
 .36:[(522,378),(585,385),(605,480),(612,612),(560,585),(502,530),(498,490),(518,420)],.42:[(526,385),(570,395),(596,480),(598,598),(555,575),(500,528),(488,495),(519,425)],.5:[(530,395),(575,400),(602,480),(596,590),(550,572),(502,530),(490,495),(527,430)],
 .62:[(534,400),(578,405),(604,485),(592,595),(550,572),(505,530),(494,495),(532,435)],.8:[(548,405),(585,412),(615,490),(604,592),(556,572),(514,530),(505,495),(546,437)],1:[(553,405),(592,412),(620,490),(610,594),(562,575),(517,535),(510,495),(552,440)]}
c0=[(345,330),(380,293),(440,283),(500,306),(527,380),(507,416),(480,408),(455,395),(420,375),(395,345),(365,335)]; c5=[(400,302),(440,283),(490,286),(534,330),(538,398),(527,408),(505,403),(480,393),(462,360),(450,330),(425,317)]
CROWN={0:c0,.22:[(x+10,y) for x,y in c0],.45:c5,.62:[(x+4,y) for x,y in c5],1:[(x+22,y) for x,y in c5]}
GRADE=dict(gu_shout=chain(tracked([QUIFF],black),rub((0,190,64,320),25,True)),
 yu_hear=tracked([TOP,TAIL],unred),
 shen_wind2=tracked([SHEN2],dye,4,SHEN2A), tao_rule=nofigure((82,490,172,650)),
 yu_calm=chain(keyed(CALM,tail),keyed(CROWN,crown,5,.8)))
