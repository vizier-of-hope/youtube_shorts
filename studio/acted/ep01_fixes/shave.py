"""shave.py [check] : the moustache that the model gives the clean-shaven taxi driver, replaced by skin grown from under the nose and from the cheek. Outline by hand at four frames, carried along by the nose."""
import numpy as np,subprocess,sys; from PIL import Image,ImageDraw,ImageFilter
W="/home/user/youtube_shorts/build/work/wan/"; A=np.load(W+"window.npy"); N,h,w,_=A.shape; G=A.astype(np.float32).mean(-1)
K={7:[(425,523),(440,521),(452,522),(463,532),(472,543),(477,554),(471,555),(456,551),(441,547),(430,545),(422,543)],
   20:[(429,526),(441,523),(456,522),(467,534),(474,545),(479,557),(472,555),(457,551),(444,546),(433,544),(426,541)],
   34:[(428,526),(441,519),(457,515),(469,526),(478,541),(484,558),(477,558),(464,546),(451,542),(437,537),(425,537)],
   48:[(419,523),(432,516),(449,509),(464,521),(474,537),(484,562),(475,562),(464,547),(449,540),(432,532),(417,531)]}
B=(408,470,462,520); T=None; pos={}; 
def track(f0,rng):      # nose, frame to frame
    x,y={7:(0,0)}[f0]; pos[f0]=(x,y); prev=f0
    for f in rng:
        best=(-9,0,0); t=G[prev][B[1]+y:B[3]+y,B[0]+x:B[2]+x]; t=t-t.mean()
        for dy in range(-6,7):
            for dx in range(-6,7):
                q=G[f][B[1]+y+dy:B[3]+y+dy,B[0]+x+dx:B[2]+x+dx]; q=q-q.mean(); best=max(best,(float((q*t).sum()/np.sqrt((q*q).sum()*(t*t).sum()+1)),dx,dy))
        x+=best[1]; y+=best[2]; pos[f]=(x,y); prev=f
track(7,range(8,N)); ks=sorted(K); R={k:np.array(K[k],np.float32)-np.array(pos[k],np.float32) for k in ks}
def poly(f):
    f=max(f,7); a=max(k for k in ks if k<=f); b=min([k for k in ks if k>=f] or [48]); t=0 if a==b else (f-a)/(b-a); return R[a]*(1-t)+R[b]*t+np.array(pos[f],np.float32)
def paint(f):
    P=poly(f); x0,y0,x1,y1=395,490,505,585; s=4; m=Image.new("L",((x1-x0)*s,(y1-y0)*s),0); ImageDraw.Draw(m).polygon([((x-x0)*s,(y-y0)*s) for x,y in P],fill=255); m=np.asarray(m.resize((x1-x0,y1-y0),Image.LANCZOS)).astype(np.float32)/255; inside=m>.35
    c=A[f][y0:y1,x0:x1].astype(np.float32); r,g,b=c[...,0],c[...,1],c[...,2]
    # skin that may lend its colour: outside the outline, on the nose side or the cheek side
    ring=np.asarray(Image.fromarray((inside*255).astype("uint8")).filter(ImageFilter.MaxFilter(7)))>0; ring&=~inside; yy,xx=np.mgrid[y0:y1,x0:x1]; C=P[2]; top=(yy<np.interp(xx,P[:3,0],P[:3,1])+2)&(xx>P[0,0]+2)&(xx<P[2,0]+3); side=xx>np.interp(yy,P[2:6,1],P[2:6,0])-1; lend=ring&(top|(side&(yy<P[5,1])))&(r-b>28)&(r>85)
    v=c.copy(); base=c[lend].mean(0) if lend.any() else np.array([170,120,95.]); v[inside]=base; I=np.argwhere(inside); L=lend|inside; WT=L.astype(np.float32)
    for _ in range(500):
        n=np.zeros_like(v); d=np.zeros(WT.shape,np.float32)
        for ax,sh in ((0,1),(0,-1),(1,1),(1,-1)): wn=np.roll(WT,sh,ax); n+=np.roll(v,sh,ax)*wn[...,None]; d+=wn
        v[inside]=(n/np.maximum(d,1)[...,None])[inside]
    gr=np.random.default_rng(f).normal(0,2.2,c.shape[:2]).astype(np.float32); gr=np.asarray(Image.fromarray(gr).filter(ImageFilter.GaussianBlur(.7)) if False else gr); lum=c.mean(-1); lo=np.asarray(Image.fromarray(lum.astype("uint8")).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
    v=v*(.93+.07*np.clip(lo/ max(1,lo[inside].mean()),.6,1.3))[...,None]+gr[...,None]; soft=np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32)/255
    o=A[f].copy(); o[y0:y1,x0:x1]=(c*(1-soft[...,None])+v*soft[...,None]).clip(0,255).astype("uint8"); return o,P
fr=[10,16,24,29,40,48]; S=Image.new("RGB",(6*400,1040))
for i,f in enumerate(fr):
    o,P=paint(f)
    for j,X in enumerate((A[f],o)):
        C=Image.fromarray(X).crop((390,400,590,660)).resize((400,520),Image.LANCZOS); d=ImageDraw.Draw(C)
        if j==0: d.line([((x-390)*2,(y-400)*2) for x,y in list(P)+[P[0]]],fill=(0,255,0)); d.text((4,4),str(f),fill="yellow")
        S.paste(C,(i*400,j*520))
S.save(W+"x2.jpg",quality=93)
if len(sys.argv)<2:
    O=np.stack([paint(f)[0] for f in range(N)]); p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","slow","-crf","12","-pix_fmt","yuv420p",W+"out/n_window_13_fix.mp4"],stdin=subprocess.PIPE); p.communicate(O.tobytes()); print("written")
