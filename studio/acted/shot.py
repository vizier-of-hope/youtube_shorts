"""shot.py OUT NAME:FRAME[:x0,y0,x1,y1] .. : full-size frames (or parts of them) side by side"""
import sys; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; from PIL import Image; W="/home/user/youtube_shorts/build/work/wan/"; C={}; L=[]
for a in sys.argv[2:]:
    n,f,*b=a.split(":"); C[n]=C[n] if n in C else rd(W+f"out/{n}.mp4"); I=Image.fromarray(C[n][int(f)]); I=I.crop(tuple(map(int,b[0].split(",")))) if b else I; L.append(I)
h=max(i.height for i in L); S=Image.new("RGB",(sum(i.width+6 for i in L),h))
x=0
for i in L: S.paste(i,(x,0)); x+=i.width+6
S.save(W+sys.argv[1],quality=93); print(S.size)
