"""colour corrections of acted episode 12: NAME -> function on the list of frames; the tools are those of episodes 5 to 11"""
from e11_grade import *
W0="/tmp/claude-0/s/943993868521/scratchpad/wan/"
def push(name,z0=1.0,z1=1.09,cx=.5,cy=.78):
    """the start picture itself with a slow push in: filmed candles light themselves"""
    def go(L):
        s=cv2.imread(W0+f"start2/e12_{name}.png")[:,:,::-1].astype(np.float32); h,w=s.shape[:2]; R=[]; rng=np.random.default_rng(3)
        for i in range(len(L)): t=i/24; z=z0+(z1-z0)*i/(len(L)-1); M=np.float32([[z,0,(1-z)*cx*w],[0,z,(1-z)*cy*h]]); a=cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); R.append((a*(.94+.09*i/len(L))+rng.normal(0,1.5,(h,w,1))).clip(0,255).astype(np.uint8))
        return R
    return go
GRADE={"plates12":push("plates12")}
