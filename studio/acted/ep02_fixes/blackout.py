"""dark.py : episode 2's blackout. yu_watch.mp4 is cut in two; in the second half the lights fail. The torch dies just before the lights come back, and they stutter on over the cap."""
import sys,json,subprocess,numpy as np; W="/home/user/youtube_shorts/build/work/wan/"; sys.path.insert(0,W); from sr import rd
O="/home/user/youtube_shorts/lasttrain/assets/acted/ep02/"; N=json.load(open(W+"need.json"))
def wr(n,A):
    h,w=A.shape[1:3]; p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","24","-i","-","-an","-c:v","libx264","-preset","slow","-crf","13","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709",O+n+".mp4"],stdin=subprocess.PIPE); p.communicate(A.clip(0,255).astype(np.uint8).tobytes()); print(n,len(A))
def lights(A,L,tint=(.62,.78,1.0),floor=.045):
    """L: how much light is left in every frame (1 = as filmed). What remains in the dark is a weak cold glow from above"""
    B=A.astype(np.float32)/255; h=B.shape[1]; g=np.linspace(1.35,.45,h,dtype=np.float32)[None,:,None,None]; lin=B**2.2; gray=lin.mean(-1,keepdims=True); d=(lin*.45+gray*.55)*np.array(tint,np.float32)*g*floor
    L=np.asarray(L,np.float32)[:len(A)][:,None,None,None]; return ((lin*L+d*(1-L)).clip(0,1)**(1/2.2))*255
if __name__=="__main__":
    a,b=N["yu_watch"],N["yu_dark"]; Y=rd(W+"dark_src.mp4"); assert len(Y)>=a-2+b,(len(Y),a,b); wr("yu_watch",Y[:a]); D=Y[a-2:a-2+b]; wr("yu_dark",lights(D,([1,.25,.8,.06,.5,.0]+[0]*99)[:len(D)]))
    T=rd(W+"torch_src.mp4"); n=N["torch"]; L=np.ones(n,np.float32); q=n-2-12; L[q:q+6]=[.25,.9,.15,.6,.08,.3]; L[q+6:]=0; wr("torch",lights(T[:n],L,floor=.0))
    C=rd(W+"cap_src.mp4"); n=N["cap"]; L=np.ones(n,np.float32); L[:8]=[0,0,.7,.1,.9,.35,1,.8]; wr("cap",lights(C[:n],L))
