"""e22_retouch.py : start pictures of acted episode 22: neutral light, black hair for Jiang Yu, no signs, no badges, dull blue in the cabin, no emergency button on the desk; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e22_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e22_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
box=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SIGNS=dict(door22=[box(422,328,510,376)],tao_open22=[box(8,190,66,260)])
RIM=dict()
WARM=('yu_knock22', 'yu_same22', 'yu_slide22', 'yu_why22', 'yu_sorry22', 'qing_voice22', 'qing_knock22', 'qing_smile22', 'knuckles22', 'bei_again22', 'bei_last22', 'door22')
CAB=('yu_knock22', 'yu_same22', 'yu_slide22', 'yu_why22', 'yu_sorry22', 'qing_voice22', 'qing_knock22', 'qing_smile22')
def calmblue(a,k=.55):
    """the electric blue of the cabin window becomes a dull night blue"""
    l=a.mean(-1,keepdims=True); m=cv2.GaussianBlur(np.clip((a[...,2]-a[...,0]-14)/26,0,1).astype(np.float32),(0,0),4)[...,None]; return a*(1-m*k)+l*np.array([.86,.98,1.16],np.float32)*m*k
def dim(a,x0,y0,x1,y1,top=34,g=14):
    """lights in a window that should be dark: nothing in this box is brighter than top"""
    m=np.zeros(a.shape[:2],np.float32); m[max(0,y0):max(0,y1),max(0,x0):x1]=1; m=cv2.GaussianBlur(m,(0,0),g)[...,None]; l=a.mean(-1,keepdims=True); b=cv2.GaussianBlur(l[...,0],(0,0),2)[...,None]; n=l*np.minimum(1,(top*.6+b*.12)/np.maximum(b,1))*np.array([.92,1,1.12],np.float32); return a*(1-m)+n*m
DIM={'yu_same22': [(-40, 30, 150, 200, 30), (-40, 380, 160, 560, 40), (655, 80, 780, 330, 40), (-40, 560, 90, 760, 40)], 'yu_why22': [(-40, -40, 130, 330, 30)], 'yu_sorry22': [(-40, -40, 110, 300, 30), (-40, 655, 110, 745, 40)], 'yu_slide22': [(640, -40, 780, 480, 40)], 'qing_voice22': [(85, -40, 230, 560, 70, 30)], 'qing_smile22': [(420, 20, 780, 160, 36)]}
def blood(a):
    """a smear of dried blood on the yellow cuff, soaked in and uneven"""
    r=np.random.default_rng(5); h,w=a.shape[:2]; m=np.zeros((h,w),np.float32)
    for cx,cy,s,k in ((430,672,20,26),(392,690,14,18),(452,640,10,12),(345,668,8,10),(415,610,7,8),(440,560,5,6),(372,632,5,5)):
        for i in range(k): x,y=r.normal((cx,cy),(s,s*.7)); cv2.ellipse(m,(int(x),int(y)),(int(r.uniform(.15,.6)*s)+1,int(r.uniform(.1,.45)*s)+1),float(r.uniform(-60,20)),0,360,1,-1,cv2.LINE_AA)
    N=lambda g: (lambda n:(n-n.mean())/n.std())(cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),g))
    m=cv2.GaussianBlur(m,(0,0),5)+.10*N(5)+.06*N(1.6); m=np.clip((m-.34)/.16,0,1)*np.clip((h*.56-np.arange(h,dtype=np.float32))/6,0,1)[:,None]; Y=np.clip((np.minimum(a[...,0],a[...,1])-a[...,2]-30)/30,0,1); Y=cv2.morphologyEx(cv2.GaussianBlur(Y.astype(np.float32),(0,0),1.2),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8)); red=cv2.GaussianBlur(cv2.dilate(np.clip((a[...,0]-a[...,1]*1.9-30)/30,0,1).astype(np.float32)*(np.arange(h)[:,None]<710)*(np.arange(w)>400),np.ones((9,9),np.uint8)),(0,0),2); m=np.maximum(m*Y,red)[...,None].clip(0,1)
    l=cv2.GaussianBlur(a.max(-1),(0,0),6)[...,None]/215; t=(.8+.14*N(6)[...,None]).clip(.5,1.1); return a*(1-m*.94)+np.array([128,16,12],np.float32)*l*t*m*.94
def unrim(a,y1,k=1):
    """blue edge light on a face -> dim and neutral, above line y1"""
    m=np.clip((a[...,2]-a[...,0]-2)/22,0,1).astype(np.float32); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),4)[...,None]*np.clip((y1-np.arange(1280,dtype=np.float32))/40,0,1)[:,None,None]; l=a.mean(-1,keepdims=True); return a*(1-m)+(np.minimum(l,26+l*.5) if k else l*.92)*np.array([1.06,.98,.96] if k else [1.16,.97,.87],np.float32)*m
def paleblue(a):
    """blue light on a whole face -> pale and neutral, the shadows stay slightly cool"""
    m=np.clip((a[...,2]-a[...,0]+34)/44,0,1).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),7)[...,None]; l=a.mean(-1,keepdims=True); w=np.clip((cv2.GaussianBlur(l[...,0],(0,0),9)-38)/40,0,1)[...,None]; return a*(1-m)+l*(np.array([1.15,.97,.88],np.float32)*w+np.array([.93,.99,1.08],np.float32)*(1-w))*m
if __name__=="__main__":
    import json
    for n in [k.rstrip("B") for k in json.load(open(W+"e22_pick.json"))]:
        a=rd(n)
        for p in SIGNS.get(n,[]): a=plain(a,p,4)
        if n not in WARM: a=neutral(a)
        if n in CAB: a=calmblue(a,.7)
        if n.startswith("yu_") and n!="yu_knock22": a=to(a,hair(a),900)
        for b in DIM.get(n,[]): a=dim(a,*b)
        if n=='yu_knock22':
            m=np.zeros(a.shape[:2],np.float32); cv2.fillPoly(m,[np.array([(296,-20),(730,-20),(730,215),(640,128),(560,120),(470,82),(400,74),(330,92),(296,125)])],1); m=cv2.GaussianBlur(m,(0,0),7)[...,None]; a=a*(1-m)+np.array([24,26,34],np.float32)*m
            b=np.zeros(a.shape[:2],np.float32); b[:330,296:]=1; h=cv2.GaussianBlur((np.clip((a[...,2]-a[...,0]-14)/30,0,1)*b).astype(np.float32),(0,0),2.5)[...,None]; a=a*(1-h)+np.array([26,26,34],np.float32)*h
            f=np.zeros(a.shape[:2],np.float32); cv2.fillPoly(f,[np.array([(200,312),(300,318),(300,420),(330,560),(262,545),(232,420)])],1); f=cv2.GaussianBlur(f,(0,0),14)[...,None]*np.clip((a.mean(-1,keepdims=True)-45)/30,0,1); l=a.mean(-1,keepdims=True); a=a*(1-f*.75)+l*np.array([1.14,.97,.93],np.float32)*f*.75
        if n=='gu_wait22':
            m=np.zeros(a.shape[:2],np.float32); m[225:330,585:700]=1; r=cv2.GaussianBlur((np.clip((a[...,0]-a[...,1]-10)/20,0,1)*m).astype(np.float32),(0,0),4)[...,None]; r=np.clip(r*1.8,0,1); a=a*(1-r)+np.array([168,170,182],np.float32)*r
        if n in RIM:
            x0,x1,y=RIM[n]; k=np.zeros((1280,704),np.float32); k[:,x0:x1]=1; k=cv2.GaussianBlur(k,(0,0),10)[...,None]; a=a*(1-k)+unrim(a,y,n not in ('yu_plan17','yu_wall22'))*k
        wr(n,a)
