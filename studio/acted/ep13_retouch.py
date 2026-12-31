"""e13_retouch.py : start pictures of acted episode 13: neutral light, black hair for Jiang Yu, no scribbled signs, a paler hand; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e13_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e13_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
box=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SIGNS=dict(pole13=[box(98,410,166,560),box(638,488,684,540)],wrist13=[box(552,110,632,202),box(180,0,270,70)],bei_past13=[box(520,84,588,152)],gu_push13=[box(0,98,40,202)],shen_me=[box(190,20,296,112)],yu_who13=[box(6,382,62,478)])
FLAT=dict(gu_stop=[([(236,78),(476,184),(448,240),(400,252),(376,262),(358,300),(346,314),(134,222)],(420,210))],alarm13=[(box(346,477,412,528),(352,462))],bei_door13=[([(494,300),(530,304),(538,340),(494,338)],(470,322))])      # outline, where to take the colour
def flat(a,P,at,s=3):
    x,y=at; c=np.median(a[y-6:y+7,x-6:x+7].reshape(-1,3),0); m=poly(a,[P],s); return a*(1-m)+(c+np.random.default_rng(2).normal(0,1.5,(1280,704,1)))*m
WARM=("bei_door13","red_floor","cake_floor")
if __name__=="__main__":
    import json
    for n in [k.rstrip("B") for k in json.load(open(W+"e13_pick.json"))]:
        a=rd(n)
        for p in SIGNS.get(n,[]): a=plain(a,p,4)
        for p,at in FLAT.get(n,[]): a=flat(a,p,at)
        if n not in WARM: a=neutral(a)
        if n=="yu_who13": a=to(a,hair(a),800)
        if n=="red_floor":
            r,g,b=a[...,0],a[...,1],a[...,2]; y,x=np.mgrid[:1280,:704]; m=np.clip((g-52)/25,0,1)*np.clip((r-g-15)/20,0,1)*(x>100)*(x<510)*(y>800)*(y<1140); m=soft(m.astype(np.float32),2.5); m=m if m.ndim==3 else m[...,None]; l=a.mean(-1,keepdims=True); a=a*(1-m)+(l*np.array([1.17,.95,.88],np.float32)*1.08)*m
        wr(n,a)
