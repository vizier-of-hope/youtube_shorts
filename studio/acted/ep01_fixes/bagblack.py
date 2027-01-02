"""bagblack.py : the handbag drifted to brown while filming; it is black in every other shot. Regraded inside its outline, which follows the bag's small movement."""
import numpy as np,subprocess; from PIL import Image,ImageDraw,ImageFilter
W="/home/user/youtube_shorts/build/work/wan/"; A=np.load(W+"nod.npy"); N,h,w,_=A.shape; G=A.astype(np.float32).mean(-1); T=G[8][1140:1222,488:545]; T=T-T.mean(); D=[]
for f in range(N):
    b=(-9,0,0)
    for dy in range(-8,9):
        for dx in range(-8,9):
            q=G[f][1140+dy:1222+dy,488+dx:545+dx]; q=q-q.mean(); b=max(b,(float((q*T).sum()/np.sqrt((q*q).sum()*(T*T).sum()+1)),dx,dy))
    D.append(b)
print("match",round(min(x[0] for x in D[7:]),2),"path",[x[1:] for x in D[7::12]])
BODY=[(361,1146),(390,1136),(430,1121),(484,1101),(510,1092),(560,1079),(622,1065),(704,1049),(720,1290),(399,1290),(391,1258),(381,1205),(375,1180)]
H1=[(505,1170),(498,1110),(489,1060),(486,1020),(490,985),(500,964),(515,949),(535,943),(555,941),(585,953),(606,971),(619,1000),(625,1040),(631,1080),(639,1110)]; H2=[(457,1108),(459,1050),(466,1002),(480,970),(502,948)]
O=A.copy(); Y0=900
for f in range(N):
    dx,dy=D[f][1:]; s=3; m=Image.new("L",(w*s,(h-Y0)*s),0); d=ImageDraw.Draw(m); P=lambda L:[((x+dx)*s,(y+dy-Y0)*s) for x,y in L]
    d.polygon(P(BODY),fill=255)
    for L,wd in ((H1,19),(H2,16)): d.line(P(L),fill=255,width=wd*s,joint="curve")
    m=np.asarray(m.resize((w,h-Y0),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32)/255
    c=A[f][Y0:].astype(np.float32); r,g,b=c[...,0],c[...,1],c[...,2]; keep=np.clip((b-r-4)/14,0,1)+np.clip((r-b-22)/12,0,1)*np.clip((r-105)/20,0,1)*(np.arange(Y0,h)[:,None]<1012); m=m*(1-np.clip(keep,0,1))      # window blue and fingers stay as they are
    x0,y0,x1,y1=556+dx,1138+dy-Y0,614+dx,1176+dy-Y0; q=c.copy(); z=np.asarray(Image.fromarray(c.astype("uint8")).filter(ImageFilter.MedianFilter(15)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32)   # garbled maker's name
    k=Image.new("L",(w,h-Y0),0); ImageDraw.Draw(k).rectangle((x0+4,y0+4,x1-4,y1-4),fill=255); k=np.asarray(k.filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[...,None]/255; q=q*(1-k)+z*k
    v=(q@np.array([.3,.59,.11],np.float32))/255; v=255*.92*v**1.5; o=np.stack([v*.98+3,v*.99+3,v*1.03+4],-1); O[f][Y0:]=(c*(1-m[...,None])+o*m[...,None]).clip(0,255).astype("uint8")
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","slow","-crf","12","-pix_fmt","yuv420p",W+"out/n_nod_12_fix.mp4"],stdin=subprocess.PIPE); p.communicate(O.tobytes())
S=Image.new("RGB",(3*704,900))
for i,f in enumerate((8,40,78)): S.paste(Image.fromarray(O[f]).crop((0,380,704,1280)),(i*704,0))
S.save(W+"x2.jpg",quality=92)
