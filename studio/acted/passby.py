"""passby.py : the station rushing past the window. The carriage is a real staged picture; what is outside is a long platform strip moved sideways with true motion blur, near pillars faster than the far wall"""
import numpy as np,subprocess,sys; from PIL import Image,ImageDraw,ImageFilter
W="/home/user/youtube_shorts/build/work/wan/"; w,h=1080,1920; rng=np.random.default_rng(5)
def blurx(a,n):
    """box blur along x, wrapping round"""
    n=int(n); c=np.cumsum(np.concatenate([a[:,-n:],a],1),1); return (c[:,n:]-c[:,:-n])/n
def strips(H,L):
    """the far side: pieces of a photographic platform picture, mirrored and faded into each other; the near side: soft shaded pillars"""
    T=Image.open(W+"ff2/F_pass_1.png").convert("RGB").crop((162,345,598,722)); far=np.zeros((H,L+1200,3),np.float32); wt=np.zeros((1,L+1200,1),np.float32); x=0
    while x<L+100:
        z=rng.uniform(1.0,1.35); hh=int(H*z); t=T.resize((round(T.width*hh/T.height),hh),Image.LANCZOS); y=int(rng.uniform(.25,.75)*(hh-H)); t=np.asarray(t.crop((0,y,t.width,y+H))).astype(np.float32)/255; n=t.shape[1]; e=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/90.,0,1)[None,:,None]+1e-4; q=min(n,L+1200-x); g=rng.uniform(.8,1.15); far[:,x:x+q]+=(t*g*e)[:,:q]; wt[:,x:x+q]+=e[:,:q]; x+=n-90
    far=(far/np.maximum(wt,1e-4))[:,:L]; near=np.zeros((H,L,4),np.float32); yy=np.linspace(1.05,.72,H)[:,None,None]
    for x in range(200,L-300,1180): c=np.arange(130)/129.; sh=(.30+.62*np.exp(-((c-.36)/.30)**2)); near[:,x:x+130,:3]=np.array([.78,.79,.76])*sh[None,:,None]*yy; near[:,x:x+130,3]=1
    return np.clip(far*1.12,0,1),near
def make(src,out,frames,box,seed,vf,vn,zoom,dark):
    """box: window glass (x0,y0,x1,y1) in the 1080x1920 picture; vf,vn: speed of wall and pillars, pixels a frame"""
    global rng; rng=np.random.default_rng(seed); P=Image.open(src).convert("RGB"); k=max(w/P.width,h/P.height); P=P.resize((round(P.width*k),round(P.height*k)),Image.LANCZOS); a,b=(P.width-w)//2,(P.height-h)//2; P=np.asarray(P.crop((a,b,a+w,b+h))).astype(np.float32)/255
    C,r=box; x0=min(p[0] for p in C); x1=max(p[0] for p in C); y0=min(p[1] for p in C); y1=max(p[1] for p in C); cx0,cy0=(x0+x1)/2,(y0+y1)/2; I0=[((x+(r if x<cx0 else -r))*2,(y+(r if y<cy0 else -r))*2) for x,y in C]; m=Image.new("L",(w*2,h*2),0); d0=ImageDraw.Draw(m); d0.polygon(I0,fill=255); d0.line(I0+[I0[0]],fill=255,width=4*r); [d0.ellipse((x-2*r,y-2*r,x+2*r,y+2*r),fill=255) for x,y in I0]; M=np.asarray(m.resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)))[...,None]/255.
    H,Q=y1-y0,x1-x0; L=9400; far,near=strips(H,L); far=blurx(far,vf*.55); nb=blurx(near*np.concatenate([near[...,3:]]*3+[np.ones_like(near[...,3:])],-1),vn*.55); lit=blurx((far.mean((0,2),keepdims=True)),500)[0,:,0]
    yy=np.arange(h)[:,None]; xx=np.arange(w)[None]; seat=np.clip((yy-y1)/160,0,1)*np.clip(1-(yy-y1-160)/700,0,1); q=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-preset","slow","-crf","14","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    sx=sy=0.; keep=None
    for f in range(frames):
        o=int(f*vf+700); n=int(f*vn+300); jy=2.2*np.sin(f*1.9)+1.4*np.sin(f*3.1+1); ix=(np.arange(Q)+o)%L; jx=(np.arange(Q)+n)%L; view=far[:,ix]; nn=nb[:,jx]; view=view*(1-nn[...,3:])+nn[...,:3]; view=view[np.clip(np.arange(H)-int(round(jy*1.5)),0,H-1)]
        refl=(np.exp(-((np.arange(H)-H*.085)/7.)**2)[:,None,None]*np.clip(1-abs(np.arange(Q)-Q*.12)/(Q*.12),0,1)[None,:,None]*.22); g=1-nn[...,3:].mean()*.35; pulse=float(lit[(o+Q//2)%L]); view=view*(.86 if not dark else .55)+refl
        F=P.copy(); full=np.zeros_like(P); full[y0:y1,x0:x1]=view; add=(pulse-.45)*g; F=F*(.62+.30*g)+(seat[...,None]*add*.45)*np.array([.75,.88,1.0])*(.35+P); F=F*(1-M)+full*M
        v=1-.30*(((xx-w/2)/w)**2+((yy-h*.42)/h)**2)[...,None]*1.6; F=F*v; I=Image.fromarray((F.clip(0,1)*255).round().astype("uint8")); z=zoom+.02*f/frames; s=(w/z,h/z); cx=w/2+1.6*np.sin(f*.9); cy=h*.44+jy; I=I.transform((w,h),Image.EXTENT,(cx-s[0]/2,max(0,min(h-s[1],cy-s[1]*.44)),cx+s[0]/2,max(0,min(h-s[1],cy-s[1]*.44))+s[1]),Image.BICUBIC)
        q.stdin.write(np.asarray(I).tobytes())
        if f==frames//2: I.save(out[:-4]+".png")
    q.stdin.close(); q.wait()
if __name__=="__main__":
    B=([(196,403),(949,403),(928,1065),(214,1065)],46)
    if sys.argv[1]=="1": make(W+"ff2/F_pass2_12.png",W+"out/pass.mp4",68,B,5,118,205,1.02,False)
    else: make(W+"ff2/F_pass2_12.png",W+"out/pass2.mp4",46,B,9,150,260,1.30,False)
