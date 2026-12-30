"""colour corrections of acted episode 10: NAME -> function on the list of frames; the tools are those of episodes 5 to 9"""
from e9_grade import *
def track(L,area):
    """how the wall inside the outline 'area' moves: one matrix per frame, from clip frame 0"""
    g0=cv2.cvtColor(L[0],cv2.COLOR_RGB2GRAY); h,w=g0.shape; m=np.zeros((h,w),np.uint8); [cv2.fillPoly(m,[np.array(P,np.int32)],255) for P in area]
    p=cv2.goodFeaturesToTrack(g0,220,.01,6,mask=m); M=np.eye(3); T=[M]; a=g0
    for f in L[1:]:
        b=cv2.cvtColor(f,cv2.COLOR_RGB2GRAY); n,ok,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(25,25),maxLevel=3); ok=ok[:,0]==1; A,_=cv2.estimateAffinePartial2D(p[ok],n[ok],ransacReprojThreshold=2); M=np.vstack([A,[0,0,1]])@M; T.append(M); p=n[ok]; a=b
        if len(p)<60: p=cv2.goodFeaturesToTrack(b,220,.01,6,mask=cv2.warpAffine(m,M[:2],(w,h)))
    return T
def erase(polys,area,ref,tol=34,sig=16,grow=9,noise=2.2,dark=None,top=None):
    """a made-up sign disappears: the bare wall around it (colour like ref) flows over it; dark: large things darker than this in front of the wall stay; top: (y0,y1) the change sets in softly"""
    def go(L):
        T=track(L,area); h,w=L[0].shape[:2]; R=[]; rng=np.random.default_rng(7); X=np.array([p for P in polys for p in P],float); x0,y0=np.maximum(X.min(0)-70,0).astype(int); x1,y1=np.minimum(X.max(0)+70,[w,h]).astype(int)
        for a,M in zip(L,T):
            m=np.zeros((h,w),np.uint8)
            for P in polys: q=(M@np.c_[np.array(P,float),np.ones(len(P))].T)[:2].T; cv2.fillPoly(m,[np.round(q*8).astype(np.int32)],255,cv2.LINE_AA,3)
            m=m[y0:y1,x0:x1]/255.; q=a[y0:y1,x0:x1].astype(np.float32); big=cv2.dilate((m>.05).astype(np.uint8),np.ones((grow,grow),np.uint8)).astype(np.float32); near=(np.abs(blur(q,1.2)-np.array(ref,np.float32)).max(-1)<tol).astype(np.float32); near=cv2.erode(near,np.ones((3,3),np.uint8))
            ok=(near*(1-big))[...,None]; f=blur(q*ok,sig)/(blur(ok[...,0],sig)[...,None]+1e-4); s=np.clip(blur(ok[...,0],sig)/.004,0,1)[...,None]; f=f*s+np.array(ref,np.float32)*(1-s); f=f+cv2.GaussianBlur(rng.normal(0,noise,f.shape[:2]).astype(np.float32),(0,0),.9)[...,None]
            w2=cv2.GaussianBlur(cv2.dilate(m.astype(np.float32),np.ones((5,5),np.uint8)),(0,0),1.8)[...,None]
            if dark:
                g=blur(q.mean(-1),1.0); c,lab,st,_=cv2.connectedComponentsWithStats((g<dark+10).astype(np.uint8)); big2=np.isin(lab,[j for j in range(1,c) if st[j,cv2.CC_STAT_AREA]>6000]).astype(np.uint8); near2=cv2.dilate(big2,np.ones((5,5),np.uint8)); w2=w2*blur(1-near2*np.clip(1-(g-dark)/12,0,1).astype(np.float32),1.0)[...,None]
            if top: w2=w2*np.clip((np.arange(y0,y1,dtype=np.float32)-top[0])/(top[1]-top[0]),0,1)[:,None,None]
            a=a.copy(); a[y0:y1,x0:x1]=mix(q,f,w2); R.append(a)
        return R
    return go
def window(box,k=(.62,.66,.74),soft_=14):
    """a yellow band in the dark window becomes a dim cool light; box x0,y0,x1,y1"""
    def go(L):
        x0,y0,x1,y1=box; R=[]; h,w=y1-y0,x1-x0; W=np.ones((h,w),np.float32); r=np.linspace(0,1,soft_); W[:soft_]*=r[:,None]; W[-soft_:]*=r[::-1,None]; W[:,-soft_:]*=r[::-1]
        if x0>0: W[:,:soft_]*=r
        for a in L:
            a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); b=blur(q,1.2); m=np.clip((np.minimum(b[...,0],b[...,1]*1.25)-b[...,2]-12)/20,0,1); m=blur(cv2.dilate(m,np.ones((7,7),np.uint8)),1.6)*W; l=q.mean(-1,keepdims=True); a[y0:y1,x0:x1]=mix(q,l*np.array(k,np.float32),m[...,None]); R.append(a)
        return R
    return go
def grey(box,soft_=24):
    """a violet haze on the wall becomes plain grey"""
    def go(L):
        x0,y0,x1,y1=box; R=[]; h,w=y1-y0,x1-x0; r=np.linspace(0,1,soft_,dtype=np.float32); W=np.ones((h,w),np.float32); W[:soft_]*=r[:,None]; W[-soft_:]*=r[::-1,None]; W[:,:soft_]*=r; W[:,-soft_:]*=r[::-1]
        for a in L:
            a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); b=blur(q,2.5); m=np.clip((b[...,2]-b[...,1]-4)/8,0,1)*np.clip((20-(b[...,0]-b[...,2]))/10,0,1); m=blur(m,2)*W; l=(q@np.array([.3,.59,.11],np.float32))[...,None]; a[y0:y1,x0:x1]=mix(q,l*np.array([1.0,.985,1.05],np.float32)*1.06,m[...,None]); R.append(a)
        return R
    return go
def crown(q,l): d=blur(q[...,0]-q[...,2],1.2); return (l*.42+4)*np.array([.99,.98,1.03],np.float32),np.clip((36-d)/12,0,1)*np.clip((205-l[...,0])/25,0,1)
HAIR=[[(388,34),(380,62),(360,104),(346,134),(300,190),(262,262),(236,332),(206,424),(168,530),(150,520),(124,430),(122,330),(142,225),(200,118),(262,62),(330,30)],[(404,34),(424,88),(440,132),(500,196),(548,272),(594,372),(636,466),(658,430),(656,300),(626,200),(580,118),(515,62),(450,30)]]
def flash(k0,k1,box):
    """a light that flashes for a few frames in the dark window beside her neck: the window stays dark; skin is redder and is not touched"""
    def go(L):
        x0,y0,x1,y1=box; R=[]
        for k,a in enumerate(L):
            if k0<=k<=k1:
                a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); b=blur(q,1.0); m=np.clip((20-(b[...,0]-b[...,2]))/6,0,1)*np.clip((b.mean(-1)-12)/8,0,1); m=blur(cv2.dilate(m.astype(np.float32),np.ones((3,3),np.uint8)),.8); e=np.ones(m.shape,np.float32); r=np.linspace(0,1,10); e[:10]*=r[:,None]; e[-10:]*=r[::-1,None]; a[y0:y1,x0:x1]=mix(q,np.zeros_like(q)+np.array([9,8,9],np.float32),(m*e)[...,None])
            R.append(a)
        return R
    return go
GRADE={"yu_dawn":erase([[(118,110),(150,110),(174,150),(168,190),(152,238),(110,206),(114,160)],[(36,58),(57,58),(57,122),(34,106)]],[[(0,40),(230,40),(160,300),(0,300)]],(224,200,182),44),
"yu_hand10":chain(erase([[(-20,-20),(150,-20),(162,2),(196,24),(228,47),(222,58),(160,108),(-20,34)]],[[(0,0),(440,0),(260,220),(0,220)]],(112,104,112),26),erase([[(172,264),(220,280),(217,312),(166,295)]],[[(0,190),(280,280),(260,330),(0,330)]],(172,152,162),40)),
"tao_woman":erase([[(20,276),(66,220),(132,294),(96,346)]],[[(0,130),(130,130),(180,300),(100,360),(0,360)]],(208,196,222),34),
"shen_want":erase([[(93,130),(204,184),(184,276),(162,328),(22,288),(56,200)]],[[(0,100),(100,100),(240,200),(200,340),(0,300)]],(158,150,162),30,20),
"yu_sister":erase([[(683,36),(724,36),(724,196),(681,196)],[(675,232),(724,232),(724,302),(678,302)]],[[(600,0),(704,0),(704,400),(610,400)]],(196,188,202),40,14),
"gu_quiet":window((0,520,184,650)),"yu_alone":erase([[(115,438),(126,436),(154,452),(152,472),(114,462)]],[[(0,380),(300,440),(300,540),(0,480)]],(44,40,42),26,9),"tao_insane":grey((540,230,665,680)),
"yu_truth":chain(flash(76,90,(296,425,372,530)),erase([[(-60,430),(166,430),(166,640),(150,680),(122,800),(108,960),(-60,960)]],[[(0,150),(170,150),(170,520),(0,520)]],(158,144,144),40,60,3,2.0,112,(435,540))),
"yu_down":chain(tracked(HAIR,crown,7,[(170,140),(600,140),(640,900),(180,900)]),erase([[(-40,232),(20,240),(103,284),(98,350),(-40,326)]],[[(0,120),(100,180),(110,520),(0,520)]],(196,190,208),40,16)),
"yu_ahead":erase([[(-60,652),(6,652),(6,716),(-60,716)]],[[(0,480),(130,480),(130,720),(0,720)]],(206,199,210),34,14)}
