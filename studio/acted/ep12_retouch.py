"""e12_retouch.py : start pictures of acted episode 12: neutral light in the train, black hair that ends softly at the neck, a red coat around the cake, no scribbled lettering; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e12_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e12_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
END=dict(yu_said12=800,yu_which12=560,yu_last12=800)
if __name__=="__main__":
    for n,y in END.items(): b=neutral(rd(n)); wr(n,to(b,hair(b),y))
    a=rd("cake12"); r,g,b=a[...,0],a[...,1],a[...,2]; m=soft(np.clip((b-g-8)/20,0,1)*np.clip((r-b+4)/14,0,1),1.5); m=m[...,None] if m.ndim==2 else m; red=np.stack([r*1.18,g*.85,g*1.0+3],-1); wr("cake12",a*(1-m)+red*m)
    wr("plates12",plain(rd("plates12"),[(290,970),(402,992),(396,1056),(282,1036)],4))
    wr("qing_call",plain(rd("qing_call"),[(344,34),(388,34),(388,94),(344,94)],4))
    a=rd("city12"); m=np.zeros(a.shape[:2],np.float32); m[846:876,425:578]=1; m=soft(m,3)*np.clip((a[...,0]-a[...,1]-25)/40,0,1)[...,None]; wr("city12",a*(1-m)+np.array([26,24,28],np.float32)*m)
