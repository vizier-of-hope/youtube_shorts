"""ep08_count.py [1|8|10] : "there are seven": one face per passenger, seven frames each, the seventh is Jiang Yu -> assets/acted/ep08/count8.mp4 or ep01/count1.mp4; 10: the six who lied, twenty frames each -> ep10/count10.mp4"""
import sys,subprocess,cv2,numpy as np
A="/home/user/youtube_shorts/lasttrain/assets/acted/"; SHOTS=[("ep02/c_zhou",3,7),("ep02/qin_smile",20,7),("ep02/c_tao",3,7),("ep02/c_gu",3,7),("ep08/bei_yes",0,7),("ep08/shen_wait",0,7),("ep08/yu_fast",48,15)]; OUT="ep08/count8.mp4"
if sys.argv[1:]==["1"]: SHOTS=[("ep02/c_zhou",3,7),("ep01/tao_live",20,7),("ep02/c_gu",3,7),("ep01/bei",8,7),("ep06/shen_still",40,7),("ep01/doze",10,7),("ep01/nod",0,23)]; OUT="ep01/count1.mp4"
if sys.argv[1:]==["10"]: SHOTS=[("ep06/zhou_white",2,20),("ep02/qin_smile",20,20),("ep05/tao_shake",44,20),("ep08/bei_yes",0,20),("ep06/gu_mute",57,20),("ep06/shen_still",0,25)]; OUT="ep10/count10.mp4"
def rd(p):
    c=cv2.VideoCapture(p); L=[]
    while 1:
        ok,f=c.read()
        if not ok: return L
        L.append(f)
F=[]
for n,a,k in SHOTS:
    L=rd(A+n+".mp4")[a:a+k]; assert len(L)==k,n
    for i,f in enumerate(L): h,w=f.shape[:2]; z=1.10-.012*i if k==7 else 1.06+.004*i; F.append(cv2.warpAffine(f,np.float32([[z,0,w/2*(1-z)],[0,z,h*.3*(1-z)]]),(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE))
print(len(F),{f.shape for f in F}); h,w=F[0].shape[:2]
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","24","-i","-","-an","-c:v","libx264","-preset","slow","-crf","14","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709",A+OUT],stdin=subprocess.PIPE); p.communicate(np.stack(F).tobytes())
cv2.imwrite("/tmp/claude-0/s/943993868521/scratchpad/wan/x14.jpg",np.hstack([cv2.resize(F[k],(270,490)) for k in ((3,10,17,24,31,38,50) if len(F)<100 else (5,25,45,65,85,105,120))]))
