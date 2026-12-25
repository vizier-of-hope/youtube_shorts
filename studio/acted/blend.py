"""blend.py SHOT.. : the faces developed by the full decoder (wan/ff) blended into the take, soft over 28 px at the window's edges -> out/FILE_ff.mp4. Retouched spots of a _fix take are kept."""
import sys,json,os,glob,subprocess; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; import numpy as np; from PIL import Image,ImageDraw
W="/home/user/youtube_shorts/build/work/wan/"; T=json.load(open(W+"takes.json"))
def go(n):
    f=T[n].split(":")[0]; f=f[:-3] if f.endswith("_ff") else f; A=rd(W+f"out/{f}.mp4").copy(); raw=rd(W+f"out/{f[:-4]}.mp4") if f.endswith("_fix") else None; h,w=A.shape[1:3]; rep=[]
    for j in sorted(glob.glob(W+f"ff/{n}.json")+glob.glob(W+f"ff/{n}_[0-9].json")):
        J=json.load(open(j)); Y=np.load(j[:-5]+".npy"); f0=J["first"]; x0,y0,x1,y1=[v*16 for v in J["box"]]; R=lambda n_,lo,hi: np.minimum(np.clip((np.arange(n_)-6)/28,0,1) if lo>0 else np.ones(n_),np.clip((n_-1-np.arange(n_)-6)/28,0,1) if hi else np.ones(n_))
        m=(R(y1-y0,y0,y1<h)[:,None]*R(x1-x0,x0,x1<w)[None]).astype(np.float32); m=m*m*(3-2*m); N=min(len(Y),len(A)-f0)
        for i in range(N):
            c=A[f0+i][y0:y1,x0:x1].astype(np.float32); y=Y[i].astype(np.float32); k=m
            if raw is not None: d=np.abs(c-raw[f0+i][y0:y1,x0:x1]).max(-1); d=np.asarray(Image.fromarray((np.clip((d-14)/10,0,1)*255).astype("uint8")).resize(((x1-x0)//4,(y1-y0)//4),Image.BOX).resize((x1-x0,y1-y0),Image.BILINEAR)).astype(np.float32)/255; k=m*(1-np.clip(d*2.5,0,1))
            A[f0+i][y0:y1,x0:x1]=(c*(1-k[...,None])+y*k[...,None]).round().clip(0,255).astype("uint8")
        rep.append((J["box"],f0,N))
    q=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","medium","-crf","11","-pix_fmt","yuv420p",W+f"out/{f}_ff.mp4"],stdin=subprocess.PIPE); q.communicate(A.tobytes()); T[n]=f+"_ff"+(":"+T[n].split(":")[1] if ":" in T[n] else ""); print(n,rep,"->",T[n],flush=True)
if __name__=="__main__":
    for n in sys.argv[1:]: go(n)
    json.dump(T,open(W+"takes.json","w"))
