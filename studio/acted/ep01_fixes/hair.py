"""hair.py : the older man's near-white hair in the window picture becomes salt-and-pepper grey, as in his cast picture"""
import numpy as np; from PIL import Image,ImageDraw,ImageFilter
S="/home/user/youtube_shorts/build/work/"; I=Image.open(S+"t2/gen/v2_window.png").convert("RGB"); a=np.asarray(I).astype(np.float32); w,h=I.size
P=[(452,412),(456,372),(478,346),(520,331),(580,327),(645,338),(698,360),(733,400),(749,460),(748,520),(726,578),(690,590),(668,560),(664,500),(640,466),(604,462),(590,500),(575,470),(560,440),(545,412),(510,392),(480,395)]
m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m); d.polygon(P,fill=255); d.polygon([(478,404),(500,388),(530,378),(560,374),(590,370),(576,392),(562,414),(556,432),(530,440),(480,430)],fill=0); poly=np.asarray(m.filter(ImageFilter.GaussianBlur(4))).astype(np.float32)/255
sat=a.max(-1)-a.min(-1); Y=a@np.array([.3,.59,.11],np.float32); g=np.clip((62-sat)/26,0,1)*np.clip((Y-70)/40,0,1); M=Image.fromarray((poly*g*255).astype("uint8")).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2)); M=np.asarray(M).astype(np.float32)[...,None]/255
base=np.asarray(I.filter(ImageFilter.GaussianBlur(3))).astype(np.float32); det=a-base; new=base*.56+det*1.35; o=a*(1-M)+new*M; O=Image.fromarray(o.clip(0,255).astype("uint8")); O.save(S+"wan/start2/window.png")
c=(400,280,768,700); V=Image.new("RGB",(1480,840)); V.paste(I.crop(c).resize((736,840),Image.LANCZOS),(0,0)); V.paste(O.crop(c).resize((736,840),Image.LANCZOS),(744,0)); V.save(S+"wan/x1.jpg",quality=92)
