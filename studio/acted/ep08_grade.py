"""colour corrections of acted episode 8: NAME -> function on the list of frames; the tools are those of episodes 5 to 7"""
from e7_grade import *
from e8_print import printed
def closer(x0,y0,x1):
    """a fixed, slightly tighter frame (x0..x1 wide): strangers at the edge of the picture stay outside"""
    def go(L):
        h,w=L[0].shape[:2]; k=w/(x1-x0); M=np.float32([[k,0,-x0*k],[0,k,-y0*k]]); return [cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE) for a in L]
    return go
def noglint(box,last):
    """a blue spark in black hair goes dark again"""
    x0,y0,x1,y1=box
    def go(L):
        R=[]
        for i,a in enumerate(L):
            if i<=last:
                a=a.copy(); q=a[y0:y1,x0:x1].astype(np.float32); m=(cv2.dilate(((q[...,2]-q[...,0])>9).astype(np.uint8),np.ones((5,5),np.uint8))>0); W=soft(np.pad(np.ones((y1-y0-12,x1-x0-12)),6),3); a[y0:y1,x0:x1]=mix(q,np.zeros_like(q)+np.array([13,11,11],np.float32),soft(m,1.5)*W)
            R.append(a)
        return R
    return go
def beiblack(q,l):
    """brown strands of hair become black; skin between them is far redder and stays"""
    d=cv2.GaussianBlur(q[...,0]-q[...,2],(0,0),1.2); return (l*.50+4)*np.array([.99,.98,1.03],np.float32),np.clip((d+4)/5,0,1)*np.clip((40-d)/12,0,1)*np.clip((190-l[...,0])/25,0,1)
def aisle(q,l):
    """two strangers behind the collar turn into the grey wall and the poles next to them, out of focus"""
    n=np.zeros_like(q)+np.array([128,128,142],np.float32); s=q[662:708,606:646].mean(0); s=cv2.GaussianBlur(cv2.resize(s[::-1][None],(70,1),interpolation=cv2.INTER_LINEAR),(9,1),2.5)[0]; h=q.shape[0]
    y=np.arange(h,dtype=np.float32)[:,None,None]; n[:,644:704]=s[:60][None]*(1.05-.35*np.clip((y-640)/120,0,1))
    return n,1-np.clip((q[...,0]-q[...,2]-70)/20,0,1)
def strictblack(q,l):
    """as beiblack, but the grey ceiling between the outer strands stays light"""
    n,w=beiblack(q,l); g=cv2.GaussianBlur(l[...,0],(0,0),3); return n,w*np.clip((104-g)/18,0,1)
MEN=[(646,645),(651,627),(664,617),(684,617),(692,634),(716,640),(716,800),(690,785),(646,742)]; LCD=[(31,204),(122,259),(114,322),(84,317),(17,286)]
CORE_M=[(122,300),(128,205),(188,118),(300,45),(400,30),(462,112),(540,60),(640,110),(690,200),(702,300),(560,332),(420,312),(340,302),(250,290)]; SIDE_M=[[(95,340),(122,296),(250,288),(255,335),(230,395),(192,470),(172,600),(140,520)],[(330,300),(420,310),(560,330),(702,298),(716,400),(690,540),(642,560),(612,470),(560,405),(470,372),(400,360),(350,350)]]
CORE_Y=[(188,305),(205,235),(250,178),(330,140),(400,120),(452,133),(512,190),(542,260),(552,325),(500,302),(450,292),(330,292),(260,292)]; SIDE_Y=[[(168,440),(174,312),(252,285),(330,288),(450,288),(552,318),(562,440),(545,505),(522,505),(516,400),(482,342),(300,342),(242,380),(226,505),(192,505)]]
def allhair(q,l): return (l*.50+4)*np.array([.99,.98,1.03],np.float32),np.clip((200-l[...,0])/25,0,1)
TAO=[[(563,247),(608,217),(612,287),(592,293)],[(683,161),(708,186),(708,220),(677,241)]]; YU=[(-14,19),(27,27),(45,54),(46,99),(43,146),(-14,124)]
def two(core,side,area,edge=beiblack,fe=3.5):
    """black hair in two zones: the crown completely, the fringe and the sides only where it is brown and not skin"""
    def go(L):
        T=tracked([core],allhair,7.0,area)(L); U=tracked(side,edge,fe,area)(L); return [np.minimum(a,b) for a,b in zip(T,U)]
    return go
def beigecoat(L,blue=.78):
    """the trench coat had turned pink: back to beige, skin and hair stay"""
    R=[]; h,w=L[0].shape[:2]; y=np.clip((np.arange(h,dtype=np.float32)-745)/40,0,1)[:,None]
    for a in L:
        q=a.astype(np.float32); b=cv2.GaussianBlur(q,(0,0),2.5); k=np.clip((b[...,0]-b[...,2]-6)/10,0,1)*np.clip((17-(b[...,1]-b[...,2]))/7,0,1)*np.clip((b.mean(-1)-38)/20,0,1)*y; R.append(mix(q,q*np.array([1.03,1.02,blue],np.float32),soft(k,2.5)))
    return R
def plainblue(q,l): n,_=flat((30,38,116))(q,l); b=cv2.GaussianBlur(q,(0,0),1.5); return n,np.clip((b[...,2]-b[...,0]-10)/12,0,1)
def neutraldark(q,l): return l*np.array([.98,.98,1.02],np.float32)*.9+1,np.clip((58-cv2.GaussianBlur(l[...,0],(0,0),2))/14,0,1)
PAPER=(214,199,164)
GRADE={"shen_nerves":chain(noglint((398,390,462,480),10),closer(64,16,704)),"tao_no8":tracked(TAO,flat((160,32,44)),2.4,[(545,60),(704,60),(704,420),(640,420),(545,300)]),"yu_fast":tracked([YU],flat((158,20,28)),4.5,[(0,0),(200,0),(200,200),(0,330)]),"bei_yes":two(CORE_Y,SIDE_Y,[(150,440),(165,330),(230,170),(330,120),(470,115),(570,190),(610,330),(600,470),(500,430),(250,430)]),"bei_met":chain(tracked([MEN],aisle,1.6,[(560,520),(704,520),(704,900),(560,900)]),tracked([LCD],flat((20,25,62)),1.8,[(0,120),(130,120),(130,560),(0,560)]),two(CORE_M,SIDE_M,[(95,340),(120,200),(200,90),(330,20),(560,20),(680,120),(704,260),(704,520),(600,470),(200,470)])),"tao_too":printed("tk_front.png",[(400,921),(526,1106),(392,1204),(266,1019)],fresh=PAPER),"bei_ticket":chain(two([(206,252),(268,216),(322,203),(392,228),(436,305),(415,358),(385,345),(345,322),(318,300),(285,292),(222,335)],[[(150,350),(175,260),(250,190),(350,182),(440,240),(505,305),(485,385),(455,425),(440,385),(372,345),(300,330),(238,380),(226,455),(180,440)]],[(150,440),(170,260),(250,180),(360,180),(500,300),(460,600),(240,600)],strictblack,2.0),printed("tk_front.png",[(326,634),(511,597),(542,739),(352,773)],fresh=PAPER)),"shen_who":beigecoat,"shen_count":lambda L: beigecoat(L,.89),"shen_wait":tracked([[(520,230),(556,190),(630,262),(602,312),(584,306),(545,250)]],plainblue,2.0,[(480,0),(704,0),(704,420),(630,420),(600,300),(540,215),(480,190)]),"yu_who8":tracked([[(262,760),(330,800),(420,815),(520,790),(600,660),(640,690),(600,860),(560,1000),(400,1279),(330,1000),(300,900)]],neutraldark,5.0,[(100,300),(600,300),(640,1100),(60,1100)])}
