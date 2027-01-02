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
    # after the first rehearsals: a glint under the nose, a patterned wall that grew cracks, the smudge beside the candle box
    import matte
    wr("plates12",plain(rd("plates12"),[(318,970),(402,992),(396,1056),(292,1036)],3))
    a=rd("yu_night12"); y,x=np.mgrid[:1280,:704].astype(np.float32); m=np.clip(1.9-np.hypot((x-468)/46,(y-684)/50)*1.3,0,1)[...,None]; l=cv2.GaussianBlur(a.mean(-1),(0,0),1)[...,None]; c=a[570:630,280:340].mean((0,1)); c=c/c.mean(); n=np.where(l>172,172+(l-172)*.4,l); t=np.clip((l-150)/50,0,1)*.75; b=a*n/np.maximum(l,1); wr("yu_night12",a*(1-m)+(b*(1-t)+n*c*t)*m)
    p=cv2.imread(W+"t2_yu_wait12.png")[:,:,::-1]; f=matte.person(p.copy()); f=cv2.GaussianBlur(cv2.dilate(f,np.ones((9,9))),(0,0),4)[...,None]; b=cv2.GaussianBlur(p.astype(np.float32),(0,0),7); w=np.clip((1010-np.arange(1280,dtype=np.float32))/60,0,1)[:,None,None]*(1-f); cv2.imwrite(W+"start2/e12_yu_wait12.png",(p*(1-w)+b*w).clip(0,255).astype(np.uint8)[:,:,::-1])
    # the rough cheek in the tearful close-up became a crust when filmed: smooth skin, the tear comes by itself
    a=rd("yu_ear12"); y,x=np.mgrid[:1280,:704].astype(np.float32); p=[(150,545),(215,520),(275,560),(262,640),(222,690),(215,780),(150,790),(140,660)]; m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(p)],255); m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),12)[...,None]
    u=a.clip(0,255).astype(np.uint8); s=cv2.GaussianBlur(cv2.medianBlur(cv2.medianBlur(u,31),31).astype(np.float32),(0,0),7); wr("yu_ear12",a*(1-m)+(s+np.random.default_rng(1).normal(0,2,(1280,704,1)))*m)
