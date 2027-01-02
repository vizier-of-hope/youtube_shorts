"""tuft.py : the dark tuft that the model grows behind the sleeping man's cap (it wants a reflection there) is replaced, frame by frame, with window seen beside it. The cap is followed by its badge."""
import numpy as np,subprocess; from PIL import Image,ImageDraw,ImageFilter
W="/home/user/youtube_shorts/build/work/wan/"; A=np.load(W+"doze.npy"); N,h,w,_=A.shape; G=A.astype(np.float32).mean(-1); f0=8; T=G[f0][448:482,152:190]; T=T-T.mean(); off=[]
for f in range(N):
    best=(-9,0,0)
    for dy in range(-12,13):
        for dx in range(-10,31):
            q=G[f][448+dy:482+dy,152+dx:190+dx]; q=q-q.mean(); s=float((q*T).sum()/np.sqrt((q*q).sum()*(T*T).sum()+1)); best=max(best,(s,dx,dy))
    off.append(best)
D=np.array([o[1:] for o in off],np.float32); k=np.array([1,2,3,2,1])/9.; D=np.stack([np.convolve(np.pad(D[:,i],2,"edge"),k,"valid") for i in (0,1)],1); print("match",min(o[0] for o in off),"path",D[::16].round(1).tolist())
CAP=[(203,464),(197,459),(190,454),(180,449.5),(168,446.5),(157,447),(145,456),(132,469),(121,485),(112.5,504),(106,521),(104,540),(105,556),(111,568),(122,574.5)]; rng=np.random.default_rng(2); O=A.copy()
for f in range(N):
    dx,dy=D[f]; P=[(x+dx,y+dy) for x,y in CAP]+[(104+dx,585+dy),(70+dx,580+dy),(44+dx,520+dy),(48+dx,440+dy),(75+dx,412+dy),(110+dx,404+dy),(170+dx,404+dy),(212+dx,414+dy),(214+dx,450+dy)]
    m=Image.new("L",(w*4,h),0); m=Image.new("L",(300*3,260*3),0); ImageDraw.Draw(m).polygon([(x*3,(y-360)*3) for x,y in P],fill=255); m=m.resize((300,260),Image.LANCZOS)
    s=np.asarray(m.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32)/255; soft=np.asarray(m.filter(ImageFilter.GaussianBlur(7))).astype(np.float32)/255
    c=A[f][360:620,:300].astype(np.float32); yy,xx=np.mgrid[360:620,:300].astype(np.float32); near=(xx>100+dx)&(yy>444+dy)     # next to the cap: crisp edge; towards the glass: soft edge
    capm=Image.new("L",(900,780),0); ImageDraw.Draw(capm).polygon([(x*3+dx*3,(y+dy-360)*3) for x,y in CAP]+[((300)*3,(575+dy-360)*3),((300)*3,(464+dy-360)*3)],fill=255); cap=np.asarray(capm.resize((300,260),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255
    M=np.clip(soft*1.6,0,1)*(1-cap)
    bl=np.asarray(Image.fromarray(c.astype("uint8")).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32); xl=int(24+dx); L=bl[:,xl:xl+16].mean(1); xr=int(216+dx); R=bl[:,xr:xr+14].mean(1); t=np.clip((xx-(40+dx))/(176),0,1); hi=np.clip((456+dy-yy)/14,0,1); t=(t*hi)[...,None]
    F=L[:,None]*(1-t)+R[:,None]*t+rng.normal(0,1.3,(260,300,1)); O[f][360:620,:300]=(c*(1-M[...,None])+F*M[...,None]).clip(0,255).astype("uint8")
q=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","slow","-crf","12","-pix_fmt","yuv420p",W+"out/n_doze_11_fix.mp4"],stdin=subprocess.PIPE); q.communicate(O.tobytes())
S=Image.new("RGB",(4*600,1090+0))
for i,f in enumerate((8,30,54,80)): S.paste(Image.fromarray(O[f]).crop((0,240,420,1000)).resize((600,1086),Image.LANCZOS),(i*600,0))
S.save(W+"x2.jpg",quality=92)
