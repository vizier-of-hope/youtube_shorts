"""e21_retouch.py : start pictures of acted episode 21: neutral light, black hair for Jiang Yu, no signs, no badges, dull blue in the cabin, no emergency button on the desk; still_orig -> still"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"still_orig/e21_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e21_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def to(b,s,y): w=np.clip((y+60-np.arange(1280,dtype=np.float32))/120,0,1)[:,None,None]; return b*(1-w)+s*w
box=lambda x0,y0,x1,y1: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SIGNS=dict(qing_up21=[box(385,8,703,98)])
RIM=dict()
WARM=('yu_open21','yu_quiet21','yu_lamp21','yu_dream21','yu_sees21','yu_cry21','yu_she21','yu_think21','qing_crouch21','qing_hear21','qing_up21','palm21','old21','depot21','pin21','shen_door21','yu_depot21')
CAB=('yu_open21','yu_quiet21','yu_lamp21','yu_dream21','yu_sees21','yu_cry21','yu_she21','yu_think21','qing_crouch21','qing_hear21','qing_up21')
def calmblue(a,k=.55):
    """the electric blue of the cabin window becomes a dull night blue"""
    l=a.mean(-1,keepdims=True); m=cv2.GaussianBlur(np.clip((a[...,2]-a[...,0]-14)/26,0,1).astype(np.float32),(0,0),4)[...,None]; return a*(1-m*k)+l*np.array([.86,.98,1.16],np.float32)*m*k
def dim(a,x0,y0,x1,y1,top=34,g=14):
    """lights in a window that should be dark: nothing in this box is brighter than top"""
    m=np.zeros(a.shape[:2],np.float32); m[max(0,y0):max(0,y1),max(0,x0):x1]=1; m=cv2.GaussianBlur(m,(0,0),g)[...,None]; l=a.mean(-1,keepdims=True); b=cv2.GaussianBlur(l[...,0],(0,0),2)[...,None]; n=l*np.minimum(1,(top*.6+b*.12)/np.maximum(b,1))*np.array([.92,1,1.12],np.float32); return a*(1-m)+n*m
DIM=dict(yu_quiet21=[(-40,40,175,250),(615,-40,760,170)],yu_lamp21=[(-40,-40,165,300,50),(625,-40,760,480,50)],yu_dream21=[(-40,-40,105,320),(662,-40,760,420,44)],yu_sees21=[(-40,-40,105,450),(640,-40,760,200)],yu_cry21=[(-40,-40,105,320),(672,-40,760,620),(600,-40,760,90)],qing_hear21=[(200,85,262,172,30,6)],yu_she21=[(-40,-40,118,420),(100,120,172,235,30,6),(668,-40,760,330,44)],yu_depot21=[(25,640,120,760,60),(-40,850,160,970,40)],depot21=[(160,680,250,780,26),(415,680,505,780,26),(265,345,405,430,26)])
def skinnails(a):
    """red nails -> bare nails"""
    for x,y in ((240,282),(296,238),(364,260),(432,326),(169,523)):
        Y,X=np.mgrid[0:1280,0:704].astype(np.float32); m=np.clip(1.5-np.hypot((X-x)/30,(Y-y)/42)*1.2,0,1); red=np.clip((a[...,0]-a[...,1]*1.45-14)/22,0,1)*m; red=cv2.GaussianBlur(red,(0,0),2)[...,None]; l=a.mean(-1,keepdims=True)*1.18; a=a*(1-red*.9)+l*np.array([1.20,.94,.86],np.float32)*red*.9
    return a
def rustless(a):
    """orange paint -> faded grey blue"""
    l=a.mean(-1,keepdims=True); m=cv2.GaussianBlur(np.clip((a[...,0]-a[...,2]-12)/30,0,1).astype(np.float32),(0,0),3)[...,None]; return (a*(1-m)+l*np.array([.82,.98,1.16],np.float32)*m)*.9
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
    for n in [k.rstrip("B") for k in json.load(open(W+"e21_pick.json"))]:
        a=rd(n)
        for p in SIGNS.get(n,[]): a=plain(a,p,4)
        if n not in WARM: a=neutral(a)
        if n in CAB: a=calmblue(a,.85 if n=='yu_open21' else .6)
        if n.startswith("yu_"): a=to(a,hair(a),900)
        for b in DIM.get(n,[]): a=dim(a,*b)
        if n=='palm21': a=skinnails(a)
        if n=='depot21': a=rustless(a)
        if n in RIM:
            x0,x1,y=RIM[n]; k=np.zeros((1280,704),np.float32); k[:,x0:x1]=1; k=cv2.GaussianBlur(k,(0,0),10)[...,None]; a=a*(1-k)+unrim(a,y,n not in ('yu_plan17','yu_wall21'))*k
        wr(n,a)
