"""e11_fix.py : after the first rehearsals: no moustache shadow on Gu Yan under the lamp, no sign behind Jiang Yu; start2_before -> start2"""
import sys; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
rd=lambda n: cv2.imread(W+f"start2_before/e11_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"start2/e11_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
def lift(a,P,col,k,lo,s=2.5):
    """raise only the dark part of an area toward one colour"""
    l=a.mean(-1,keepdims=True); m=poly(a,[P],s)*soft(np.clip((lo-l[...,0])/40,0,1),1.2)*k; return a*(1-m)+np.array(col,np.float32)*m
def grad(a,x0,y0,x1,y1,s=6):
    """an area drawn anew as the smooth blend of its own four edges"""
    b=a.copy(); h,w=y1-y0,x1-x0; g=cv2.GaussianBlur(a,(0,0),3); u=np.linspace(0,1,w)[None,:,None]; v=np.linspace(0,1,h)[:,None,None]
    T,B,L,Q=g[y0,x0:x1][None],g[y1-1,x0:x1][None],g[y0:y1,x0][:,None],g[y0:y1,x1-1][:,None]; b[y0:y1,x0:x1]=((1-v)*T+v*B+(1-u)*L+u*Q)-((1-u)*(1-v)*T[:,:1]+u*(1-v)*T[:,-1:]+(1-u)*v*B[:,:1]+u*v*B[:,-1:])
    b[y0:y1,x0:x1]+=R.normal(0,1.5,(h,w,1)); m=np.zeros(a.shape[:2],np.float32); m[y0:y1,x0:x1]=1; return a*(1-soft(m,s))+b*soft(m,s)
if __name__=="__main__":
    a=rd("gu_state")
    a=lift(a,[(334,534),(348,530),(372,536),(396,530),(426,534),(430,556),(408,552),(384,552),(362,552),(338,560)],(168,104,86),.85,125)     # upper lip and corners
    a=lift(a,[(350,508),(404,506),(406,532),(384,538),(368,538),(350,532)],(150,96,76),.6,110)                                                    # under the nose
    a=lift(a,[(330,566),(440,560),(430,600),(390,612),(345,602)],(140,86,64),.7,100,5)                                                             # under the lower lip
    wr("gu_state",a); b=plain(rd("yu_reverse"),[(48,112),(152,112),(150,196),(105,204),(48,184)],3); wr("yu_reverse",b)
