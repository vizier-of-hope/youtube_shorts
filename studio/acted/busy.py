"""busy.py OUT TAKE:x0,y0,x1,y1 .. : the 8 consecutive frames with the most movement inside a window (cells of 16 px), one row per take"""
import sys,numpy as np; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; from PIL import Image,ImageDraw; W="/home/user/youtube_shorts/build/work/wan/"; R=[]
for a in sys.argv[2:]:
    n,b=a.split(":"); x0,y0,x1,y1=[int(v)*16 for v in b.split(",")]; A=rd(W+f"out/{n}.mp4")[:,y0:y1,x0:x1]; g=A[8:,::4,::4].astype(np.float32).mean(-1); d=np.abs(np.diff(g,axis=0)).mean((1,2)); s=np.convolve(d,np.ones(7),"valid").argmax()+8; w=300; h=round(w*(y1-y0)/(x1-x0)); S=Image.new("RGB",(8*w,h)); D=ImageDraw.Draw(S)
    for i in range(8): S.paste(Image.fromarray(A[s+i]).resize((w,h),Image.LANCZOS),(i*w,0)); D.text((i*w+4,4),f"{n[3:]} {s+i}",fill="yellow",stroke_width=2,stroke_fill="black")
    R.append(S)
O=Image.new("RGB",(2400,sum(r.height for r in R))); y=0
for r in R: O.paste(r,(0,y)); y+=r.height
O.save(W+sys.argv[1],quality=90); print(O.size)
