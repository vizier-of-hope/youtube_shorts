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
GRADE={"panel16":move("panel16",slow(1.04,1.38,.56,.55),broken),"button16":move("button16",slow(1.05,1.3,.53,.52),short),"papers16":move("papers16",slow(1.03,1.22,.55,.45)),"switch16":move("switch16",slow(1.04,1.3,.55,.45),pressed),"radio16":move("radio16",slow(1.03,1.24,.52,.45,.012))}
