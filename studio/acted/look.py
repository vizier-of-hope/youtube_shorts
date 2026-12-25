"""look.py NAME:F1,F2.. : chosen frames of finished clips side by side, as large as fits"""
import sys,os; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; from PIL import Image,ImageDraw
W="/home/user/youtube_shorts/build/work/wan/"; T=[]
for a in sys.argv[1:]:
    n,fs=a.split(":"); p=W+f"out/{n}.mp4"
    if not os.path.exists(p): continue
    A=rd(p); T+=[(n,int(f),A[min(int(f),len(A)-1)]) for f in fs.split(",")]
r=1 if len(T)<=4 else 2; c=-(-len(T)//r); w=min(704,2480//c); h=round(w*1280/704); S=Image.new("RGB",(c*w,r*h)); d=ImageDraw.Draw(S)
for i,(n,f,x) in enumerate(T): S.paste(Image.fromarray(x).resize((w,h),Image.LANCZOS),(i%c*w,i//c*h)); d.text((i%c*w+6,i//c*h+6),f"{n} {f}",fill="yellow",stroke_width=2,stroke_fill="black")
S.save(W+"x1.jpg",quality=92)
