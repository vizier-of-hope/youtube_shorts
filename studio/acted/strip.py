"""strip.py OUT N NAME.. : N evenly spaced frames of each take, one row per take"""
import sys,os,subprocess; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; from PIL import Image,ImageDraw
W="/home/user/youtube_shorts/build/work/wan/"; N=int(sys.argv[2]); L=[n for n in sys.argv[3:] if os.path.exists(W+f"out/{n}.mp4")]; w=min(480,2700//N); S=None
for r,n in enumerate(L):
    A=rd(W+f"out/{n}.mp4"); h=round(w*A.shape[1]/A.shape[2]); S=S or Image.new("RGB",(N*w,h*len(L))); d=ImageDraw.Draw(S)
    for i in range(N): f=round(i*(len(A)-1)/(N-1)); S.paste(Image.fromarray(A[f]).resize((w,h),Image.LANCZOS),(i*w,r*h)); d.text((i*w+5,r*h+5),f"{n} {f}",fill="yellow",stroke_width=2,stroke_fill="black")
S.save(W+sys.argv[1],quality=90)
