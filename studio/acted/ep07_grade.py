"""colour corrections of acted episode 7: NAME -> function on the list of frames; the tools are those of episodes 5 and 6"""
from e6_grade import *
JACKET=[(62,640),(150,625),(300,622),(560,622),(566,700),(560,760),(592,808),(584,850),(640,960),(676,1100),(676,1279),(40,1279),(40,700)]
def nohaze(L):
    """a violet veil over the brown jacket (a reflection the model invented) is taken away: only the extra blue goes, the leather stays"""
    m=np.zeros(L[0].shape[:2],np.uint8); cv2.fillPoly(m,[np.array(JACKET,np.int32)],255); m=soft(m/255.,5); R=[]
    for a in L:
        q=a.astype(np.float32); r,g,b=q[...,0],q[...,1],q[...,2]; h=np.clip(b-np.maximum(g*.93,r*.52),0,None); h=h*(1-np.clip((b-1.75*r-30)/25,0,1)); h=cv2.GaussianBlur(h,(0,0),1.2)
        n=(q-h[...,None]*np.array([.68,.62,1.12],np.float32)).clip(0); R.append(mix(q,n,m))
    return R
RED7=[(18,120),(146,186),(140,234),(12,184)]
def redonly(q,l): return np.zeros_like(q)+np.array([196,24,20],np.float32)*(.9+.1*(cv2.GaussianBlur(l,(0,0),10)[...,None]/90).clip(.6,1.3)),np.clip((q[...,0]-q[...,2]-58)/30,0,1)
WHITE8=[(570,75),(514,114),(617,168),(615.5,100)]; RED8=[(474,146),(507,119),(619,178),(621,229)]; RED9=[(695,152),(704,157),(704,203),(695,199)]
def flat(col):
    """letters disappear: the whole patch takes one plain colour that follows the light of the scene a little"""
    def f(q,l): n=cv2.GaussianBlur(np.random.default_rng(5).normal(0,2.5,l.shape[:2]).astype(np.float32),(0,0),.9)[...,None]; return np.zeros_like(q)+np.array(col,np.float32)*(.9+.1*(cv2.GaussianBlur(l,(0,0),16)[...,None]/95).clip(.7,1.3))+n,np.ones(q.shape[:2],np.float32)
    return f
ROOF=[(430,60),(612,40),(618,260),(560,300),(500,150),(440,130)]
GLASS=[(-20,40),(80,40),(77,250),(54,500),(43,700),(-20,760)]; PANEL=[(58,455),(116,455),(112,535),(54,535)]
def stillwindow(k0,dots):
    """the train stands still, so nothing passes the window: the calm window of frame k0 stays for the whole shot and follows the tiny camera drift"""
    def go(L):
        P=L[k0].astype(np.float32).copy(); x0,y0,x1,y1=dots; t=np.linspace(0,1,y1-y0)[:,None,None]; P[y0:y1,x0:x1]=P[y0-6:y0,x0:x1].mean(0)*(1-t)+P[y1:y1+6,x0:x1].mean(0)*t
        g0=cv2.cvtColor(L[k0],cv2.COLOR_RGB2GRAY); h,w=g0.shape; m=np.zeros((h,w),np.uint8); m[60:700,30:135]=255; p=cv2.goodFeaturesToTrack(g0,200,.004,5,mask=m); a_=np.zeros((h,w),np.uint8); cv2.fillPoly(a_,[np.array(GLASS,np.int32)],255); b_=np.zeros((h,w),np.uint8); cv2.fillPoly(b_,[np.array(PANEL,np.int32)],255); R=[]
        for f in L:
            n,ok,_=cv2.calcOpticalFlowPyrLK(g0,cv2.cvtColor(f,cv2.COLOR_RGB2GRAY),p,None,winSize=(25,25),maxLevel=3); ok=ok[:,0]==1; d=np.median((n-p)[ok].reshape(-1,2),0); M=np.array([[1,0,d[0]],[0,1,d[1]]],np.float32); W=lambda i: cv2.warpAffine(i,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            q=f.astype(np.float32); v=W(P); g=q[380:440,60:100].mean((0,1))/v[380:440,60:100].mean((0,1)); q=mix(q,v,soft(W(a_)/255.,2.0)).astype(np.float32); R.append(mix(q,v*g,soft(W(b_)/255.,9)))
        return R
    return go
RED10=[(-12,119),(93,163),(95,221),(-12,190)]
GRADE={"zhou_count":stillwindow(12,(0,485,38,540)),"shen_enough":tracked([RED10],flat((158,7,9)),1.3,[(0,60),(240,60),(240,330),(0,330)]),"zhou_guess":chain(tracked([RED8,RED9],flat((106,12,16)),1.2,ROOF),tracked([WHITE8],flat((128,129,140)),1.2,ROOF)),"zhou_drove":nohaze,"yu_know":tracked([RED7],redonly,1.4,[(0,60),(150,60),(150,330),(0,330)])}
