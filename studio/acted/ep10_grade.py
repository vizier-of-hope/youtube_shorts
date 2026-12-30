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
def erase(polys,area,ref,tol=34,sig=16,grow=9,noise=2.2):
    """a made-up sign disappears: the bare wall around it (colour like ref) flows over it"""
    def go(L):
        T=track(L,area); h,w=L[0].shape[:2]; R=[]; rng=np.random.default_rng(7); X=np.array([p for P in polys for p in P],float); x0,y0=np.maximum(X.min(0)-70,0).astype(int); x1,y1=np.minimum(X.max(0)+70,[w,h]).astype(int)
        for a,M in zip(L,T):
            m=np.zeros((h,w),np.uint8)
            for P in polys: q=(M@np.c_[np.array(P,float),np.ones(len(P))].T)[:2].T; cv2.fillPoly(m,[np.round(q*8).astype(np.int32)],255,cv2.LINE_AA,3)
            m=m[y0:y1,x0:x1]/255.; q=a[y0:y1,x0:x1].astype(np.float32); big=cv2.dilate((m>.05).astype(np.uint8),np.ones((grow,grow),np.uint8)).astype(np.float32); near=(np.abs(blur(q,1.2)-np.array(ref,np.float32)).max(-1)<tol).astype(np.float32); near=cv2.erode(near,np.ones((3,3),np.uint8))
            ok=(near*(1-big))[...,None]; f=blur(q*ok,sig)/(blur(ok[...,0],sig)[...,None]+1e-4); s=np.clip(blur(ok[...,0],sig)/.004,0,1)[...,None]; f=f*s+np.array(ref,np.float32)*(1-s); f=f+cv2.GaussianBlur(rng.normal(0,noise,f.shape[:2]).astype(np.float32),(0,0),.9)[...,None]
            w2=cv2.GaussianBlur(cv2.dilate(m.astype(np.float32),np.ones((5,5),np.uint8)),(0,0),1.8)[...,None]; a=a.copy(); a[y0:y1,x0:x1]=mix(q,f,w2); R.append(a)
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
GRADE={"yu_dawn":erase([[(118,110),(150,110),(174,150),(168,190),(152,238),(110,206),(114,160)],[(36,58),(57,58),(57,122),(34,106)]],[[(0,40),(230,40),(160,300),(0,300)]],(224,200,182),44),
"yu_hand10":chain(erase([[(-20,-20),(150,-20),(162,2),(196,24),(228,47),(222,58),(160,108),(-20,34)]],[[(0,0),(440,0),(260,220),(0,220)]],(112,104,112),26),erase([[(172,264),(220,280),(217,312),(166,295)]],[[(0,190),(280,280),(260,330),(0,330)]],(172,152,162),40)),
"tao_woman":erase([[(20,276),(66,220),(132,294),(96,346)]],[[(0,130),(130,130),(180,300),(100,360),(0,360)]],(208,196,222),34),
"shen_want":erase([[(93,130),(204,184),(184,276),(162,328),(22,288),(56,200)]],[[(0,100),(100,100),(240,200),(200,340),(0,300)]],(158,150,162),30,20),
"yu_sister":erase([[(683,36),(724,36),(724,196),(681,196)],[(675,232),(724,232),(724,302),(678,302)]],[[(600,0),(704,0),(704,400),(610,400)]],(196,188,202),40,14),
"gu_quiet":window((0,520,184,650)),"yu_alone":erase([[(115,438),(126,436),(154,452),(152,472),(114,462)]],[[(0,380),(300,440),(300,540),(0,480)]],(44,40,42),26,9),"tao_insane":grey((540,230,665,680))}
