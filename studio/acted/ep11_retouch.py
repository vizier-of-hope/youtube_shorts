"""e11_retouch.py : start pictures of acted episode 11: neutral light, black hair that ends softly at the neck, grey hair for Zhou, plain signs; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e11_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e11_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
K=704/290
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
def zone(a,P,k,add,lum,sat,s=2.5): l=a.mean(-1,keepdims=True); d=a[...,0]-a[...,2]; m=poly(a,[[(x*K,y*K) for x,y in P]],s)*soft(np.clip((sat-d)/14,0,1)*np.clip((lum-l[...,0])/22,0,1),1.0); return a*(1-m)+(l*k+add)*np.array([.99,.98,1.03],np.float32)*m
END=dict(yu_notrules=440,yu_more=770,yu_unchanged=480,yu_forgot=560,yu_reverse=800,yu_six11=450,yu_true=800,yu_silent11=560,yu_glass11=620,gu_where=470,gu_nonsense=600)
if __name__=="__main__":
    for n,y in END.items(): b=neutral(rd(n)); wr(n,to(b,hair(b),y))
    for n in ("zhou_sent","tao_false","tao_which"): wr(n,neutral(rd(n)))
    Z=[(x-175,y+200) for x,y in [(410,286),(404,240),(403,190),(416,140),(451,101),(500,80),(550,74),(600,82),(639,107),(658,141),(666,180),(666,230),(658,250),(648,235),(640,190),(625,160),(600,148),(560,145),(520,150),(480,165),(455,190),(443,220),(440,255),(432,290)]]
    wr("zhou_state",zone(rd("zhou_state"),[(x/K,y/K) for x,y in Z],1.32,16,215,96,3.5))
    T=[(131,540),(131,280),(174,140),(249,86),(314,45),(421,40),(529,67),(605,140),(652,237),(668,409),(674,550),(637,549),(594,463),(508,334),(421,226),(368,196),(352,196),(314,226),(249,302),(206,377),(185,452),(168,549)]
    st=lambda n: cv2.imread(W+f"still/e11_{n}.png")[:,:,::-1].astype(np.float32)
    wr("yu_true",zone(st("yu_true"),[(x/K,y/K) for x,y in T],.52,4,165,46,4))
    wr("yu_notrules",plain(st("yu_notrules"),[(84,494),(148,498),(142,592),(82,588)],4)); wr("yu_reverse",plain(st("yu_reverse"),[(102,36),(182,106),(160,188),(74,122)],4)); wr("yu_six11",plain(st("yu_six11"),[(168,306),(230,308),(226,358),(168,356)],4))
