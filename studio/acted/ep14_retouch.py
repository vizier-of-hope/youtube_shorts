"""e14_retouch.py : start pictures of acted episode 14: neutral light, black hair for Jiang Yu, no scribbled signs, a triangular hole in the key; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e14_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e14_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
box=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SIGNS=dict(shen_silent14=[box(562,238,622,330)],yu_gone14=[box(586,46,650,176)],gu_notme=[box(492,96,612,224),box(0,240,104,312)],yu_dead14=[box(0,374,60,466)],yu_why14=[box(274,412,322,560)])
def trikey(a):
    """the round hole of the tube key becomes a triangle"""
    c=np.array([564.,897.]); E=np.zeros((1280,704),np.uint8); cv2.ellipse(E,(564,897),(49,43),-38,0,360,255,-1); f=np.array([41,34,35],np.float32)+np.random.default_rng(1).normal(0,2.5,(1280,704,1)); m=cv2.GaussianBlur((E/255.).astype(np.float32),(0,0),2)[...,None]; a=a*(1-m)+f*m
    P=np.array([[c[0]+36*np.cos(t),c[1]+34*np.sin(t)] for t in np.deg2rad([-100,20,140])]); g=lambda Q,s: cv2.GaussianBlur(cv2.fillPoly(np.zeros((1280,704),np.uint8),[np.int32(Q)],255).astype(np.float32)/255,(0,0),s)[...,None]
    l=g(P+np.array([1.5,3.5]),1.0); a=a*(1-l)+np.array([112,102,100],np.float32)*l; d=g(P,1.0); return a*(1-d)+np.array([3,2,2],np.float32)*d
WARM=("shen_kneel14","tao_ears14","lock14","key14","depot14")
if __name__=="__main__":
    import json
    for n in [k.rstrip("B") for k in json.load(open(W+"e14_pick.json"))]:
        a=rd(n)
        for p in SIGNS.get(n,[]): a=plain(a,p,4)
        if n not in WARM: a=neutral(a)
        if n in ("yu_dead14","yu_eyes14"): a=to(a,hair(a),800)
        if n=="yu_almost":                         # a blue thing on the ceiling beside her nose
            z=a[290:365,160:312]; b=z[...,2]-z[...,0]; m=cv2.GaussianBlur(cv2.dilate((b>16).astype(np.float32),np.ones((5,5))),(0,0),1.6)[...,None]; skin=cv2.GaussianBlur((z[...,0]-z[...,2]>14).astype(np.float32),(0,0),1.0)[...,None]; m=m*(1-skin); a[290:365,160:312]=z*(1-m)+np.array([116,114,117],np.float32)*m
        if n=="key14": a=trikey(a)
        wr(n,a)
