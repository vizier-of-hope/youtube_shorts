"""e6_retouch.py : start pictures of acted episode 6: hand drawn hair outlines, objects painted out; still_orig -> still"""
import cv2,numpy as np
W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; R=np.random.default_rng(5)
rd=lambda n: cv2.imread(W+f"still_orig/e6_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e6_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
soft=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
def poly(a,P,s=2.2):
    m=np.zeros(a.shape[:2],np.uint8); [cv2.fillPoly(m,[np.array(p,np.int32)],1) for p in P]; return soft(m,s)
def black(a,P,lim=115):
    l=a.mean(-1,keepdims=True); n=np.minimum(l,l*.62+7)*np.array([.99,.97,1.03],np.float32); w=np.clip((a[...,0]-a[...,2]-2)/6,0,1)*np.clip((lim-l[...,0])/20,0,1); m=poly(a,P)*soft(w,1.2); return a*(1-m)+n*m
def brown(a,P):
    l=a.mean(-1,keepdims=True); n=(l*1.12+11)*np.array([1.36,.94,.68],np.float32); w=np.clip((105-l[...,0])/25,0,1); m=poly(a,P)*soft(w,1.2)*.9; return a*(1-m)+n*m
def smear(a,box,s,k=1.0):
    x0,y0,x1,y1=box; m=np.zeros(a.shape[:2],np.float32); m[y0:y1,x0:x1]=1; m=soft(m,4); b=cv2.GaussianBlur(a,(0,0),s); b=b+cv2.GaussianBlur(R.normal(0,3,a.shape[:2]).astype(np.float32),(0,0),.8)[...,None]; return a*(1-m*k)+b*m*k
def lamp(a,box):
    x0,y0,x1,y1=box; q=a[y0:y1,x0:x1]; m=soft(cv2.dilate(((q[...,0]-q[...,2])>16).astype(np.uint8),np.ones((9,9),np.uint8)),3); g=np.median(q.reshape(-1,3),0); a=a.copy(); a[y0:y1,x0:x1]=q*(1-m)+(g+R.normal(0,2,q.shape[:2])[...,None])*m; return a
a=rd("listen6"); q=a.copy(); b=((a[...,2]-a[...,0]>34)&(a[...,2]>70)).astype(np.uint8); b[530:]=0; b[:,470:]=0; b[380:,:300]=0; b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); cv2.ellipse(b,(105,320),(38,30),0,0,360,1,-1); cv2.ellipse(b,(185,315),(40,30),0,0,360,1,-1); cv2.ellipse(b,(382,498),(46,18),0,0,360,1,-1); b=cv2.dilate(b,np.ones((13,13),np.uint8))
f=cv2.inpaint(a.astype(np.uint8),b,11,cv2.INPAINT_TELEA).astype(np.float32); f=cv2.GaussianBlur(f,(0,0),4)+cv2.GaussianBlur(R.normal(0,3,a.shape[:2]).astype(np.float32),(0,0),.8)[...,None]; m=soft(b,2); a=a*(1-m)+f*m
a=brown(a,[[(82,560),(85,500),(105,450),(150,415),(205,402),(260,412),(305,450),(328,500),(332,560),(325,620),(300,628),(285,590),(275,540),(250,505),(215,490),(170,490),(125,500),(100,530),(96,600),(100,625),(88,600)],[(88,625),(110,660),(125,700),(105,760),(76,820),(88,880),(92,960),(78,1030),(48,1025),(24,960),(33,880),(50,820),(40,760),(60,690)],[(300,625),(325,610),(345,660),(352,740),(358,830),(362,950),(362,1060),(350,1140),(325,1120),(300,1080),(280,1040),(300,960),(322,900),(310,850),(290,760),(285,680)]]); wr("listen6",a)
a=rd("yu_told"); m=np.zeros(a.shape[:2],np.uint8); s=((a[...,0]-a[...,2])>22).astype(np.uint8); m[555:640,606:637]=s[555:640,606:637]; m=cv2.dilate(m,np.ones((9,9),np.uint8)); m[:,637:]=0; f=a.copy(); f[545:645,606:637]=a[545:645,575:606]; w=soft(m,1.5); w[:,637:]=0; a=a*(1-w)+f*w
top=a[500:548,684:704].mean((0,1)); c=a.copy(); c[548:676,681:704]=top*np.linspace(1,.86,128)[:,None,None]+cv2.GaussianBlur(R.normal(0,5,(128,23)).astype(np.float32),(0,0),.8)[...,None]; w=np.zeros(a.shape[:2],np.float32); w[554:672,683:704]=1; w=soft(w,2.0); w[:,:680]=0; a=a*(1-w)+c*w; wr("yu_told",a)
wr("shen_sit",smear(rd("shen_sit"),(596,246,704,306),10)); a=smear(rd("yu_money"),(622,40,698,172),13); a=lamp(a,(190,295,250,350)); wr("yu_money",black(a,[[(256,340),(275,290),(300,262),(340,240),(380,262),(420,300),(442,340),(444,400),(430,400),(415,350),(390,315),(355,302),(320,312),(290,342),(275,390),(260,405)]]))
wr("gu_obey",lamp(rd("gu_obey"),(120,265,232,340)))
wr("yu_name",black(rd("yu_name"),[[(225,250),(280,228),(340,230),(390,255),(400,285),(370,277),(332,300),(312,340),(292,400),(285,450),(268,440),(250,438),(215,438),(203,470),(235,540),(228,580),(192,600),(147,640),(122,705),(103,650),(103,550),(112,400),(122,320),(148,268),(190,252)]]))
wr("yu_call",black(rd("yu_call"),[[(330,148),(430,143),(500,168),(542,220),(550,290),(535,275),(510,225),(470,185),(432,200),(422,265),(407,315),(387,355),(372,400),(352,470),(330,510),(300,440),(270,418),(230,416),(210,450),(223,510),(255,560),(242,600),(202,660),(152,720),(100,800),(48,860),(45,740),(98,650),(178,560),(173,520),(128,440),(120,360),(133,280),(168,218),(230,172)]]))
L=[cv2.resize(cv2.imread(W+f"still/e6_{n}.png"),(400,727),interpolation=cv2.INTER_AREA) for n in ("listen6","yu_told","shen_sit","yu_money","gu_obey","yu_name","yu_call")]; cv2.imwrite(W+"x7.jpg",np.hstack(L),[1,91])
