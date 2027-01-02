"""e16_grade.py : colour and camera work of acted episode 16"""
from e15_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.cvtColor(cv2.imread(f"/tmp/claude-0/s/943993868521/scratchpad/wan/start2/e16_{n}.png"),cv2.COLOR_BGR2RGB).astype(np.float32)
def broken(i,n,a):
    """the last lamp of the wrecked desk stutters and dies"""
    t=i/max(1,n-1); f=1-.42*(np.sin(i*2.1)*np.sin(i*.73)>.45); k=1/(1+np.exp((t-.78)/.02)); return a*(f*(.30+.70*k))
def short(i,n,a): return a*(1+.55*(np.sin(i*1.9)*np.sin(i*.61)>.62)-.12*(np.sin(i*.8)>.4))
def pressed(i,n,a):
    """the light in the cabin sinks while the switch is held"""
    t=i/max(1,n-1); return a*(1-.45/(1+np.exp(-(t-.5)/.03)))
def window(i,n,a):
    """only the tunnel is lit: the frame of the front window and the desk below stay dark"""
    h,w=a.shape[:2]; m=np.zeros((h,w),np.float32); x0,y0,x1,y1=int(.03*w),int(.18*h),int(1.2*w),int(.845*h); cv2.rectangle(m,(x0+70,y0),(x1,y1),1,-1); cv2.rectangle(m,(x0,y0+70),(x1,y1-70),1,-1)
    for y in (y0+70,y1-70): cv2.circle(m,(x0+70,y),70,1,-1)
    m=cv2.GaussianBlur(m,(0,0),7)[...,None]; l=a.mean(-1,keepdims=True); return a*m+l*np.array([.12,.14,.18],np.float32)*(1-m)
GRADE={"tunnel16":lambda A: [window(i,len(A),x.astype(np.float32)).clip(0,255).astype(np.uint8) for i,x in enumerate(A)],"panel16":move("panel16",slow(1.04,1.38,.56,.55),broken),"button16":move("button16",slow(1.05,1.3,.53,.52),short),"papers16":move("papers16",slow(1.03,1.22,.55,.45)),"switch16":move("switch16",slow(1.04,1.3,.55,.45),pressed),"radio16":move("radio16",slow(1.03,1.24,.52,.45,.012))}
CUT={"qin_ill":(43,52)}   # frames of the take that are left out because the face creases; the pictures on both sides match
