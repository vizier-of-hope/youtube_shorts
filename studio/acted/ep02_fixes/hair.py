"""e2_hair.py : rough paint-over before the face painter goes over it again: Jiang Yu's fringe -> open forehead, the taxi driver's beard -> skin"""
import cv2,numpy as np,json; S="/home/user/youtube_shorts/build/work/"; rng=np.random.default_rng(3)
def fill(A,pts,col,b,a=1.):
    m=np.zeros(A.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); m=cv2.GaussianBlur(m,(0,0),b).astype(np.float32)[...,None]/255*a; return A*(1-m)+(col+rng.normal(0,2,A.shape[:2])[...,None])*m
A=cv2.imread(S+"t2/gen/v3_yu_end.png").astype(np.float32); sk=np.median(A[312:335,415:440].reshape(-1,3),0); yy,xx=np.mgrid[:A.shape[0],:A.shape[1]].astype(np.float32); sh=1.04-.22*np.clip(np.hypot((xx-425)/150,(yy-270)/105),0,1)**2; col=sk*sh[...,None]
hair=np.median(A[150:175,330:350].reshape(-1,3),0); A=fill(A,[(262,330),(270,240),(310,190),(420,166),(510,182),(562,240),(572,330),(552,330),(540,262),(500,214),(420,198),(340,214),(300,262),(284,330)],hair*.8,5)
A=fill(A,[(284,322),(294,256),(332,212),(420,194),(502,210),(545,258),(556,322),(538,306),(520,272),(440,272),(425,284),(410,284),(370,276),(306,280),(296,310)],col,4); cv2.imwrite(S+"wan/still/yu_end_p.png",A.clip(0,255).astype(np.uint8))
Z=cv2.imread(S+"t2/gen/v3_zhou_read.png").astype(np.float32); sk=np.median(Z[395:410,318:332].reshape(-1,3),0); c2=np.median(Z[488:498,320:345].reshape(-1,3),0)
Z=fill(Z,[(298,448),(306,428),(330,412),(352,402),(376,404),(400,402),(424,412),(444,430),(450,448),(436,444),(412,432),(396,428),(376,433),(356,428),(338,436),(316,444)],sk*.93,3.5,.92)
Z=fill(Z,[(352,468),(398,468),(394,488),(356,488)],c2,5,.9); Z=fill(Z,[(292,500),(330,505),(376,508),(420,505),(458,498),(450,530),(420,546),(376,550),(330,546),(302,530)],c2*np.array([.92,.94,.96]),6,.92); cv2.imwrite(S+"wan/still/zhou_read_p.png",Z.clip(0,255).astype(np.uint8))
cv2.imwrite(S+"wan/x1.jpg",np.hstack([cv2.resize(A[80:640,180:640].clip(0,255).astype(np.uint8),(740,900)),cv2.resize(Z[80:640,160:620].clip(0,255).astype(np.uint8),(740,900))]))
D=dict(yu_end=[["yu",.60,.32,.68,"terrified, wide eyes, lips closed, hair combed back into a ponytail, bare open forehead without fringe",.50]],zhou_read=[["zhou",.53,.27,.74,"narrowed eyes, worried, smooth clean-shaven upper lip and chin, no beard, no moustache, lips closed",.36]])
for i,(n,f) in enumerate(D.items()): json.dump(dict(p="x",init=S+f"wan/still/{n}_p.png",w=704,h=1280,strength=0,seed=5,prio=.9+i*.01,faces=f),open(S+f"t2/q/v3_{n}.json","w"))
