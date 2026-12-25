"""ready.py [NAME..] : turn approved takes into clips of exactly the length the edit needs.
A take's first frames are still the softer start picture; full detail arrives at about frame 8, so that is where a clip begins (takes.json: NAME -> FILE or FILE:IN).
If that leaves it a few frames short, in-between frames are added at the stillest moments of the shot, where nobody can see them."""
import sys,subprocess,os,json; import numpy as np,cv2; from concurrent.futures import ThreadPoolExecutor
S="/home/user/youtube_shorts/build/work/"; sys.path.insert(0,S+"wan"); from sr import rd
O=f"/home/user/youtube_shorts/lasttrain/assets/acted/ep{int(open(S+"wan/EP").read()):02d}/"; os.makedirs(O,exist_ok=True); TAKES=json.load(open(S+"wan/takes.json")); NEED=json.load(open(S+"wan/need.json")); IN=8; CROP=json.load(open(S+'wan/crop.json')); cv2.setNumThreads(1)
def flow(a,b): return cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),cv2.cvtColor(b,cv2.COLOR_RGB2GRAY),None)
def between(a,b):
    h,w=a.shape[:2]; x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); f=flow(a,b); g=flow(b,a); W=lambda i,u: cv2.remap(i,x-u[...,0]*.5,y-u[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return ((W(a,f)+W(b,g))/2).clip(0,255).astype(np.uint8)
def disagree(a,b):
    """how far the middle picture seen from a and the one seen from b differ, at the worst spot: small where an added frame is safe"""
    h,w=a.shape[:2]; x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); f=flow(a,b); g=flow(b,a); W=lambda i,u: cv2.remap(i,x-u[...,0]*.5,y-u[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return float(np.percentile(cv2.blur(np.abs(W(a,f)-W(b,g)).mean(-1),(9,9)),99.7))
def go(n):
    f,_,i=TAKES[n].partition(":"); src=S+f"wan/out/{f}.mp4"
    if not os.path.exists(src): return f"{n:9s} MISSING {f}"
    A=rd(src); a0=int(i) if i else IN; A=A[a0:]; c=CROP.get(n); A=A[:,c[1]:c[1]+c[3],c[0]:c[0]+c[2]] if c else A; need=NEED[n]; k=need-len(A); at=[]
    m=A.astype(np.float32).mean((1,2,3)); ref=np.median(m[6:16]); A=list(A)
    for j in range(6 if n!='speaker' else 0): A[j]=(A[j].astype(np.float32)*np.clip(1+(ref/m[j]-1)*.8,1,1.12)).clip(0,255).astype(np.uint8)      # light still coming up
    if k>0:
        sm=[cv2.resize(x,(352,640),interpolation=cv2.INTER_AREA) for x in A]; cost=[disagree(sm[j],sm[j+1]) for j in range(len(A)-1)]; gap=max(3,int(len(A)/(k+1)*.6))
        for j in np.argsort(cost):
            if 0<j<len(A)-2 and all(abs(j-q)>=gap for q in at): at.append(int(j))
            if len(at)==k: break
        if len(at)<k: return f"{n:9s} TOO SHORT by {k-len(at)}"
        B=[]
        for j,x in enumerate(A):
            B.append(x)
            if j in at: B.append(between(x,A[j+1]))
        A=B
    A=np.stack(A[:need]); N,h,w,_=A.shape; json.dump([j+1+i for i,j in enumerate(sorted(at))],open(S+f'wan/ff/{n}.added','w'))
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-an","-c:v","libx264","-threads","1","-preset","slow","-crf","14","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709",O+n+".mp4"],stdin=subprocess.PIPE); p.communicate(A.tobytes())
    return f"{n:9s} {N} frames, from {a0}, added {len(at)} at {sorted(at)} worst {max([cost[j] for j in at] or [0]):.1f}, {os.path.getsize(O+n+'.mp4')/1e6:.1f} MB"
if __name__=="__main__":
    with ThreadPoolExecutor(2) as ex: print("\n".join(ex.map(go,sys.argv[1:] or list(TAKES))))
