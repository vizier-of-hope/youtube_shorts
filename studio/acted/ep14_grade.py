"""colour corrections and camera moves of acted episode 14; the tools are those of episodes 5 to 13"""
from e13_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.imread(W0+f"start2/e14_{n}.png")[:,:,::-1].astype(np.float32)
def fadeout(i,n,a): return a*(.95-.55*np.clip((i-n*.55)/(n*.45),0,1))
def flick(i,n,a): return a*(1-.38*max(0,np.sin(i*.9))*(np.sin(i*.31)>.55)+.04*np.sin(i*.5))
def lockcam(i,n):
    k=i-14; dx,dy=shake(max(k,0),.012,4) if k>=0 else (0,0); z=1.25+.35*i/(n-1); return z,.5+dx,.545+dy,0
def turnlock(name="lock14"):
    """the lock snaps shut after half a second: a jolt and flickering light while the camera moves in"""
    def go(L):
        s=G13.pic(name); h,w=s.shape[:2]; R=[]; n=len(L); rng=np.random.default_rng(5)
        for i in range(n):
            z,cx,cy,_=lockcam(i,n); M=np.float32([[z,0,w/2-cx*w*z],[0,z,h/2-cy*h*z]]); R.append((flick(i,n,cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101))+rng.normal(0,1.5,(h,w,1))).clip(0,255).astype(np.uint8))
        return R
    return go
def soft(m,s): return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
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

GRADE={"depot14":move("depot14",slow(1.03,1.3,.5,.47),flick),"shen_tears":realtear([(285,512),(280,600),(279,690)],1,[(286,500),(279,560),(276,640),(281,740)],1.0),"yu_gone14":blackhair((250,430,240,260),(370,470,88,130),.7),"yu_eyes14":blackhair((370,330,310,340),(345,520,215,300),.72),"bei_still14":blackhair((335,300,240,175),(375,500,125,140),.7),"yu_dead14":blackhair((410,350,320,360),(395,570,222,320),.72),"key14":move("key14",slow(1.15,1.45,.62,.62),fadeout),"lock14":turnlock(),"shen_hands14":move("shen_hands14",slow(1.05,1.18,.55,.6))}
