"""vfix.py NAME.. : repair lettering in finished takes -> out/TAKE_fix.mp4. wan/vfix.json: NAME -> {take, ref, roi:[x0,y0,x1,y1], fill:[polygons], card:[4 corners], scale}
fill: paint a polygon smoothly from its own edges; card: draw the emergency-handle notice into the quad. The repaired patch is made once, on frame `ref`, and follows the camera (tracked on what surrounds it)."""
import sys,json,subprocess,os; import numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont,ImageFilter; W="/home/user/youtube_shorts/build/work/wan/"; sys.path.insert(0,W); from sr import rd
FONT="/home/user/youtube_shorts/assets/fonts/NotoSansSC_700Bold.ttf"; cv2.setNumThreads(1); rng=np.random.default_rng(1)
def fill(P,Q,lv=6):
    if lv and min(P.shape[:2])>16:
        h,w=P.shape[:2]; H,X=h//2*2,w//2*2; k=(~Q[:H,:X]).astype(np.float32).reshape(H//2,2,X//2,2); s=k.sum((1,3)); c=(P[:H,:X].reshape(H//2,2,X//2,2,3)*k[...,None]).sum((1,3))/np.maximum(s,1)[...,None]; P=np.where(Q[...,None],cv2.resize(fill(c.astype(np.float32),s==0,lv-1),(w,h)),P)
    else: P=np.where(Q[...,None],P[~Q].mean(0),P)
    for _ in range(300): p=np.pad(P,((1,1),(1,1),(0,0)),"edge"); P=np.where(Q[...,None],(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4,P)
    return P.astype(np.float32)
def card():
    I=Image.new("RGB",(420,540),(236,232,236)); d=ImageDraw.Draw(I); F=lambda s: ImageFont.truetype(FONT,s); c=lambda y,t,s,f: d.text((210,y),t,font=F(s),fill=f,anchor="mm")
    d.rectangle((0,0,420,128),fill=(176,24,28)); c(64,"紧急手柄",82,(245,240,240)); c(210,"紧急情况下",66,(30,28,32)); c(300,"向下拉动",66,(30,28,32)); d.line((40,365,380,365),fill=(120,116,120),width=4); c(415,"非紧急情况",50,(150,22,26)); c(485,"严禁使用",50,(150,22,26)); return np.asarray(I)
for n in sys.argv[1:]:
    J=json.load(open(W+"vfix.json"))[n]; A=rd(W+f"out/{J['take']}.mp4").copy(); h,w=A.shape[1:3]; O=[]
    for R in J["fix"]:
        x0,y0,x1,y1=R["roi"]; r=R.get("ref",12); G=A[r][y0:y1,x0:x1].astype(np.float32); m=np.zeros(G.shape[:2],np.uint8); P=G.copy()
        for q in R.get("fill",[]):
            k=np.zeros_like(m); cv2.fillPoly(k,[np.array([[x-x0,y-y0] for x,y in q],np.int32)],255); P=fill(P,k>0); m|=k
        for z in R.get("plane",[]):      # an even, slightly shaded surface fitted to the clean pixels of the polygon: keep = the share of them to trust, from the dark or the light end
            k=np.zeros_like(m); cv2.fillPoly(k,[np.array([[x-x0,y-y0] for x,y in z["poly"]],np.int32)],255); ys,xs=np.where(k>0); v=G[ys,xs]; l=v[:,z.get("by",1)]; ok=l<=np.percentile(l,z["keep"]) if z["keep"]>0 else l>=np.percentile(l,100+z["keep"])
            X=np.c_[xs,ys,np.ones(len(xs))].astype(np.float32); C=np.linalg.lstsq(X[ok],v[ok],rcond=None)[0]; P[ys,xs]=X@C; m|=k
        for z in R.get("skin",[]):       # stubble or a moustache back to bare skin: colour from a clean patch of the same face, most of the darkness lifted
            k=np.zeros_like(m); cv2.fillPoly(k,[np.array([[x-x0,y-y0] for x,y in z["poly"]],np.int32)],255); a,b,c,d=z["from"]; S=np.median(A[r][b:d,a:c].reshape(-1,3),0); Ls=S.mean(); L=cv2.GaussianBlur(G.mean(-1),(0,0),z.get("blur",1.2)); t=L+z.get("lift",.75)*np.maximum(z.get("to",.9)*Ls-L,0); P=np.where(k[...,None]>0,S[None,None]*(t/Ls)[...,None],P); m|=k
        P=np.where(m[...,None]>0,P+rng.normal(0,1.3,m.shape)[...,None],P)
        if "card" in R:
            C=card(); q=np.array([[x-x0,y-y0] for x,y in R["card"]],np.float32); H=cv2.getPerspectiveTransform(np.array([[0,0],[420,0],[420,540],[0,540]],np.float32),q); s=420/(q[1][0]-q[0][0]); C=cv2.GaussianBlur(C,(0,0),s*R.get("soft",.55)); C=cv2.warpPerspective(C,H,(m.shape[1],m.shape[0]),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); k=np.zeros_like(m); cv2.fillPoly(k,[np.round(q).astype(np.int32)],255)
            P=np.where(k[...,None]>0,C+rng.normal(0,1.3,m.shape)[...,None],P); m|=k
        ring=(cv2.dilate(m,np.ones((3,3)),iterations=2)==0).astype(np.uint8)*255; f0=cv2.cvtColor(np.clip(G,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY); soft=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),R.get("feather",.9)); lum=G[ring>0].mean(); worst=1; M=np.eye(2,3,dtype=np.float32); order=list(range(r,len(A)))+list(range(r-1,7,-1))
        for f in order:
            if f==r-1: M=np.eye(2,3,dtype=np.float32)
            B=A[f][y0:y1,x0:x1]; g=cv2.cvtColor(B,cv2.COLOR_RGB2GRAY)
            try: cc,M=cv2.findTransformECC(f0,g,M.copy(),cv2.MOTION_AFFINE if R.get("affine") else cv2.MOTION_EUCLIDEAN,(3,60,1e-5),ring,5); worst=min(worst,cc)
            except cv2.error: worst=-1
            T=lambda X: cv2.warpAffine(X,M,(m.shape[1],m.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            k=T(soft)[...,None]; gain=B[ring>0].mean()/lum; A[f][y0:y1,x0:x1]=(B*(1-k)+T(P)*gain*k).clip(0,255).round().astype(np.uint8)
        O.append((round(float(worst),3),[round(float(v),1) for v in M[:,2]]))
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","medium","-crf","10","-pix_fmt","yuv420p",W+f"out/{J['take']}_fix.mp4"],stdin=subprocess.PIPE); p.communicate(A.tobytes()); print(n,len(A),"frames, tracking",O,flush=True)
