"""e8_retouch.py : start pictures of acted episode 8: black hair, neutral light, blank tickets (the print is laid on after filming), no invented signs; still_orig -> still"""
import cv2,numpy as np
W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; R=np.random.default_rng(8)
rd=lambda n: cv2.imread(W+f"still_orig/e8_{n}.png")[:,:,::-1].astype(np.float32); wr=lambda n,a: cv2.imwrite(W+f"still/e8_{n}.png",a.clip(0,255).astype(np.uint8)[:,:,::-1])
soft=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
at=lambda P,x,y,k,ox=0,oy=0: [((a-ox)/k+x,(b-oy)/k+y) for a,b in P]
def poly(a,P,s=2.2): m=np.zeros(a.shape[:2],np.uint8); [cv2.fillPoly(m,[np.round(np.array(p,float)*8).astype(np.int32)],255,cv2.LINE_AA,3) for p in P]; return soft(m/255.,s)
def black(a,P,lim=115): l=a.mean(-1,keepdims=True); n=np.minimum(l,l*.62+7)*np.array([.99,.97,1.03],np.float32); w=np.clip((a[...,0]-a[...,2]-2)/6,0,1)*np.clip((lim-l[...,0])/20,0,1); m=poly(a,P)*soft(w,1.2); return a*(1-m)+n*m
def neutral(a): l=(a@np.array([.3,.59,.11],np.float32))[...,None]; r,g,b=[a[...,c] for c in range(3)]; m=soft(np.clip((np.minimum(r,b)-g-3)/9,0,1)*np.clip((22-(r-b))/10,0,1),2); return a*(1-m*.9)+l*np.array([.985,1.0,1.045],np.float32)*m*.9
def blank(a,P,col,s=.8):
    """a ticket without print: its own soft light, one paper colour, a little fibre"""
    m=poly(a,[P],.4)[...,0]; l=a.mean(-1); hi=np.percentile(l[m>.9],70); k=((l>hi-26)&(m>.9)).astype(np.float32); g=cv2.GaussianBlur(l*k,(0,0),24)/(cv2.GaussianBlur(k,(0,0),24)+1e-3)/hi; fib=cv2.GaussianBlur(R.normal(0,5,l.shape).astype(np.float32),(0,0),1.1)+cv2.GaussianBlur(R.normal(0,60,l.shape).astype(np.float32),(0,0),14)
    n=np.array(col,np.float32)*np.clip(g,.7,1.15)[...,None]+fib[...,None]; q=poly(a,[P],s); return a*(1-q)+n*q
def hair(a,lim=66): l=a.mean(-1,keepdims=True); d=a[...,0]-a[...,2]; w=np.clip((d-1)/5,0,1)*np.clip((27-d)/8,0,1)*np.clip((lim-l[...,0])/16,0,1); m=soft(w,1.4); m[820:]=0; return a*(1-m)+np.minimum(l,l*.72+5)*np.array([.99,.97,1.03],np.float32)*m
BEI=at([(55,255),(85,195),(125,145),(185,108),(250,86),(330,78),(405,98),(455,134),(495,195),(520,265),(526,350),(500,445),(470,462),(455,400),(430,330),(400,290),(350,310),(310,330),(270,320),(240,290),(200,310),(170,370),(150,390),(140,450),(130,480),(90,455),(62,375),(56,320)],100,60,1.1667)
def beihair(a): l=a.mean(-1,keepdims=True); n=(l*.40+5)*np.array([.99,.97,1.03],np.float32); s=a.max(-1)-a.min(-1); m=poly(a,[BEI],3)*soft(np.clip((34-s)/12,0,1)*np.clip((168-l[...,0])/20,0,1),1.0); return a*(1-m)+n*m
TB=at([(656,153),(957,96),(1000,320),(866,350),(858,338),(838,335),(780,336),(720,343),(696,356),(691,362)],280,540,1.6667,583)
TT=at([(1133,221),(1350,50),(1568,358),(1472,432),(1440,422),(1390,400),(1340,378),(1305,371),(1284,383),(1284,408),(1300,428),(1270,439)],240,880,1.75,1083)
TZ=[(219.6,749.6),(494.4,608),(630,764),(351.6,922.4)]
def nobox(a):
    """the red box on the pole disappears: the pole goes on, beside it the background of both sides"""
    b=a.copy(); y0,y1=486,552
    for y in range(y0,y1): b[y,128:153]=a[484-(y-y0)//3,128:153]; b[y,187:212]=a[484-(y-y0)//3,191:206].mean(0); b[y,153:187]=a[y-66,153:187]
    b[y0:y1,120:216]+=R.normal(0,1.5,(y1-y0,96,1)); y,x=np.mgrid[:a.shape[0],:a.shape[1]]; m=((x>128)&(x<211)&(y>=y0+2)&(y<=547.5-(x-139)*.44)).astype(np.float32); m=soft(m,2.0)*((y<=549-(x-139)*.44)[...,None]); return a*(1-m)+b*m
def plain(a,P,r=6): m=(poly(a,[P],.1)[...,0]>.2).astype(np.uint8); m=cv2.dilate(m,np.ones((r*2+1,)*2,np.uint8)); b=cv2.inpaint(a.clip(0,255).astype(np.uint8),m,5,cv2.INPAINT_TELEA).astype(np.float32); b=cv2.GaussianBlur(b,(0,0),9)+cv2.GaussianBlur(R.normal(0,3,a.shape[:2]).astype(np.float32),(0,0),.8)[...,None]; k=soft(m,2); return a*(1-k)+b*k
if __name__=="__main__":
    F=[(0,0),(704,0),(704,760),(0,760)]
    wr("bei_yes",beihair(neutral(rd("bei_yes")))); wr("bei_ticket",blank(neutral(rd("bei_ticket")),TB,(222,204,168))); wr("tao_too",blank(neutral(rd("tao_too")),TT,(224,207,170))); wr("gu_no8",nobox(rd("gu_no8")))
    wr("shen_wait",hair(plain(neutral(rd("shen_wait")),[(207,57),(298,122),(362,40),(330,0),(245,0)]))); wr("shen_who",hair(neutral(rd("shen_who")))); wr("yu_why8",neutral(rd("yu_why8"))); wr("bei_met",neutral(rd("bei_met"))); wr("tao_seventh",neutral(rd("tao_seventh"))); wr("shen_count",neutral(rd("shen_count"))); wr("shen_turn",neutral(rd("shen_turn")))
    a=neutral(rd("yu_fast")); a=hair(a); m=poly(a,[[(0,850),(52,850),(48,1000),(34,1060),(0,1060)]],3)*np.clip((a[...,2]-a[...,0]-6)/8,0,1)[...,None]; wr("yu_fast",a*(1-m)+a.mean(-1,keepdims=True)*m)
    a=rd("ticket8"); a=blank(a,[(219,749),(494.4,606),(633.5,767),(352.5,929)],(226,214,186)); m=poly(a,[[(606,610),(640,604),(682,640),(700,700),(700,800),(640,806),(622,772),(633,762),(612,735),(604,690)]],3); m=m*(1-poly(a,[TZ],1)); a=a*(1-m)+(np.array([30,26,27],np.float32)+R.normal(0,2,a.shape[:2])[...,None])*m
    s=a.max(-1)-a.min(-1); k=soft(np.clip((a[...,0]-a[...,2]-26)/20,0,1)*np.clip((a[...,0]-70)/40,0,1),2); k=k*(1-poly(a,[[(219,749),(494.4,606),(633.5,767),(352.5,929)]],.8)); k[:560]*=np.linspace(0,1,560)[:,None,None]**6; a=a*(1-k)+(a*np.array([.97,1.10,1.02],np.float32)+np.array([4,6,2],np.float32))*k; wr("ticket8",a)
