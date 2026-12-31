"""colour corrections and camera moves of acted episode 14; the tools are those of episodes 5 to 13"""
from e13_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.imread(W0+f"start2/e14_{n}.png")[:,:,::-1].astype(np.float32)
def fadeout(i,n,a): return a*(.95-.55*np.clip((i-n*.55)/(n*.45),0,1))
def flick(i,n,a): return a*(1-.38*max(0,np.sin(i*.9))*(np.sin(i*.31)>.55)+.04*np.sin(i*.5))
def lockcam(i,n):
    k=i-14; dx,dy=shake(max(k,0),.012,4) if k>=0 else (0,0); z=1.25+.35*i/(n-1); return z,.5+dx,.545+dy,0
def turnlock(name="lock14"):
    """the lock snaps shut after half a second: a jolt and flickering light while the camera moves in"""
    def go(L):
        s=G13.pic(name); h,w=s.shape[:2]; R=[]; n=len(L); rng=np.random.default_rng(5)
        for i in range(n):
            z,cx,cy,_=lockcam(i,n); M=np.float32([[z,0,w/2-cx*w*z],[0,z,h/2-cy*h*z]]); R.append((flick(i,n,cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101))+rng.normal(0,1.5,(h,w,1))).clip(0,255).astype(np.uint8))
        return R
    return go
GRADE={"bei_still14":blackhair((335,300,240,175),(375,500,125,140),.7),"yu_dead14":blackhair((410,350,320,360),(395,570,222,320),.72),"key14":move("key14",slow(1.15,1.45,.62,.62),fadeout),"lock14":turnlock(),"shen_hands14":move("shen_hands14",slow(1.05,1.18,.55,.6))}
