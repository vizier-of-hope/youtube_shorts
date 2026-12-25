"""refl.py : take the head-shaped reflection behind the sleeping man's cap out of the window"""
import numpy as np; from PIL import Image,ImageDraw,ImageFilter
S="/home/user/youtube_shorts/build/work/wan/"; I=Image.open(S+"start2/doze.png").convert("RGB"); a=np.asarray(I).astype(np.float32); w,h=I.size
P=[(50,448),(100,440),(150,452),(163,474),(152,484),(143,497),(135,512),(128,528),(121,545),(115,562),(111,580),(110,592),(70,594),(56,560),(48,520),(46,480)]
m=Image.new("L",(w,h),0); ImageDraw.Draw(m).polygon(P,fill=255); M=np.asarray(m.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)[...,None]/255
row=np.asarray(I.filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[:,30:46].mean(1); rng=np.random.default_rng(3); f=np.repeat(row[:,None],w,1)*np.linspace(1,1.12,w)[None,:,None]+rng.normal(0,1.2,(h,w,1)); o=a*(1-M)+f*M; O=Image.fromarray(o.clip(0,255).astype("uint8")); O.save(S+"start2/doze.png"); O.crop((0,380,300,680)).resize((900,900),Image.LANCZOS).save(S+"x2.jpg",quality=92)
