"""e8_print.py : lays printed or written ink onto a blank paper ticket held in the hand. The ink follows the outline of the paper and stays behind the fingers.
printed(PNG, corners of the paper in clip frame 0 (top left, top right, bottom right, bottom left, as the text runs), paper(q)->0..1)"""
import sys; import numpy as np,cv2
W_="/tmp/claude-0/s/943993868521/scratchpad/wan/"
def beige(q):
    """how much a pixel looks like the pale paper: light, a little yellow; the jacket is far more yellow, skin is redder, the collar is grey-white"""
    r,g,b=[cv2.GaussianBlur(q[...,i],(0,0),1.0) for i in range(3)]; l=(r+g+b)/3
    return np.clip((l-105)/25,0,1)*np.clip((r-b+10)/10,0,1)*np.clip((95-(r-b))/18,0,1)*np.clip((26-(r-g))/8,0,1)
def printed(png,C,paper=beige,strength=.92,fresh=None):
    C=np.array(C,np.float32); ink=cv2.imread(W_+png,cv2.IMREAD_UNCHANGED).astype(np.float32); ih,iw=ink.shape[:2]; al=ink[...,3:]/255; col=ink[...,2::-1]
    H0=cv2.getPerspectiveTransform(np.array([[0,0],[iw,0],[iw,ih],[0,ih]],np.float32),C)
    rg=np.random.default_rng(7); grain=cv2.GaussianBlur(rg.normal(0,14,(ih,iw)).astype(np.float32),(0,0),3)*1.6+cv2.GaussianBlur(rg.normal(0,300,(ih,iw)).astype(np.float32),(0,0),40)*1.3      # fibres and stains of old paper
    def go(L):
        h,w=L[0].shape[:2]; pad=26; x0,y0=np.maximum(C.min(0)-pad,0).astype(int); x1,y1=np.minimum(C.max(0)+pad,[w,h]).astype(int)
        P=[paper(f.astype(np.float32)) for f in L]; hull=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(hull,C.astype(np.int32),255); near=cv2.dilate(hull,np.ones((41,41),np.uint8))
        t=cv2.GaussianBlur(P[0].astype(np.float32),(0,0),2.5); M=np.eye(2,3,dtype=np.float32); T=[]; cc=[]
        for p in P:
            try: c,M=cv2.findTransformECC(t,cv2.GaussianBlur(p.astype(np.float32),(0,0),2.5),M.copy(),cv2.MOTION_AFFINE,(3,60,1e-5),near,5)
            except cv2.error: c=0
            T.append(M.copy()); cc.append(c)
        T=np.array(T); k=np.array([1,2,3,2,1],float); k/=k.sum(); T=np.stack([np.tensordot(k,T[np.clip(np.arange(i-2,i+3),0,len(T)-1)],1) for i in range(len(T))]).astype(np.float32); print("ticket followed, worst match %.3f"%min(cc))
        R=[]
        for f,M,p in zip(L,T,P):
            H=np.vstack([M,[0,0,1]])@H0; s=1.0
            a=cv2.warpPerspective(cv2.GaussianBlur(al,(0,0),1.6),H,(w,h),flags=cv2.INTER_AREA); c=cv2.warpPerspective(cv2.GaussianBlur(col*al,(0,0),1.6),H,(w,h),flags=cv2.INTER_AREA); c=c/np.maximum(a[...,None],1e-3)
            q=f.astype(np.float32)
            if fresh is None:
                hol=cv2.morphologyEx((p>.35).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); v=cv2.GaussianBlur(cv2.erode(hol,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.1)
            else:      # the scribbles the model drew are wiped away: plain old paper that keeps the light of the scene, only in front of the fingers it stops
                full=cv2.warpPerspective(np.full((ih,iw),255,np.uint8),H,(w,h),flags=cv2.INTER_AREA); v=cv2.GaussianBlur(cv2.erode(full,np.ones((3,3),np.uint8)).astype(np.float32)/255,(0,0),.9); b_=cv2.GaussianBlur(q,(0,0),1.6)
                skin=((b_[...,0]-b_[...,1])>30).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(skin); skin=np.isin(lab,[i for i in range(1,n) if st[i,4]>900]).astype(np.uint8); skin=cv2.GaussianBlur(cv2.morphologyEx(skin,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),1.3); v=v*(1-np.clip(skin*1.15,0,1))
                l=q.mean(-1); ok=((full>250)&(skin<.05)).astype(np.float32); low=cv2.GaussianBlur(l*ok,(0,0),15)/(cv2.GaussianBlur(ok,(0,0),15)+1e-3); np_=cv2.warpPerspective(grain,H,(w,h),flags=cv2.INTER_LINEAR); q=q*(1-v[...,None])+(np.array(fresh,np.float32)*(low/np.mean(fresh))[...,None]+np_[...,None])*v[...,None]
            sh=(cv2.GaussianBlur(q,(0,0),6).mean(-1,keepdims=True)/205).clip(.35,1.15); n=c*sh*1.05+6; m=(a*v*strength)[...,None]; R.append((q*(1-m)+n*m).clip(0,255).astype(np.uint8))
        return R
    return go
if __name__=="__main__":
    sys.path[:0]=[W_]; from sr import rd
    out,take,png=sys.argv[1:4]; C=eval(sys.argv[4]); z=[int(v) for v in sys.argv[5].split(",")]; A=rd(W_+"out/"+take+".mp4")[8:]; A=[cv2.resize(f,(704,1280),interpolation=cv2.INTER_CUBIC) for f in A]; B=printed(png,C)(A)
    x0,y0,x1,y1=z; pick=[int(k) for k in np.linspace(0,len(A)-1,6)]; cv2.imwrite(W_+out,np.vstack([np.hstack([cv2.resize(X[k][y0:y1,x0:x1],None,fx=1.3,fy=1.3,interpolation=cv2.INTER_CUBIC) for k in pick]) for X in (A,B)])[...,::-1],[1,92])
