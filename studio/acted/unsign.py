"""unsign.py : paint out garbled lettering in the start pictures. Each box is filled smoothly from its own edges, with matching fine grain.
boxes are in 420x735 contact-sheet units: x0,y0,x1,y1 (or a list of corner points for slanted ones)"""
import sys,json,numpy as np; from PIL import Image,ImageDraw,ImageFilter
S="/home/user/youtube_shorts/build/work/wan/"; rng=np.random.default_rng(1)
J=dict(pound=[(212,72,326,110),(398,72,417,106)],pound2=[[(100,24),(196,20),(240,84),(226,104),(200,104),(122,62)]],doze=[(252,73,286,114),(234,192,274,248),[(292,2),(332,0),(326,28),(290,26)]],touch=[[(58,22),(192,52),(190,96),(152,99),(58,60)]],phone=[[(0,36),(60,64),(77,82),(77,128),(56,116),(0,84)],(6,148,52,200)])
SRC,OUT=S+'start2_before/{}.png',S+'start2/{}.png'
if len(sys.argv)>1: SRC,OUT=sys.argv[1],sys.argv[2]; J={'x':[b if isinstance(b[0],list) else tuple(b) for b in json.loads(sys.argv[3])]}      # IN OUT '[[x0,y0,x1,y1],..]' in 420-wide units
for n,B in J.items():
    I=Image.open(SRC.format(n)).convert("RGB"); k=I.width/420; A=np.asarray(I).astype(np.float32); m=Image.new("L",I.size,0); d=ImageDraw.Draw(m)
    for b in B:
        if isinstance(b,tuple): d.rectangle([v*k for v in b],fill=255)
        else: d.polygon([(x*k,y*k) for x,y in b],fill=255)
    M=np.asarray(m)>127; ys,xs=np.where(M); y0,y1,x0,x1=max(ys.min()-3,0),ys.max()+4,max(xs.min()-3,0),xs.max()+4; P=A[y0:y1,x0:x1].copy(); Q=M[y0:y1,x0:x1]
    # smooth fill: solved coarse to fine so it settles quickly
    from math import ceil
    def solve(P,Q,lv):
        if lv and min(P.shape[:2])>16:
            h,w=P.shape[:2]; H,W=h//2*2,w//2*2; w8=(~Q[:H,:W]).astype(np.float32).reshape(H//2,2,W//2,2); s=w8.sum((1,3)); c=(P[:H,:W].reshape(H//2,2,W//2,2,3)*w8[...,None]).sum((1,3))/np.maximum(s,1)[...,None]; c=solve(c,s==0,lv-1); up=np.asarray([np.asarray(Image.fromarray(c[...,i]).resize((w,h),Image.BILINEAR)) for i in range(3)]).transpose(1,2,0); P=np.where(Q[...,None],up,P)
        else: P=np.where(Q[...,None],P[~Q].mean(0) if (~Q).any() else 0,P)
        for _ in range(120 if lv<6 and min(P.shape[:2])>16 or min(P.shape[:2])>40 else 1500): p=np.pad(P,((1,1),(1,1),(0,0)),"edge"); P=np.where(Q[...,None],(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4,P)
        return P
    F=solve(P,Q,6); g=rng.normal(0,1.6,F.shape[:2])[...,None]; F=np.where(Q[...,None],F+g,F); O=A.copy(); O[y0:y1,x0:x1]=F; a=np.asarray(m.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)[...,None]/255; O=np.where(M[...,None],O,A)
    Image.fromarray(O.clip(0,255).astype("uint8")).save(OUT.format(n))
if len(sys.argv)>1: sys.exit()
S2=Image.new("RGB",(5*500,875))
for i,n in enumerate(J): S2.paste(Image.open(S+f"start2/{n}.png").convert("RGB").resize((500,875),Image.LANCZOS),(i*500,0))
S2.save(S+"x2.jpg",quality=90)
