"""e15_grade.py : colour and camera work of acted episode 15"""
from e13_grade import *
import e13_grade as G13
G13.pic=lambda n: cv2.cvtColor(cv2.imread(f"/tmp/claude-0/s/943993868521/scratchpad/wan/start2/e15_{n}.png"),cv2.COLOR_BGR2RGB).astype(np.float32)
def lightsout(i,n,a):
    """two flickers, then the lamps die from the far end to the front"""
    t=i/max(1,n-1); f=1-.55*np.exp(-((t-.10)/.022)**2)-.7*np.exp(-((t-.2)/.022)**2); H,W=a.shape[:2]
    Y,X=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(X-512*W/704,Y-652*H/1280)/(W/704); R=30*(1200/30)**np.clip((t-.3)/.55,0,1) if t>.3 else 0
    d=1/(1+np.exp(-(R-r)/(18+.12*r)))[...,None]; cold=a.mean(-1,keepdims=True)*np.array([.075,.095,.13],np.float32)+a*.03
    return (a*(1-d)+cold*d)*f
GRADE={"lights15":move("lights15",slow(1.02,1.1,.6,.495),lightsout),"lipstick15":move("lipstick15",slow(1.05,1.34,.63,.60))}
