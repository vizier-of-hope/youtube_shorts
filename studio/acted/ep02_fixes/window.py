"""window.py : a warm light flashes through the window behind Jiang Yu in the last shot of episode 2; it goes cool and dark"""
import sys; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; import numpy as np,cv2,subprocess; W="/home/user/youtube_shorts/build/work/wan/"
A=rd(W+"out/n2_yu_end_13.mp4").copy()
def zone(P): m=np.zeros(A.shape[1:3],np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],255); return cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255
a=zone([[96,110],[240,100],[265,300],[255,440],[262,600],[205,640],[185,722],[96,722]]); b=zone([[96,560],[308,560],[302,612],[272,650],[245,690],[222,742],[96,742]])
for f in range(len(A)):
    c=A[f].astype(np.float32); d=c[...,0]-c[...,2]; w=np.maximum(np.clip((d-4)/22,0,1)*a,np.clip((d-20)/14,0,1)*b); w=cv2.GaussianBlur(cv2.dilate(w,np.ones((5,5))),(0,0),1.5)[...,None]*np.maximum(a,b)[...,None]; L=c.mean(-1,keepdims=True); v=np.concatenate([L*.36,L*.40,L*.50],-1); A[f]=(c*(1-w)+v*w).clip(0,255).round().astype(np.uint8)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","704x1280","-r","24","-i","-","-c:v","libx264","-preset","medium","-crf","10","-pix_fmt","yuv420p",W+"out/n2_yu_end_13_fix.mp4"],stdin=subprocess.PIPE); p.communicate(A.tobytes())
