"""colour corrections of acted episode 9: NAME -> function on the list of frames; the tools are those of episodes 5 to 8"""
from e8_grade import *
def blur(a,s): return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def bluesign(q,l): n,_=flat((30,58,136))(q,l); b=blur(q,1.2); return n,np.clip((b[...,2]-b[...,0]-16)/14,0,1)
def redsign(q,l): n,_=flat((150,30,42))(q,l); b=blur(q,1.2); return n,np.clip((b[...,0]-b[...,2]-18)/14,0,1)
def night(q,l):
    """a reflected head in the dark window: only night is left there"""
    y=np.arange(q.shape[0],dtype=np.float32)[:,None]; return np.minimum(blur(l[...,0],5)[...,None]*.16+4,13)*np.array([.95,.95,1.15],np.float32),np.clip((715-y)/110,0,1)*np.ones(q.shape[:2],np.float32)
def hoop(q,l): n,w=flat((176,168,184))(q,l); return n,w
def bluesign2(q,l): n,_=flat((22,34,118))(q,l); b=blur(q,4); return n,np.clip((b[...,2]-b[...,0]-14)/14,0,1)*np.clip((blur(l[...,0],1.2)-28)/14,0,1)
def brownlock(q,l): b=blur(q,1.5); return (l*.42+8)*np.array([1.6,.86,.52],np.float32),np.clip((30-(b[...,0]-b[...,2]))/14,0,1)*np.clip((185-l[...,0])/25,0,1)
def noyellow(L):
    """a yellow line in the window behind her becomes part of the dark tunnel"""
    R=[]; W=soft(np.pad(np.ones((250-24,262-24),np.float32),12),6)
    for a in L:
        a=a.copy(); q=a[232:482,0:262].astype(np.float32); b=blur(q,1.2); w=np.clip((np.minimum(b[...,0],b[...,1])-b[...,2]-22)/18,0,1); w=blur(cv2.dilate(w,np.ones((5,5),np.uint8)),1.2)[...,None]; l=q.mean(-1,keepdims=True); a[232:482,0:262]=mix(q,l*.22*np.array([.95,1.,1.25],np.float32)+12,w*np.maximum(W,(np.arange(262)<20)[None,:,None])); R.append(a)
    return R
def still(name,z0=1.0,z1=1.07,cx=.62,cy=.72):
    """the start picture itself with a slow push in: filming had burnt out the hand"""
    def go(L):
        s=cv2.imread(W0+f"start2/e9_{name}.png")[:,:,::-1].astype(np.float32); g=s.mean(-1,keepdims=True); blue=np.clip((s[...,2]-s[...,0]-60)/60,0,1)[...,None]; s=s*(1-blue*.35)+(g*np.array([.7,.95,1.9],np.float32))*blue*.35; h,w=s.shape[:2]; R=[]; rng=np.random.default_rng(3)
        for i in range(len(L)):
            t=i/24; z=z0+(z1-z0)*i/(len(L)-1); dx=1.6*np.sin(t*1.9)+.7*np.sin(t*4.3+1); dy=1.3*np.sin(t*1.5+.6)+.6*np.sin(t*3.7); M=np.float32([[z,0,(1-z)*cx*w+dx*z],[0,z,(1-z)*cy*h+dy*z]]); a=cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); R.append((a*(1+.012*np.sin(t*2.6))+rng.normal(0,1.6,(h,w,1))).clip(0,255).astype(np.uint8))
        return R
    return go
W0="/tmp/claude-0/s/943993868521/scratchpad/wan/"
RING=[(84+33*np.cos(t),199+39*np.sin(t)) for t in np.linspace(0,2*np.pi,40)]
LOCK=[(86,712),(220,712),(150,860),(152,917),(188,1020),(267,1036),(206,1105),(143,1152),(79,1168),(36,1090),(44,980),(92,885)]
CORE_B=[(107,400),(112,331),(124,282),(143,216),(176,165),(220,118),(262,103),(300,68),(375,52),(405,80),(455,84),(510,84),(566,114),(590,160),(636,198),(660,262),(672,325),(672,400),(600,395),(520,385),(462,360),(425,310),(405,285),(380,290),(330,285),(285,290),(255,330),(235,380),(215,430),(130,440)]
SIDE_B=[[(82,390),(100,300),(135,200),(235,380),(214,430),(190,455),(176,500),(182,560),(150,520),(100,450)],[(600,120),(640,170),(704,330),(700,420),(660,560),(610,560),(600,400),(660,390),(640,220)]]
WIN=[(-80,0),(330,0),(330,140),(318,155),(265,172),(214,205),(168,262),(143,322),(132,368),(147,418),(158,455),(154,485),(163,522),(191,543),(204,567),(231,604),(222,625),(190,700),(180,730),(-80,730)]
FRINGE=[(240,280),(430,280),(484,372),(440,405),(250,390)]
def greystrand(q,l): return l*np.array([.94,.92,.97],np.float32)*.92,np.clip((66-l[...,0])/18,0,1)
HEAD_B=[(130,200),(600,170),(640,700),(170,700)]
GRADE={"bei_sister":chain(two(CORE_B,SIDE_B,HEAD_B),tracked([FRINGE],greystrand,5,HEAD_B)),"zhou_alike":tracked([WIN],night,5,[(160,250),(300,180),(500,180),(500,600),(250,600)]),
"yu_away":tracked([[(440,316),(454,322),(504,343),(498,420),(470,411),(432,396)]],bluesign,1.6,[(450,180),(640,180),(640,480),(505,480),(505,300),(450,300)]),
"shen_look":tracked([[(-12,230),(26,238),(28,294),(-12,288)]],redsign,1.6,[(0,150),(60,150),(60,420),(0,420)]),
"yu_yield":tracked([RING],hoop,1.6,[(30,130),(140,130),(140,260),(30,260)]),"yu_done":tracked([[(-60,232),(58,292),(58,360),(-60,298)],[(108,318),(150,340),(150,408),(108,386)]],bluesign2,1.6,[(0,180),(50,180),(50,420),(0,420)]),
"tao_white":tracked([LOCK],brownlock,4,[(0,750),(352,750),(352,1280),(0,1280)]),"yu_heart":noyellow,"bag9":still("bag9")}
