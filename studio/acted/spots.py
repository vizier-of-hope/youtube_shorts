"""spots.py IN OUT x0 y0 x1 y1 [k] : remove small dark specks from skin inside a box, leaving eyes, brows and lips alone"""
import sys,numpy as np; from PIL import Image,ImageFilter
I=Image.open(sys.argv[1]).convert("RGB"); x0,y0,x1,y1=map(int,sys.argv[3:7]); k=float(sys.argv[7]) if len(sys.argv)>7 else 9; c=I.crop((x0,y0,x1,y1)); a=np.asarray(c).astype(np.float32)
med=np.asarray(c.filter(ImageFilter.MedianFilter(13))).astype(np.float32); d=(med-a).mean(2); skin=(med[...,0]>80)&(med[...,0]-med[...,2]>14)
big=np.asarray(Image.fromarray(((med.mean(2)<62)*255).astype("uint8")).filter(ImageFilter.MaxFilter(15)))>0      # near eyes, brows, nostrils, hair
m=(d>k)&skin&~big; M=np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
o=a*(1-M)+(med+(a-np.asarray(c.filter(ImageFilter.GaussianBlur(2))).astype(np.float32))*.3)*M; I.paste(Image.fromarray(o.clip(0,255).astype("uint8")),(x0,y0)); I.save(sys.argv[2]); print("pixels changed",int(m.sum()))
