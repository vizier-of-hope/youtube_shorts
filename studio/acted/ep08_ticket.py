"""e8_ticket.py [FRAMES] : Zhou's ticket in acted episode 8, animated from its retouched picture: the handwritten rule lies on the paper, the hand breathes, slow push in -> assets/acted/ep08/ticket8.mp4"""
import cv2,numpy as np,subprocess,sys
W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; N=int(sys.argv[1]) if len(sys.argv)>1 else 45; O="/home/user/youtube_shorts/lasttrain/assets/acted/ep08/ticket8.mp4"
a=cv2.imread(W+"still/e8_ticket8.png")[:,:,::-1].astype(np.float32); t=cv2.imread(W+"tk_zhou.png",cv2.IMREAD_UNCHANGED).astype(np.float32)
C=np.array([(219,749),(494.4,606),(633.5,767),(352.5,929)],np.float32); h,w=t.shape[:2]; K=3
M=cv2.getPerspectiveTransform(np.array([(0,0),(w,0),(w,h),(0,h)],np.float32),C*K); p=t.copy(); p[...,:3]*=p[...,3:]/255; l=cv2.warpPerspective(p,M,(704*K,1280*K),flags=cv2.INTER_AREA); l=cv2.resize(l,(704,1280),interpolation=cv2.INTER_AREA); al=l[...,3:]/255; ink=l[...,2::-1]
g=cv2.GaussianBlur(a.mean(-1),(0,0),6)[...,None]/205; a=a*(1-al*.93)+ink*g*.93
G=np.random.default_rng(2); p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","704x1280","-r","24","-i","-","-an","-c:v","libx264","-preset","slow","-crf","14","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",O],stdin=subprocess.PIPE)
for i in range(N):
    t=i/24; z=1.06+.07*t/1.9; dx=2.6*np.sin(t*2.0+.4)+.9*np.sin(t*5.1); dy=3.2*np.sin(t*1.6)+.8*np.sin(t*5.9+.5); r=np.radians(.35*np.sin(t*1.3+.2)); c,s=np.cos(r)*z,np.sin(r)*z; x0,y0=426,767; M=np.array([[c,-s,x0-c*x0+s*y0+dx-40*(z-1.06)],[s,c,y0-s*x0-c*y0+dy-300*(z-1.06)]],np.float32)
    f=cv2.warpAffine(a,M,(704,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*(1+.02*np.sin(t*2.6+.8)); n=cv2.GaussianBlur(G.normal(0,3.0,(1280,704)).astype(np.float32),(0,0),.8)[...,None]; p.stdin.write((f+n).clip(0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(N,"frames")
