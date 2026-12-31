"""e16_retouch.py : start pictures of acted episode 16: neutral light, black hair for Jiang Yu, no signs, no badges, dull blue in the cabin, no emergency button on the desk; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e16_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e16_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
box=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SIGNS=dict(qin_mine=[box(26,240,224,372)],yu_run16=[box(514,410,624,486)],qin_floor16=[box(512,556,652,644)],qin_cab=[box(320,100,428,192)],qin_last16=[box(566,1020,634,1086)])
WARM=("qin_table","qin_ill","qin_lie","qin_seven","yu_seven16","papers16","qin_cab","qin_last16","yu_qin16","shen_check","shen_care","yu_end16","switch16","button16","panel16","tunnel16","qin_floor16")
CAB=("qin_cab","qin_last16","yu_qin16","shen_check","shen_care","yu_end16","switch16")
def calmblue(a,k=.55):
    """the electric blue of the cabin window becomes a dull night blue"""
    l=a.mean(-1,keepdims=True); m=cv2.GaussianBlur(np.clip((a[...,2]-a[...,0]-14)/26,0,1).astype(np.float32),(0,0),4)[...,None]; return a*(1-m*k)+l*np.array([.86,.98,1.16],np.float32)*m*k
if __name__=="__main__":
    import json
    for n in [k.rstrip("B") for k in json.load(open(W+"e16_pick.json"))]:
        a=rd(n)
        for p in SIGNS.get(n,[]): a=plain(a,p,4)
        if n not in WARM: a=neutral(a)
        if n in CAB: a=calmblue(a)
        if n in ("yu_onething","yu_radio","yu_worry16","yu_end16","yu_qin16"): a=to(a,hair(a),900)
        if n=="tunnel16": a[1120:]*=np.linspace(1,.12,160)[:,None,None]**.45; m=np.zeros((1280,704),np.float32); m[1140:,110:620]=1; m=cv2.GaussianBlur(m,(0,0),8)[...,None]; a=a*(1-m)+np.array([7,8,11],np.float32)*m     # no lettering on the desk
        if n=="panel16":                           # the red emergency button is gone: a black hole
            c=(616,865); E=cv2.GaussianBlur(cv2.circle(np.zeros((1280,704),np.uint8),c,44,255,-1).astype(np.float32)/255,(0,0),2.5)[...,None]; r=np.clip((a[...,:1]-a[...,1:2]-18)/20,0,1); a=a*(1-E)+(a.mean(-1,keepdims=True)*(.75-.5*r))*E
        wr(n,a)
