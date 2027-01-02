"""ready_l.py [NAME..] : acted episode of the last train: finished takes -> clips of exactly the length the edit needs.
A clip begins at frame 8 of its take, where the full detail has arrived. A few missing frames are added at the stillest moments; more than that is slowed down evenly.
wan/e12_takes.json: NAME -> TAKE or TAKE:FIRST:LAST ; GRADE: colour corrections per shot"""
import sys,subprocess,os,json; import numpy as np,cv2; from concurrent.futures import ThreadPoolExecutor
S="/tmp/claude-0/s/943993868521/scratchpad/"; sys.path[:0]=[S+"wan"]; from sr import rd; from e12_film import NEED; from e12_grade import GRADE
O="/home/user/youtube_shorts/lasttrain/assets/acted/ep12/"; os.makedirs(O,exist_ok=True); TAKES=json.load(open(S+"wan/e12_takes.json")); IN=8; RAW={'yu_proud':300}; cv2.setNumThreads(1)
def flow(a,b): return cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),cv2.cvtColor(b,cv2.COLOR_RGB2GRAY),None)
def at_time(A,s):
    """the picture at the broken frame number s, for an even slow-down"""
    s=float(s); i=min(int(s),len(A)-2); t=s-i
    if t<.02: return A[i]
    if t>.98: return A[i+1]
    a,b=A[i],A[i+1]; h,w=a.shape[:2]; x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); f=flow(a,b); g=flow(b,a); W=lambda i,u,k: cv2.remap(i,x-u[...,0]*k,y-u[...,1]*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return (W(a,f,t)*(1-t)+W(b,g,1-t)*t).clip(0,255).astype(np.uint8)
def between(a,b):
    h,w=a.shape[:2]; x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); f=flow(a,b); g=flow(b,a); W=lambda i,u: cv2.remap(i,x-u[...,0]*.5,y-u[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return ((W(a,f)+W(b,g))/2).clip(0,255).astype(np.uint8)
def disagree(a,b):
    """how far the middle picture seen from a and the one seen from b differ, at the worst spot: small where an added frame is safe"""
    h,w=a.shape[:2]; x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); f=flow(a,b); g=flow(b,a); W=lambda i,u: cv2.remap(i,x-u[...,0]*.5,y-u[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return float(np.percentile(cv2.blur(np.abs(W(a,f)-W(b,g)).mean(-1),(9,9)),99.7))
def go(n):
    f,i,e=(TAKES[n].split(":")+["",""])[:3]; src=S+f"wan/out/{f}.mp4"
    if not os.path.exists(src): return f"{n:10s} MISSING {f}"
    A=rd(src); a0=int(i) if i else IN; A=A[a0:int(e) if e else None]; need=NEED[n]; m=A.astype(np.float32).mean((1,2,3)); ref=np.median(m[6:16]); A=list(A)
    for j in range(6): A[j]=(A[j].astype(np.float32)*np.clip(1+(ref/m[j]-1)*.8,1,1.12)).clip(0,255).astype(np.uint8)      # light still coming up
    k=need-len(A); at=[]; slow=k>len(A)*.07
    if slow:
        T=np.linspace(0,len(A)-1,need); B=[at_time(A,s) for s in T]
        if n in RAW:                                # a fast view behind a pole tears when it is slowed down: here the filmed pictures as they are, up to x
            x=RAW[n]; w=np.clip((x+14-np.arange(A[0].shape[1],dtype=np.float32))/28,0,1)[None,:,None]; B=[(b*(1-w)+A[int(round(s))]*w).clip(0,255).astype(np.uint8) for b,s in zip(B,T)]
        A=B; k=0
    if k>0:
        sm=[cv2.resize(x,(352,640),interpolation=cv2.INTER_AREA) for x in A]; cost=[disagree(sm[j],sm[j+1]) for j in range(len(A)-1)]; gap=max(2,int(len(A)/(k+1)*.6))
        while True:
            at=[]
            for j in np.argsort(cost):
                if 0<j<len(A)-2 and all(abs(j-q)>=gap for q in at): at.append(int(j))
                if len(at)==k: break
            if len(at)==k or gap<=1: break
            gap-=1
        B=[]
        for j,x in enumerate(A):
            B.append(x)
            if j in at: B.append(between(x,A[j+1]))
        A=B
    A=A[:need]
    if n in GRADE: A=GRADE[n](A)
    A=np.stack(A); N,h,w,_=A.shape
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-an","-c:v","libx264","-threads","1","-preset","slow","-crf","14","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709",O+n+".mp4"],stdin=subprocess.PIPE); p.communicate(A.tobytes())
    return f"{n:10s} {N} of {need} frames{' SLOWED evenly' if slow else ''}, added {len(at)}, graded {n in GRADE}, {os.path.getsize(O+n+'.mp4')/1e6:.1f} MB"
if __name__=="__main__":
    with ThreadPoolExecutor(2) as ex: print("\n".join(ex.map(go,sys.argv[1:] or list(TAKES))))
