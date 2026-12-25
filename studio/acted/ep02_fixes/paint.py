"""e2_paint.py : episode 2's start pictures, painted by hand: a clean handle plate, the same handle beside Gu Yan, an open black doorway behind the cap"""
import numpy as np,cv2,os; W="/home/user/youtube_shorts/build/work/wan/"; rng=np.random.default_rng(2)
R=lambda n: cv2.imread(W+f"still/{n}.png").astype(np.float32)
def soft(shape,pts,b): m=np.zeros(shape[:2],np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); return cv2.GaussianBlur(m,(0,0),b).astype(np.float32)[...,None]/255
def smooth(A,box):
    """fill a box from its own edges"""
    x0,y0,x1,y1=box; P=A[y0:y1,x0:x1]; h,w=P.shape[:2]; u=np.linspace(0,1,w)[None,:,None]; v=np.linspace(0,1,h)[:,None,None]; l,r,t,b=[cv2.GaussianBlur(z,(0,0),5) for z in (P[:,:2].mean(1,keepdims=True).astype(np.float32),P[:,-2:].mean(1,keepdims=True).astype(np.float32),P[:2].mean(0,keepdims=True).astype(np.float32),P[-2:].mean(0,keepdims=True).astype(np.float32))]
    l,r=[z.reshape(h,1,3) for z in (l,r)]; t,b=[z.reshape(1,w,3) for z in (t,b)]; wl,wr,wt,wb=1/(u+.02),1/(1-u+.02),1/(v+.02),1/(1-v+.02); F=(l*wl+r*wr+t*wt+b*wb)/(wl+wr+wt+wb); A[y0:y1,x0:x1]=F+rng.normal(0,1.2,(h,w,1))
H=R("handle"); smooth(H,(303,487,427,649))
B0=H.copy()      # the grey oval on the knob: each row is filled from the red on both sides, fingers are kept
for y in range(744,812):
    l,r=B0[y,318:326].mean(0),B0[y,392:400].mean(0)
    if y>785: l=B0[784,318:326].mean(0); r=B0[784,392:400].mean(0)
    u=np.linspace(0,1,66)[:,None]; H[y,326:392]=l*(1-u)+r*u
ov=np.zeros(H.shape[:2],np.uint8); cv2.ellipse(ov,(358,780),(29,36),0,0,360,255,-1); g=B0; skin=((g[...,1]>75)&(g[...,2]-g[...,0]>45)&(np.arange(H.shape[0])[:,None]>782)).astype(np.uint8)*255; skin=cv2.dilate(cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),np.ones((5,5),np.uint8)); ov[skin>0]=0; o=cv2.GaussianBlur(ov,(0,0),1.6).astype(np.float32)[...,None]/255; H=B0*(1-o)+cv2.GaussianBlur(H,(0,0),2)*o
G=R("gu_stuck"); wall=G.copy(); m=np.zeros(G.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(50,632),(196,636),(192,836),(46,832)])],255); wall=cv2.inpaint(G.astype(np.uint8),m,7,cv2.INPAINT_TELEA).astype(np.float32); wall=np.where(m[...,None]>0,cv2.GaussianBlur(wall,(0,0),9)+rng.normal(0,1.5,G.shape[:2])[...,None],G)
k=.70; K=H.copy(); g_=np.linspace(1,.78,72)[:,None,None]; K[762:834]=K[690:762][::-1]*g_; K[762:834]=np.clip(K[762:834],0,255); c=K[428:836,268:468]; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=c.shape[:2]; X,Y=48,606; src=c*np.array([.97,.93,.93],np.float32)
# the wall around the handle is this picture's own wall: only plate and knob are taken over
pm=np.zeros(G.shape[:2],np.uint8); f=lambda x,y: (X+int((x-268)*k),Y+int((y-428)*k)); cv2.rectangle(pm,f(279,434),f(457,692),255,-1); cv2.ellipse(pm,f(358,762),(int(76*k),int(71*k)),0,0,360,255,-1); a=cv2.GaussianBlur(pm,(0,0),.9).astype(np.float32)[...,None]/255
full=np.zeros_like(G); full[Y:Y+h,X:X+w]=src; full[Y:Y+h,X:X+w][int((762-428)*k)-4:int((762-428)*k)+5]=cv2.GaussianBlur(full[Y:Y+h,X:X+w],(0,0),3)[int((762-428)*k)-4:int((762-428)*k)+5]
sh=cv2.GaussianBlur(np.roll(pm,(5,2),(0,1)),(0,0),6).astype(np.float32)[...,None]/255; T=wall*(1-.30*sh)*(1-a)+full*a
skin=((G[...,2]-G[...,0]>24)&(G[...,1]>62)&(np.arange(G.shape[0])[:,None]>838)).astype(np.uint8)*255; skin[:,:118]=0; yy_,xx_=np.mgrid[:G.shape[0],:G.shape[1]]; skin[(xx_<166)&(yy_<845+(166-xx_)*.62)]=0; skin=cv2.morphologyEx(cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),cv2.MORPH_CLOSE,np.ones((11,11),np.uint8)); s=cv2.GaussianBlur(skin,(0,0),.9).astype(np.float32)[...,None]/255; G=T*(1-s)+G*s
C=R("cap"); hh=C.shape[0]; yy=np.arange(hh,dtype=np.float32)[:,None,None]; dark=np.array([11,8,7],np.float32)+np.array([26,24,23],np.float32)*np.clip((yy-585)/80,0,1)**2; a=soft(C.shape,[(229,-20),(543,-20),(547,662),(224,662)],2.5); C=C*(1-a)+(dark+rng.normal(0,1.3,C.shape[:2])[...,None])*a
os.makedirs(W+"start2",exist_ok=True)
for n,I in (("handle",H),("gu_stuck",G),("cap",C)): cv2.imwrite(W+f"still/{n}_p.png",I.clip(0,255).astype(np.uint8))
S=np.zeros((1000,1650,3),np.uint8)
for i,I in enumerate((H,G,C)): S[:,i*550:(i+1)*550]=cv2.resize(I.clip(0,255).astype(np.uint8),(550,1000),interpolation=cv2.INTER_AREA)
cv2.imwrite(W+"x1.jpg",S)
