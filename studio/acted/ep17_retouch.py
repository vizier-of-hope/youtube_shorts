"""e17_retouch.py : start pictures of acted episode 17: neutral light, black hair for Jiang Yu, no signs, no badges, dull blue in the cabin, no emergency button on the desk; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e17_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e17_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
box=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SIGNS=dict(works17=[box(342,606,392,664)],gu_fault=[box(6,388,48,508),box(296,420,318,478)],stares17=[box(44,80,122,164)])
RIM=dict(zhou_wires=(175,600,500))
WARM=('zhou_wires', 'zhou_stop17', 'gu_driver', 'yu_calm17', 'yu_wall17', 'yu_plan17', 'tao_crash', 'zhou_track', 'works17', 'rails17')
CAB=('zhou_wires', 'zhou_stop17', 'gu_driver', 'yu_calm17', 'yu_wall17', 'yu_plan17', 'tao_crash', 'zhou_track')
def calmblue(a,k=.55):
    """the electric blue of the cabin window becomes a dull night blue"""
    l=a.mean(-1,keepdims=True); m=cv2.GaussianBlur(np.clip((a[...,2]-a[...,0]-14)/26,0,1).astype(np.float32),(0,0),4)[...,None]; return a*(1-m*k)+l*np.array([.86,.98,1.16],np.float32)*m*k
def blood(a):
    """a smear of dried blood on the yellow cuff, soaked in and uneven"""
    r=np.random.default_rng(5); h,w=a.shape[:2]; m=np.zeros((h,w),np.float32)
    for cx,cy,s,k in ((430,672,20,26),(392,690,14,18),(452,640,10,12),(345,668,8,10),(415,610,7,8),(440,560,5,6),(372,632,5,5)):
        for i in range(k): x,y=r.normal((cx,cy),(s,s*.7)); cv2.ellipse(m,(int(x),int(y)),(int(r.uniform(.15,.6)*s)+1,int(r.uniform(.1,.45)*s)+1),float(r.uniform(-60,20)),0,360,1,-1,cv2.LINE_AA)
    n=cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),3); n=(n-n.min())/(n.max()-n.min()); m=cv2.GaussianBlur(m,(0,0),1.6)*(.62+.5*n); Y=cv2.GaussianBlur((np.clip((np.minimum(a[...,0],a[...,1])-a[...,2]-40)/30,0,1)).astype(np.float32),(0,0),1.2); Y=np.maximum(Y,cv2.GaussianBlur(cv2.rectangle(np.zeros((h,w),np.float32),(440,650),(484,710),1,-1),(0,0),4)); m=(m*Y).clip(0,.93)[...,None]
    return a*(1-m)+(a*np.array([.42,.07,.5],np.float32)+np.array([14,3,4],np.float32))*m
def unrim(a,y1,k=1):
    """blue edge light on a face -> dim and neutral, above line y1"""
    m=np.clip((a[...,2]-a[...,0]-2)/22,0,1).astype(np.float32); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),4)[...,None]*np.clip((y1-np.arange(1280,dtype=np.float32))/40,0,1)[:,None,None]; l=a.mean(-1,keepdims=True); return a*(1-m)+(np.minimum(l,26+l*.5) if k else l*.92)*np.array([1.06,.98,.96] if k else [1.16,.97,.87],np.float32)*m
def paleblue(a):
    """blue light on a whole face -> pale and neutral, the shadows stay slightly cool"""
    m=np.clip((a[...,2]-a[...,0]+34)/44,0,1).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),7)[...,None]; l=a.mean(-1,keepdims=True); w=np.clip((cv2.GaussianBlur(l[...,0],(0,0),9)-38)/40,0,1)[...,None]; return a*(1-m)+l*(np.array([1.15,.97,.88],np.float32)*w+np.array([.93,.99,1.08],np.float32)*(1-w))*m
if __name__=="__main__":
    import json
    for n in [k.rstrip("B") for k in json.load(open(W+"e17_pick.json"))]:
        a=rd(n)
        for p in SIGNS.get(n,[]): a=plain(a,p,4)
        if n not in WARM: a=neutral(a)
        if n in CAB: a=calmblue(a)
        if n in ("yu_calm17","yu_wall17","yu_plan17","yu_guilt17","doors17"): a=to(a,hair(a),900)
        if n=='sleeve17': a=blood(a)
        if n in ('yu_plan17','yu_wall17'): a=paleblue(a)
        if n in RIM:
            x0,x1,y=RIM[n]; k=np.zeros((1280,704),np.float32); k[:,x0:x1]=1; k=cv2.GaussianBlur(k,(0,0),10)[...,None]; a=a*(1-k)+unrim(a,y,n not in ('yu_plan17','yu_wall17'))*k
        wr(n,a)
