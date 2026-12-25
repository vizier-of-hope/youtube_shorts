"""grid.py TAKE.. : first/last frame of each take with the 16 px cell grid (numbers every 4 cells), to read off face windows"""
import sys; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from sr import rd; from PIL import Image,ImageDraw; W="/home/user/youtube_shorts/build/work/wan/"
L=sys.argv[1:]; c=6; w,h=396,720; k=w/44; S=Image.new("RGB",(c*w,-(-len(L)*2//c)*h)); d=ImageDraw.Draw(S)
for i,n in enumerate(L):
    A=rd(W+f"out/{n}.mp4")
    for j,f in enumerate((10,len(A)-2)):
        q=i*2+j; X,Y=q%c*w,q//c*h; S.paste(Image.fromarray(A[f]).resize((w,h),Image.LANCZOS),(X,Y))
        for v in range(0,44,4): d.line((X+v*k,Y,X+v*k,Y+h),fill=(0,255,120) if v%8==0 else (90,90,90)); d.text((X+v*k+1,Y+1),str(v),fill="yellow")
        for v in range(0,80,4): d.line((X,Y+v*k,X+w,Y+v*k),fill=(0,255,120) if v%8==0 else (90,90,90)); d.text((X+1,Y+v*k+1),str(v),fill="yellow")
        d.text((X+60,Y+12),n,fill="white",stroke_width=2,stroke_fill="black")
S.save(W+"x1.jpg",quality=88); print(S.size)
