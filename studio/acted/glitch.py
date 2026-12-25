import subprocess,numpy as np,sys
def rd(p,w,h): return np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf",f"scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout,np.uint8).reshape(-1,h,w).astype(np.float32)
A=rd("/home/user/youtube_shorts/lasttrain/acted/ep01.mp4",270,480)[:,40:340]; blk=lambda d: np.abs(d).reshape(len(d),20,15,27,10).mean((2,4)).reshape(len(d),-1)
a=blk(A[1:-1]-A[:-2]); b=blk(A[1:-1]-A[2:]); c=blk(A[2:]-A[:-2]); s=(np.minimum(a,b)-c).max(1); T_=(np.arange(len(s))+1)/24; s[((T_>39.4)&(T_<43.4))|((T_>44.6)&(T_<46.6))]=-1; o=np.argsort(-s)[:12]; print("frames",len(A)); print("single-frame outliers:",[(int(i+1),round((i+1)/24,2),round(float(s[i]),1)) for i in o])
