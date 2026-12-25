"""shave2.py : the grey shadow on the taxi driver's upper lip in the group shot, tinted back to skin. The outline follows the mouth."""
import numpy as np,subprocess; from PIL import Image,ImageDraw,ImageFilter
W="/home/user/youtube_shorts/build/work/wan/"; A=np.load(W+"group.npy"); N,h,w,_=A.shape; G=A.astype(np.float32).mean(-1); B=(542,368,612,428); pos=[(0,0)]*N; T=G[8][B[1]:B[3],B[0]:B[2]]; T=T-T.mean()
def find(f,near):
    b=(-9,0,0)
    for dy in range(near[1]-5,near[1]+6):
        for dx in range(near[0]-5,near[0]+6):
            q=G[f][B[1]+dy:B[3]+dy,B[0]+dx:B[2]+dx]
            if q.shape!=T.shape: continue
            q=q-q.mean(); b=max(b,(float((q*T).sum()/np.sqrt((q*q).sum()*(T*T).sum()+1)),dx,dy))
    return b
p=(0,0); sc=[]
for f in range(8,N): s,x,y=find(f,p); p=(x,y); pos[f]=p; sc.append(s)
p=(0,0)
for f in range(7,-1,-1): s,x,y=find(f,p); p=(x,y); pos[f]=p
print("match",round(min(sc),2),"end",pos[-1])
P=[(536,428),(547,430),(552,418),(556,410),(562,406),(570,405),(576,401),(584,402),(594,405),(604,409),(612,413),(620,408),(618,399),(608,394),(598,388),(592,385),(578,385),(566,389),(556,396),(550,401),(545,410),(538,420)]
O=A.copy(); x0,y0,x1,y1=500,300,704,480
for f in range(N):
    dx,dy=pos[f]; s=3; m=Image.new("L",((x1-x0)*s,(y1-y0)*s),0); ImageDraw.Draw(m).polygon([((x+dx-x0)*s,(y+dy-y0)*s) for x,y in P],fill=255); m=np.asarray(m.resize((x1-x0,y1-y0),Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
    c=A[f][y0:y1,x0:x1].astype(np.float32); r,g,b=c[...,0],c[...,1],c[...,2]; Y,X=375+dy-y0,602+dx-x0; Q=c[60+dy:155+dy,30+dx:125+dx].reshape(-1,3); q_=Q[(Q[:,0]-Q[:,1]>32)&(Q.mean(1)>105)&(Q.mean(1)<175)&(Q[:,1]-Q[:,2]>12)]; S=np.median(q_,0); Ls=S.mean(); L=c.mean(-1); t=L+.72*np.maximum(.93*Ls-L,0); v=S[None,None]*(t/Ls)[...,None]
    k=(m*np.clip((44-(r-g))/14,0,1)*np.clip((L-38)/25,0,1)); k=np.asarray(Image.fromarray((k*255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255; O[f][y0:y1,x0:x1]=(c*(1-k)+v*k).clip(0,255).astype("uint8")
q=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","slow","-crf","12","-pix_fmt","yuv420p",W+"out/n_group_11_fix.mp4"],stdin=subprocess.PIPE); q.communicate(O.tobytes())
print("skin",S.round()); S=Image.new("RGB",(4*520,1000))
for i,f in enumerate((8,22,36,52)):
    for j,Z in enumerate((A,O)): S.paste(Image.fromarray(Z[f]).crop((484,220,704,432)).resize((520,500),Image.LANCZOS),(i*520,j*500))
S.save(W+"x2.jpg",quality=93)
