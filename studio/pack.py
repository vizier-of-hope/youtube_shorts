"""Turn chosen pictures into the files the film uses (assets/photo).
  python studio/pack.py person WHO DETAIL.png        after acting.py: cast/WHO/*.webp and its cast.json entry
  python studio/pack.py places|scenes|props NAME FILE.png
  python studio/pack.py figure gown|olive FILE.png   full-length stand-in, cut out"""
import json, os, sys, time
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import HOME, cutout, upscale
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "photo", ""); S = HOME + "/"; OUT = A + "cast/"
rd=lambda p: cv2.imread(p)[:,:,::-1].copy(); wr=lambda p,a: cv2.imwrite(p,a[:,:,::-1])
def st(x,a,b): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def geo(w):
    cx,cy,r=np.load(S+f"work/{w}/crop.npy"); n=int(round(2*r)); return int(round(cx-r)),int(round(cy-r)),n
def up(a,n):
    """LivePortrait's 512 px square to n px: half learned upscale, half plain, so skin keeps some tooth"""
    s=upscale(a,2.); b=cv2.resize(a,(n,n),interpolation=cv2.INTER_CUBIC).astype(np.float32); return np.clip(.55*cv2.resize(s,(n,n),interpolation=cv2.INTER_AREA if n<1024 else cv2.INTER_CUBIC).astype(np.float32)+.45*b,0,255)
def window(n,e=.10): x=np.minimum(np.arange(n),np.arange(n)[::-1])/n; x=st(x,.02,e); return np.outer(x,x).astype(np.float32)
def cutsq(I,x,y,n):
    H,W=I.shape[:2]; M=np.float32([[1,0,-x],[0,1,-y]]); return cv2.warpAffine(I,M,(n,n),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
def paste(I,p,m,x,y):
    H,W=I.shape[:2]; n=p.shape[0]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+n),min(H,y+n); a=m[y0-y:y1-y,x0-x:x1-x,None]; I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-a)+p[y0-y:y1-y,x0-x:x1-x]*a
def moved(a,b,n,lo=5,hi=16,grow=13,soft=9):
    d=cv2.GaussianBlur(np.abs(a.astype(np.float32)-b.astype(np.float32)).max(2),(0,0),2.2); m=st(d,lo,hi).astype(np.float32); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(grow,grow))); return cv2.resize(cv2.GaussianBlur(m,(0,0),soft),(n,n),interpolation=cv2.INTER_LINEAR)
def tooth(I):
    """fine skin texture only: high-pass brightness, muted wherever there is a real edge (lashes, lips, hair)"""
    L=cv2.cvtColor(I.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2LAB)[...,0].astype(np.float32); d=L-cv2.GaussianBlur(L,(0,0),2.6); e=np.sqrt(cv2.GaussianBlur(d*d,(0,0),7)); return (np.clip(d,-12,12)*(1-st(e,4.5,9)))[...,None]
REACH=dict(xiaoma=7)          # headphones stick out further than hair
KEEP=dict(xuman=[(532,552,12.5),(262,552,10.5),(533,497,532,540,6),(257,505,262,543,7)])          # earrings hanging clear of the head: circles and lines on the original photo
def exprs(w): return sorted({f[:-9] for f in os.listdir(S+f"work/{w}") if f.endswith("_base.png")})
def person(w, photo):
    D=S+f"work/{w}/"
    hi=rd(photo).astype(np.float32); x,y,n=geo(w); ref=rd(D+"ref.png"); R=up(ref,n)
    for e in exprs(w):
        if os.path.exists(D+e+"_comp.png") and os.path.getmtime(D+e+"_comp.png")>os.path.getmtime(D+e+"_base.png"): continue
        a=rd(D+e+"_base.png"); J=hi.copy(); m=moved(a,ref,n)*window(n); U=up(a,n); lo=lambda z: cv2.GaussianBlur(z,(0,0),n/40); sq=cutsq(hi,x,y,n); U=U+(lo(sq)-lo(R))+.85*tooth(sq); paste(J,np.clip(U,0,255),m,x,y); J=J.clip(0,255).astype(np.uint8); wr(D+e+"_comp.png",J)
    x,y,n=geo(w); mk=np.load(D+"marks.npy"); hi=rd(photo); al,back=cutout(hi,REACH.get(w,14)); km=np.zeros(al.shape,np.uint8)
    for t in KEEP.get(w,[]): (cv2.circle(km,(int(t[0]*1.5),int(t[1]*1.5)),int(t[2]*1.5),255,-1,cv2.LINE_AA) if len(t)==3 else cv2.line(km,(int(t[0]*1.5),int(t[1]*1.5)),(int(t[2]*1.5),int(t[3]*1.5)),255,int(t[4]*1.5),cv2.LINE_AA))
    al=np.maximum(al,cv2.GaussianBlur(km,(0,0),1.1).astype(np.float32)/255); H,W=hi.shape[:2]; os.makedirs(OUT+w,exist_ok=True); fh=float(np.linalg.norm(mk[10]-mk[152])); fc=(mk[10]+mk[152])/2; al4=(al*255).astype(np.uint8)
    E=dict(size=[W,H],fh=round(fh,1),face=[round(float(v),1) for v in fc],expr=[],patch={},under=[[round(float(v),1) for v in mk[i]] for i in (145,374)])
    def decon(rgb): a=np.clip(al,.04,1)[...,None]; f=rgb.astype(np.float32)/255; return (np.clip(np.where(al[...,None]<.995,(f-back*(1-a))/a,f),0,1)*255).astype(np.uint8)       # take the grey backdrop out of the hair edges
    def webp(p,rgb,a,qv): cv2.imwrite(p,np.dstack([rgb[:,:,::-1],a]),[cv2.IMWRITE_WEBP_QUALITY,qv])
    win=window(n,.12)
    t0=time.time()
    for e in exprs(w):
        J=rd(D+e+"_comp.png"); webp(OUT+f"{w}/{e}.webp",decon(J),al4,88); E["expr"].append(e); E["patch"][e]={}
        a0=rd(D+e+"_base.png"); U0=up(a0,n); sq=cutsq(J,x,y,n).astype(np.float32); lo=lambda z: cv2.GaussianBlur(z,(0,0),n/28); fix=lo(sq)-lo(U0)+.85*tooth(cutsq(hi,x,y,n)); eyeb,nose=(mk[[33,133,263,362],1].mean()-y)/n,(mk[2,1]-y)/n; Y=(np.arange(n)/n)[:,None]
        for k in ("m1","m2","m3","m4","b1","b2"):
            if not os.path.exists(D+f"{e}_{k}.png"): continue
            a1=rd(D+f"{e}_{k}.png"); m=moved(a1,a0,n,4,13,15,6)*win; m=m*(st(Y,nose-.05,nose+.03) if k[0]=="m" else 1-st(Y,nose-.10,nose-.03))
            ys,xs=np.where(m>.02)
            if not len(ys): continue
            f=n/512; j=lambda v,o: int(np.clip(v/f+o,0,512))//8*8; u0,u1,v0,v1=j(xs.min(),-10),min(512,j(xs.max(),18)),j(ys.min(),-10),min(512,j(ys.max(),18)); V=np.zeros((n,n,3),np.float32); px=lambda q: int(round(q*f)); T=a1[v0:v1,u0:u1]; tw,th=px(u1)-px(u0),px(v1)-px(v0)          # upscale only the part that moved
            V[px(v0):px(v1),px(u0):px(u1)]=.55*cv2.resize(upscale(T,2.),(tw,th),interpolation=cv2.INTER_AREA).astype(np.float32)+.45*cv2.resize(T,(tw,th),interpolation=cv2.INTER_CUBIC); V=np.clip(V+fix,0,255)
            X0,Y0,X1,Y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1; gx0,gy0=x+X0,y+Y0; aa=cutsq((al*255).astype(np.uint8),x,y,n)[Y0:Y1,X0:X1]/255.; webp(OUT+f"{w}/{e}_{k}.webp",V[Y0:Y1,X0:X1].astype(np.uint8),(m[Y0:Y1,X0:X1]*aa*255).astype(np.uint8),86); E["patch"][e][k]=[int(gx0),int(gy0),int(X1-X0),int(Y1-Y0)]
    jp=OUT+"cast.json"; A=json.load(open(jp)) if os.path.exists(jp) else {}; A[w]={**{k:v for k,v in A.get(w,{}).items() if k in("lens",)},**E}; json.dump(A,open(jp,"w"),ensure_ascii=False,indent=0)
    print(w,round(time.time()-t0),"s",E["size"],"face",E["face"],E["fh"],E["expr"],flush=True)
def plate(kind, name, f):
    I=rd(f); h,w=I.shape[:2]; o=A+f"{kind}/{name}.jpg"; os.makedirs(os.path.dirname(o),exist_ok=True)
    k=max(1080/w,1920/h); u=upscale(I,2.); W,H=round(w*k),round(h*k); J=(.6*cv2.resize(u,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)+.4*cv2.resize(I,(W,H),interpolation=cv2.INTER_CUBIC)).clip(0,255); x=(W-1080)//2; y=(H-1920)//2
    cv2.imwrite(o,J[y:y+1920,x:x+1080,::-1].astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
TRIM = dict(gown=(1236, [(215, 170), (222, 255), (185, 300), (190, 340), (215, 358), (236, 356), (230, 505), (455, 492), (408, 352), (440, 300), (470, 270), (470, 190), (600, 234), (668, 0), (100, 0), (130, 60), (170, 120)], (200, 1180, .3143)))          # below this line keep only the hem and foot: outline, then its offset and scale
def trimmed(name, a):
    if name not in TRIM: return a
    y, P, (ox, oy, k) = TRIM[name]; m = np.zeros(a.shape, np.uint8); cv2.fillPoly(m, [np.array([(ox + u * k, oy + v * k) for u, v in P]).round().astype(np.int32)], 255, cv2.LINE_AA); a = a.copy(); a[y:] = np.minimum(1, a[y:] + .9 * (m[y:] > 200)) * (cv2.GaussianBlur(m, (0, 0), .8)[y:] / 255.); return a
def figure(name, f):
    I=rd(f); a,back=cutout(I); a=trimmed(name,a); ys,xs=np.where(a>.5); al=np.clip(a,.04,1)[...,None]; F=I.astype(np.float32)/255; F=np.where(a[...,None]<.995,(F-back*(1-al))/al,F).clip(0,1); y0,y1,x0,x1=ys.min(),ys.max()+1,max(0,xs.min()-6),xs.max()+7
    os.makedirs(A+"figures",exist_ok=True); cv2.imwrite(A+f"figures/{name}.webp",np.dstack([F[y0:y1,x0:x1,::-1]*255,a[y0:y1,x0:x1]*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
if __name__ == "__main__":
    kind, name, f = sys.argv[1:4]
    if kind == "person": person(name, f)
    elif kind == "figure": figure(name, f)
    else: plate(kind, name, f)
