"""colour corrections of acted episode 3: NAME -> function on the list of frames"""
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
GRADE=dict(yu_police=darker((262,205,560,446),lambda q,l:(q[...,2]-q[...,0]>4)&(l>30),.42),bei_worry=darker((70,120,598,478),lambda q,l:((q.max(-1)-q.min(-1))/(q.max(-1)+1)<.33)&(l>30)&(l<170),.62),police=chain(rub((398,374,454,404),19,False),rub((384,770,474,804),19,False),cctv),yu_tear=realtear(((437,335),(444,375),(450,415),(452,470),(453,535)),17,((441,318),(447,365),(452,420),(454,480),(452,540),(447,600)),look=1.35),qing_board=rub((352,316,512,382),27,True),gone=greyceiling,bei_coat=chain(rub((26,258,118,340),23,False),rub((112,300,200,390),13,False)),qing_smile=brownstreak((450,118,600,300),(372,130,560,300),wisp=(316,48,408,168)),listen2=blackhair((228,300,452,428),(325,290,548,424)),yu_go=bluesigns)
