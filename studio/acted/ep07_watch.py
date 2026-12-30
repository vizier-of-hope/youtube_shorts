"""e7_watch.py : the watch of acted episode 7, animated from its retouched picture: the second hand ticks, the arm breathes, slow push in -> assets/acted/ep07/watch7.mp4"""
import cv2,numpy as np,subprocess,os,sys
W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; import e7_retouch as r
N=int(sys.argv[1]) if len(sys.argv)>1 else 41; O="/home/user/youtube_shorts/lasttrain/assets/acted/ep07/"; os.makedirs(O,exist_ok=True)
base=r.rd("watch7"); P=[]
for s in (33,34,35,36): P.append(r.watch(base,s*6).clip(0,255))
G=np.random.default_rng(1); p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","704x1280","-r","24","-i","-","-an","-c:v","libx264","-preset","slow","-crf","14","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",O+"watch7.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    t=i/24; k=min(3,int(t+.45)); f=(t+.45)-int(t+.45); a=P[k]
    z=1.05+.05*t/1.7; dx=2.2*np.sin(t*2.1)+.8*np.sin(t*5.3+1); dy=2.8*np.sin(t*1.7+.6)+.7*np.sin(t*6.1); M=np.array([[z,0,378-378*z+dx-26*(z-1)],[0,z,579-579*z+dy+60*(z-1)]],np.float32)
    f=cv2.warpAffine(a.astype(np.float32),M,(704,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*(1+.018*np.sin(t*3.0)); n=cv2.GaussianBlur(G.normal(0,3.2,(1280,704)).astype(np.float32),(0,0),.8)[...,None]; p.stdin.write((f+n).clip(0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(N,"frames")
