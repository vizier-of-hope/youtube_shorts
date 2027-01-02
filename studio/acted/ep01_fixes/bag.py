"""bag.py : the pale blue tote in the nod picture becomes black leather, like the bag in the shot before"""
import numpy as np; from PIL import Image,ImageDraw,ImageFilter
S="/home/user/youtube_shorts/build/work/wan/"; I=Image.open(S+"start2_before/nod.png").convert("RGB"); w,h=I.size; a=np.asarray(I).astype(np.float32); r,g,b=a[...,0],a[...,1],a[...,2]; Y=a@np.array([.3,.59,.11],np.float32)
yy,xx=np.mgrid[:h,:w]; box=(xx>w*.44)&(yy>h*.72); pole=(xx>w*.868)&(yy<h*.815); box&=~pole; m=box&(b-r>9)&(Y>52); near=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(13)))>0; m|=near&box&(b-r>5)
M=Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MedianFilter(5)); M=np.asarray(M.filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32)[...,None]/255
t=np.clip(Y/165,0,1.3)[...,None]; dark=(12+52*t**2.2)*np.array([1.0,.98,1.0],np.float32); o=a*(1-M)+dark*M; O=Image.fromarray(o.clip(0,255).astype("uint8")); O.save(S+"start2/nod.png")
c=(int(w*.05),int(h*.66),w,h); A,B=I.crop(c),O.crop(c); P=Image.new("RGB",(A.width*2,A.height)); P.paste(A,(0,0)); P.paste(B,(A.width,0)); P.save(S+"x1.jpg",quality=92)
