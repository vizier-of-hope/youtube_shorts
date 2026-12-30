"""e9_retouch.py : start pictures of acted episode 9: neutral light, black hair, no reflection behind Zhou, no invented sign, a tighter bag; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
import e8_retouch as e; from e8_retouch import *
from sr import rd as film
rd=lambda n: cv2.imread(W+f"still_orig/e9_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e9_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
cool=lambda a,b=.93,r=1.02: a*np.array([r,1,b],np.float32)
def dark(a,P,col,s=6): m=poly(a,[P],s); return a*(1-m)+(np.array(col,np.float32)+cv2.GaussianBlur(R.normal(0,2,a.shape[:2]).astype(np.float32),(0,0),1)[...,None])*m
if __name__=="__main__":
    a=film(W+"out/E9S_tao_kill.mp4")[-1]; cv2.imwrite(W+"still_orig/e9_tao_kill.png",a[:,:,::-1])
    b=rd("bag9")[182:1280,100:704]; wr("bag9",cv2.resize(b,(704,1280),interpolation=cv2.INTER_LANCZOS4)*np.array([.96,1,1],np.float32))
    wr("zhou_alike",dark(rd("zhou_alike"),[(-20,176),(60,170),(120,180),(185,205),(160,262),(136,330),(130,400),(142,465),(140,520),(92,600),(60,690),(-20,690)],(9,8,14)))
    wr("shen_soft",hair(plain(neutral(rd("shen_soft")),[(42,356),(80,360),(76,422),(41,420)])))
    for n in ("yu_name9","gu_search"): wr(n,hair(cool(neutral(rd(n)))))
    for n in ("shen_white","shen_look","yu_heart","yu_yield","yu_three","yu_done","yu_away","yu_home","shen_rules","bei_sister"): wr(n,hair(neutral(rd(n))))
    for n in ("tao_white","tao_kill","tao_red","zhou_jiang","gu_knew","gu_tricked","closing9"): wr(n,neutral(rd(n)))
