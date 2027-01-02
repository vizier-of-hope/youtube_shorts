"""colour corrections of acted episode 6: NAME -> function on the list of frames; the tools are those of episode 5"""
from e5_grade import *
def at(P,x,y,k): return [(a/k+x,b/k+y) for a,b in P]       # points read off an enlarged crop -> clip pixels
FAN=[(121,310),(127,290),(143,277),(167,252),(193,237),(240,237),(272,252),(326,289),(329,303),(217,409),(205,437),(175,433),(170,402),(130,386)]
OVAL=[(176,384),(208,322),(250,300),(266,320),(259,349),(212,402),(192,405)]
def note(q,l):
    """grey banknotes become red ones; the hand stays as it is"""
    k=np.clip((l-30)/200,0,1)**1.35; n=np.array([112,18,34],np.float32)*(1-k)+np.array([236,162,160],np.float32)*k; return n,np.clip((30-(q[...,0]-q[...,2]))/14,0,1)
def smudge(q,l):
    """the three little faces on the front note become one quiet pattern"""
    b=cv2.GaussianBlur(q,(0,0),11); return b*.93,np.ones(q.shape[:2],np.float32)
BEI=at([(0,372),(25,290),(58,212),(128,203),(143,140),(188,88),(290,88),(342,118),(402,148),(442,200),(478,250),(480,470),(440,482),(420,462),(410,402),(370,382),(300,367),(260,352),(215,377),(190,332),(165,277),(130,292),(105,352),(82,402),(90,520),(60,522),(20,482),(5,432)],400,0,1.579)
def beihair(q,l): n,w=raven(q,l); return n,w*np.clip((140-l[...,0])/22,0,1)
NECK=at([(235,225),(285,190),(312,165),(326,200),(324,262),(300,290),(262,320),(240,300)],130,380,.836)
def warmskin(q,l): return l*.78*np.array([1.27,.95,.78],np.float32),np.clip((q[...,2]-q[...,0]+34)/26,0,1)
PONY=at([(95,280),(115,320),(95,390),(60,420),(40,460),(8,458),(13,390),(48,330),(80,293)],40,80,.615)
YUHEAD=at([(55,160),(60,110),(90,60),(150,25),(230,20),(290,40),(318,100),(300,95),(265,60),(240,90),(225,130),(205,180),(190,200),(165,205),(150,197),(120,195),(100,220),(105,260),(92,285),(70,230)],40,80,.615)
def yuhair(q,l): n,w=raven(q,l); return n,w*np.clip((112-l[...,0])/20,0,1)
SHEN6=at([(24,330),(28,240),(53,150),(108,78),(178,38),(250,22),(312,38),(352,98),(383,200),(391,320),(391,440),(340,462),(322,412),(336,330),(336,230),(326,150),(300,102),(262,87),(202,122),(152,192),(117,242),(96,282),(100,362),(120,412),(142,462),(80,462),(38,402)],0,0,.558)
SIGN=[(96,248),(192,280),(185,331),(82,303)]
def plainsign(q,l): b=cv2.GaussianBlur(q,(0,0),9); return b*0+np.array([168,16,26],np.float32)*(.85+.15*(cv2.GaussianBlur(l,(0,0),12)[...,None]/90).clip(.6,1.3)),np.ones(q.shape[:2],np.float32)
def nohand(L):
    """a pink patch behind the pole at the edge of the picture (it looked like a hand) becomes the dark of the seat behind it"""
    R=[]
    for a in L: q=a.astype(np.float32); m=np.clip((q[...,0]-q[...,2]-10)/12,0,1); m[:,:680]=0; m[:570]=0; m[860:]=0; m=cv2.dilate(m,np.ones((9,5),np.uint8)); m[:,:682]=0; R.append(mix(q,q.mean(-1,keepdims=True)*.38+np.array([22,21,24],np.float32),soft(m,1.6)))
    return R
SHENTOP=[(180,330),(230,200),(310,110),(400,58),(500,46),(580,78),(620,160),(600,190),(560,168),(520,148),(470,144),(420,160),(350,208),(290,286),(240,356)]
def shentop(q,l): n=(l*.52+6)*np.array([1.0,.97,.99],np.float32); return n,np.clip((q[...,0]-q[...,2]-6)/8,0,1)*np.clip((150-l[...,0])/20,0,1)
PONY2=at([(50,90),(75,64),(110,64),(120,90),(107,130),(102,200),(97,280),(62,350),(50,390),(37,380),(35,280),(39,180)],60,150,.708)
YUHEAD2=at([(108,66),(150,44),(190,37),(240,49),(276,80),(286,120),(270,108),(240,80),(215,80),(190,100),(170,130),(160,170),(150,195),(135,195),(110,200),(105,130)],60,150,.708)
MIRROR=[(196,176),(312,176),(312,300),(306,352),(262,392),(215,440),(150,440),(150,385),(178,330),(196,300)]
def nomirror(q,l):
    """his own faint reflection in the window looked like a stranger: it becomes a soft dark blur"""
    b=cv2.GaussianBlur(q,(0,0),sigmaX=42,sigmaY=6); return b*.96,np.ones(q.shape[:2],np.float32)*.93
def redsign(L):
    """the yellow letters on the red sign disappear"""
    R=[]
    for a in L: q=a[225:300,590:704].astype(np.float32); m=np.clip((q[...,0]-q[...,2]-70)/40,0,1)*np.clip((q[...,1]-26)/20,0,1); a=a.copy(); a[225:300,590:704]=mix(q,np.zeros_like(q)+np.array([208,14,12],np.float32),soft(cv2.dilate(m,np.ones((5,5),np.uint8)),1.4)); R.append(a)
    return R
PAPER=[(24,258),(84,286),(66,374),(4,344)]
def nopaper(q,l): c=q[296:350,92:114].mean((0,1)); return np.zeros_like(q)+c+cv2.GaussianBlur(np.random.default_rng(3).normal(0,4,l.shape[:2]).astype(np.float32),(0,0),.8)[...,None],np.ones(q.shape[:2],np.float32)
GRADE={"gu_price":chain(tracked([OVAL],smudge,3.0,FAN),tracked([FAN],note,1.6)),"listen6":tracked([BEI],beihair,2.4),"gu_cards":tracked([NECK],warmskin,5.0,[(330,560),(520,560),(530,900),(260,900)]),
"yu_told":chain(nohand,tracked([SIGN],plainsign,1.2,[(20,190),(260,190),(260,380),(20,380)])),"yu_call":chain(tracked([PONY],yuhair,2.0),tracked([YUHEAD],yuhair,2.2)),"shen_still":chain(tracked([SHEN6],shenhair,2.4),tracked([SHENTOP],shentop,3.0)),
"yu_name":chain(tracked([PONY2],yuhair,2.0),tracked([YUHEAD2],yuhair,2.2)),"gu_obey":tracked([MIRROR],nomirror,7.0,[(330,60),(480,60),(560,600),(180,600)]),"shen_sit":redsign,"yu_name2":tracked([PAPER],nopaper,2.0,[(0,200),(130,200),(130,460),(0,460)])}
