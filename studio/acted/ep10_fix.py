"""e10_fix.py : second look at four start pictures of acted episode 10 (after the faces): no pink signs, free forehead, plain monitors. start2_before -> start2"""
import sys,shutil,os; sys.path[:0]=["/tmp/claude-0/s/943993868521/scratchpad/wan"]
from e8_retouch import *
def rs(n):
    o=W+f"start2_before/e10_{n}.png"
    if not os.path.exists(o): shutil.copy(W+f"start2/e10_{n}.png",o)
    return cv2.imread(o)[:,:,::-1].astype(np.float32)
ws=lambda n,a: cv2.imwrite(W+f"start2/e10_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
box=lambda a,x0,y0,x1,y1,s=3: poly(a,[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],s)
def grain(a,s=2.5): return cv2.GaussianBlur(R.normal(0,s,a.shape[:2]).astype(np.float32),(0,0),.9)[...,None]
a=rs("yu_ahead"); l=(a@np.array([.3,.59,.11],np.float32))[...,None]; p=np.clip((a[...,0]-a[...,1]-8)/14,0,1); m=soft(cv2.dilate(p,np.ones((7,7))),2)*box(a,530,540,704,700); g=np.minimum(l*.42+16,78)*np.array([.98,.98,1.05],np.float32); a=a*(1-m)+(cv2.GaussianBlur(g,(0,0),3)*.6+g*.4)*m; ws("yu_ahead",a)
a=rs("yu_job"); scr=[[(0,150),(172,212),(116,508),(0,500)],[(266,252),(312,268),(300,283),(262,288)],[(0,628),(112,632),(70,925),(0,935)],[(208,628),(380,628),(372,700),(290,830),(290,860),(172,895)]]
M=poly(a,scr,.6); r=a[...,0]; pk=((r-a[...,1]>-25)&(r>70)).astype(np.uint8); pk=cv2.dilate(pk,np.ones((15,15),np.uint8)).astype(np.float32)[...,None]; ok=M*(1-pk)
fill=cv2.GaussianBlur(a*ok,(0,0),26)/(cv2.GaussianBlur(ok[...,0],(0,0),26)[...,None]+1e-3); m=soft((M*pk)[...,0],3)*M; a=a*(1-m)+(fill+grain(a))*m; ws("yu_job",a)
a=rs("yu_down"); b=cv2.GaussianBlur(cv2.medianBlur(a.clip(0,255).astype(np.uint8),5),(0,0),1).astype(np.float32); big=cv2.GaussianBlur(cv2.dilate(b,np.ones((9,9))),(0,0),7); m=poly(a,[[(392,165),(345,215),(312,270),(300,330),(345,345),(400,345),(455,340),(505,325),(492,270),(465,215),(420,165)]],14)*np.clip((a.mean(-1,keepdims=True)-55)/40,0,1); a=a*(1-m)+(big*.965+grain(a,3))*m
for P in ([(216,556),(250,556),(250,592),(216,592)],[(300,546),(330,546),(330,580),(300,580)],[(250,596),(286,596),(286,630),(250,630)]): a=plain(a,P,4)
ws("yu_down",a)
