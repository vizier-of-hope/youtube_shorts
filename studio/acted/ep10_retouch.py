"""e10_retouch.py : start pictures of acted episode 10: neutral light, black hair that ends softly at the neck, plain signs; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
from e9_retouch import dark
rd=lambda n: cv2.imread(W+f"still_orig/e10_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e10_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
K=704/300
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
def head(a,P,lum=150): l=a.mean(-1,keepdims=True); s=a[...,0]-a[...,2]; n=(l*.52+4)*np.array([.99,.98,1.03],np.float32); m=poly(a,[[(x*K,y*K) for x,y in P]],2.5)*soft(np.clip((62-s)/14,0,1)*np.clip((lum-l[...,0])/22,0,1),1.0); return a*(1-m)+n*m
SIS=[(38,110),(60,88),(92,85),(110,58),(150,48),(195,56),(224,85),(226,112),(205,105),(185,135),(165,165),(158,200),(150,205),(145,150),(125,145),(120,175),(100,200),(85,260),(60,302),(42,285),(33,190)]
HAND=[(113,110),(125,97),(165,92),(205,98),(232,125),(236,165),(255,185),(265,250),(262,285),(245,270),(228,210),(215,190),(212,165),(198,165),(193,195),(180,170),(165,135),(140,120),(118,145)]
END=dict(yu_wrote=720,yu_tick10=640,yu_stand10=420,yu_alone=430,yu_dawn=760,yu_ahead=600,yu_down=800,yu_truth=480,gu_threat=420,gu_quiet=500,shen_want=560)
if __name__=="__main__":
    for n,y in END.items(): b=neutral(rd(n)); wr(n,to(b,hair(b),y))
    wr("yu_sister",head(neutral(rd("yu_sister")),SIS)); wr("yu_hand10",head(neutral(rd("yu_hand10")),HAND))
    for n in ("tao_woman","tao_insane"): wr(n,neutral(rd(n)))
    st=lambda n: cv2.imread(W+f"still/e10_{n}.png")[:,:,::-1].astype(np.float32)
    a=st("yu_ahead"); q=a[205:345,535:640]; m=soft(cv2.dilate((cv2.GaussianBlur(q[...,0]-q[...,2],(0,0),1.5)>16).astype(np.uint8),np.ones((5,5),np.uint8)),1.6); m[:, :8]*=0; a[205:345,535:640]=q*(1-m)+(np.array([118,115,121],np.float32)+cv2.GaussianBlur(R.normal(0,3,q.shape[:2]).astype(np.float32),(0,0),1)[...,None])*m; wr("yu_ahead",a)
    wr("yu_dawn",plain(st("yu_dawn"),[(106,100),(152,146),(150,240),(100,206)],5)); wr("shen_want",plain(plain(st("shen_want"),[(82,160),(180,214),(166,258),(66,206)],4),[(60,238),(158,284),(140,336),(26,292)],4))
    a=rd("yu_job")
    for P in ([(-5,232),(26,236),(34,280),(28,340),(-5,348)],): a=plain(a,P,7)
    wr("yu_job",a); wr("dummy10",dark(rd("dummy10"),[(648,372),(720,372),(720,432),(648,432)],(8,7,10),5))
