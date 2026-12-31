"""idphotos.py : photos for the police statements from the acted cast's own start pictures: head and shoulders cut out (matte.py), plain grey-beige backdrop, a little faded -> lasttrain/assets/acted/id/*.jpg"""
import cv2,numpy as np,os,sys
sys.path.insert(0,"/tmp/claude-0/s/943993868521/scratchpad/wan"); import matte
W="/tmp/claude-0/s/943993868521/scratchpad/wan/start2/"; O="/home/user/youtube_shorts/lasttrain/assets/acted/id/"; os.makedirs(O,exist_ok=True)
P=dict(bei=("e9_bei_sister",352,470,830),tao=("e2_tao_read",370,480,560),gu=("e5_gu_mock",383,440,440),zhou=("e2_zhou_read",383,330,640),shen=("e6_shen_still",360,540,830),qin=("e2_qin_smile",440,330,560),qing=("e3_qing_smile",430,350,540))   # picture, middle x, middle y, height of the crop; qing keeps her street behind her
L=[]
for k,(n,cx,cy,h) in P.items():
    a=cv2.imread(W+n+".png"); f=np.asarray(matte.person(a[:,:,::-1].copy()),np.float32); f=f/(255. if f.max()>1.5 else 1.); w=int(h*240/288); B=400; a=cv2.copyMakeBorder(a,B,B,B,B,cv2.BORDER_REPLICATE); f=cv2.copyMakeBorder(f,B,B,B,B,cv2.BORDER_CONSTANT,value=0); x0,y0=cx-w//2+B,cy-h//2+B
    q=cv2.resize(a[y0:y0+h,x0:x0+w],(400,480),interpolation=cv2.INTER_AREA).astype(np.float32); f=cv2.resize(f[y0:y0+h,x0:x0+w],(400,480),interpolation=cv2.INTER_AREA)[...,None]; f=np.clip((f-.12)/.8,0,1)
    yy=np.linspace(1.04,.90,480,dtype=np.float32)[:,None,None]; bg=np.array([171,182,185],np.float32)*yy; g=q.mean(-1,keepdims=True); q=(q*.82+g*.18)*.92+14; f=f*0+1 if k=='qing' else f; r=(q*f+bg*(1-f)).clip(0,255).astype(np.uint8); cv2.imwrite(O+k+".jpg",r,[1,93]); L.append(r)
cv2.imwrite("/tmp/claude-0/s/943993868521/scratchpad/wan/x15.jpg",np.hstack(L))
