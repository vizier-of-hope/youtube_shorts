"""e15_retouch.py : start pictures of acted episode 15: neutral light, black hair for Jiang Yu, no signs, no red spots on the floor; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e15_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e15_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
box=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SIGNS=dict(gu_exactly=[box(216,460,266,566)],zhou_apart=[box(564,274,610,372)],shadow15=[box(288,74,336,130)],yu_light15=[box(52,60,218,150)],yu_seat15=[box(108,20,226,102)],lipstick15=[box(124,846,256,976),box(440,1094,574,1212)])
WARM=("gu_smoke","tao_hide","yu_notme15","shadow15","yu_smell","straps15","lipstick15")
if __name__=="__main__":
    import json
    for n in [k.rstrip("B") for k in json.load(open(W+"e15_pick.json"))]:
        a=rd(n)
        for p in SIGNS.get(n,[]): a=plain(a,p,4)
        if n not in WARM: a=neutral(a)
        if n in ("yu_seat15","yu_light15","yu_eight15","yu_notmine"): a=to(a,hair(a),1000 if n=="yu_seat15" else 800)
        if n=="shadow15":                          # nobody may be recognised: head and neck turn black
            E=cv2.ellipse(np.zeros((1280,704),np.uint8),(420,270),(150,205),0,0,360,255,-1); l=a.mean(-1); m=cv2.GaussianBlur(((E>0)&(l<105)).astype(np.float32),(0,0),2.2)[...,None]; a=a*(1-.84*m)
        wr(n,a)
