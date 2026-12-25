"""grille.py : the loudspeaker shot. The staged picture's rim, ceiling and lights are kept; its uneven hole pattern is replaced by a proper perforated plate, and the camera pushes in slowly"""
import numpy as np,cv2,subprocess,json,math; from PIL import Image,ImageDraw,ImageFilter
W="/home/user/youtube_shorts/build/work/wan/"; N=json.load(open(W+"need.json"))["speaker"]; k=3.0
A=cv2.imread(W+"speaker.png"); h0,w0=A.shape[:2]; yy,xx=np.mgrid[:h0,:w0].astype(np.float32); U,V=(xx-364)/202,(yy-546)/188; an=np.degrees(np.arctan2(V,U)); R0=np.hypot(U,V)
for mid,half,turn in ((-90,6,15),(90,6,15),(45,9,20)):      # marks on the rim: covered with the metal a little further round
    k0=np.clip((half+3-np.abs(an-mid))/3,0,1)*np.clip((R0-.80)/.02,0,1)*np.clip((1.12-R0)/.03,0,1); B=[]
    for t in (turn,-turn): q=np.radians(an+t); B.append(cv2.remap(A,(364+202*R0*np.cos(q)).astype(np.float32),(546+188*R0*np.sin(q)).astype(np.float32),cv2.INTER_CUBIC).astype(np.float32))
    A=(A*(1-k0[...,None])+(B[0]+B[1])/2*k0[...,None]).clip(0,255).astype(np.uint8)
I=Image.fromarray(A[:,:,::-1].copy()); w,h=I.size; I=I.resize((int(w*k),int(h*k)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,60,0)); P=np.asarray(I).astype(np.float32)
cx,cy,rx,ry=364.5*k,555*k,167*k,155*k; H,Wd=P.shape[:2]; yy,xx=np.mgrid[:H,:Wd].astype(np.float32); u,v=(xx-cx)/rx,(yy-cy)/ry; R=np.hypot(u,v)
base=np.array([150,141,138],np.float32); sh=1.02-.24*v+.10*np.exp(-((R-.55)/.35)**2)-.05*u; plate=base*sh[...,None]; ed=np.clip((1.035-R)/.012,0,1)[...,None]; ring=np.exp(-((R-1.03)/.010)**2)[...,None]*.45     # the plate sits in a shallow groove
rng=np.random.default_rng(4); plate+=cv2.GaussianBlur(rng.normal(0,9,(H,Wd)).astype(np.float32),(0,0),1.6)[...,None]; P=P*(1-ed)+plate*ed; P*=1-ring
s=2; box=(int(cx-rx*1.05),int(cy-ry*1.05),int(cx+rx*1.05),int(cy+ry*1.05)); bw,bh=box[2]-box[0],box[3]-box[1]; hole=Image.new("L",(bw*s,bh*s),0); lip=Image.new("L",(bw*s,bh*s),0); dh,dl=ImageDraw.Draw(hole),ImageDraw.Draw(lip); rings=15
for i in range(rings+1):
    n=max(1,6*i); r=i/rings*.965
    for j in range(n):
        a=2*math.pi*j/n+(i%2)*math.pi/n; X=(cx-box[0]+rx*r*math.cos(a))*s; Y=(cy-box[1]+ry*r*math.sin(a))*s; q=.0205*rx*s; e=.0205*ry*s; dl.ellipse((X-q*1.02,Y-e*.75,X+q*1.02,Y+e*1.28),fill=255); dh.ellipse((X-q,Y-e,X+q,Y+e),fill=255)
hm,lm=[np.asarray(z.resize((bw,bh),Image.LANCZOS)).astype(np.float32)[...,None]/255 for z in (hole,lip)]; Q=P[box[1]:box[3],box[0]:box[2]]; Q=Q*(1-lm)+np.minimum(Q*1.35+18,235)*lm; vv=v[box[1]:box[3],box[0]:box[2],None]; Q=Q*(1-hm)+np.array([19,17,18],np.float32)*(1+.5*vv)*hm; P[box[1]:box[3],box[0]:box[2]]=Q
P=Image.fromarray(P.clip(0,255).astype("uint8")).filter(ImageFilter.GaussianBlur(.6)); P.save(W+"speaker_big.png"); bw0=P.width; bh0=bw0*1920/1080
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","24","-i","-","-c:v","libx264","-preset","slow","-crf","12","-pix_fmt","yuv420p",W+"out/speaker.mp4"],stdin=subprocess.PIPE)
for f in range(N+2):
    t=f/N; z=1.02+.16*t; ww=bw0/z; hh=ww*1920/1080; X=(P.width-ww)/2+(cx-P.width/2)*.8*(1-1/z)+3.5*math.sin(f*.11); Y=(P.height-hh)*.36+3.0*math.sin(f*.083+1); X=min(max(X,0),P.width-ww); Y=min(max(Y,0),P.height-hh); F=P.resize((1080,1920),Image.LANCZOS,box=(X,Y,X+ww,Y+hh)); p.stdin.write(F.tobytes()); 
    if f in (5,N-3): F.save(W+f"sp{int(f>5)}.png")
p.stdin.close(); p.wait(); S=Image.new("RGB",(2200,1100)); [S.paste(Image.open(W+f"sp{i}.png").resize((619,1100),Image.LANCZOS),(i*630,0)) for i in (0,1)]; S.paste(Image.open(W+"sp1.png").crop((200,400,1100-20,1300)).resize((930,930)),(1265,0)); S.save(W+"x2.jpg",quality=93); print(N)
