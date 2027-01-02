"""gelhair.py : Gu Yan's black hair turns silver under the lamp while he looks at the handle; its highlights come back down"""
import sys; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; import numpy as np,cv2,subprocess; W="/home/user/youtube_shorts/build/work/wan/"
A=rd(W+"out/n2_gu_stuck_12_fix_ff.mp4").copy(); x0,y0,x1,y1=300,70,640,260; n,h,w=A.shape[:3]
for f in range(n):
    c=A[f][y0:y1,x0:x1].astype(np.float32); s=cv2.GaussianBlur(c,(0,0),1.5); r,g,b=s[...,0],s[...,1],s[...,2]; L=c.mean(-1)
    k=np.clip((34-(r-b))/14,0,1)*np.clip((30-(b-r))/12,0,1)*np.clip((s.mean(-1)-34)/16,0,1)      # grey, neither skin nor the blue window
    yy,xx=np.mgrid[y0:y1,x0:x1]; k=k*(1-((f<24)&(yy>193)&(xx>340)&(xx<505))); k*=np.clip((250-yy)/14,0,1)*np.clip((xx-322)/8,0,1); k=cv2.morphologyEx(k.astype(np.float32),cv2.MORPH_CLOSE,np.ones((7,7))); N,Q,S,_=cv2.connectedComponentsWithStats((k>.25).astype(np.uint8)); B=Q[120-y0:178-y0,365-x0:530-x0]; keep=max(range(1,N),key=lambda i:(B==i).sum()); k*=cv2.dilate((Q==keep).astype(np.uint8),np.ones((3,3))); k=cv2.GaussianBlur(k,(0,0),1.6)[...,None]
    t=np.where(L>34,34+(L-34)*.26,L)[...,None]; v=t*np.array([1.02,.99,.99],np.float32); A[f][y0:y1,x0:x1]=(c*(1-k)+v*k).clip(0,255).round().astype(np.uint8)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","medium","-crf","10","-pix_fmt","yuv420p",W+"out/n2_gu_stuck_12_hair.mp4"],stdin=subprocess.PIPE); p.communicate(A.tobytes())
