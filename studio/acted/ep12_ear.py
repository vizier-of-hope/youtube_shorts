"""e12_ear.py : the second picture for the tearful close-up of acted episode 12, rough cheeks made smooth so that filming does not turn them into a crust; then rehearsal and final"""
import sys; sys.path.insert(0,"/tmp/claude-0/s/943993868521/scratchpad/wan")
import cv2,numpy as np; from sr import rd; from hq import q
W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; a=rd(W+"out/E12S_yu_ear12.mp4")[-1].astype(np.float32); m=np.zeros(a.shape[:2],np.uint8)
for p in ([(110,520),(200,510),(330,500),(325,640),(330,760),(230,790),(190,740),(110,640)],[(520,500),(640,480),(690,560),(660,760),(600,770),(535,690),(505,590)],[(280,120),(560,130),(600,250),(480,265),(320,270),(260,250)]): cv2.fillPoly(m,[np.int32(p)],255)
m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),11)[...,None]; s=a.clip(0,255).astype(np.uint8)
s=cv2.GaussianBlur(cv2.medianBlur(s,21).astype(np.float32),(0,0),4); r=a*(1-m)+(s*.85+a*.15)*m; r=r*1.06; cv2.imwrite(W+"start2/e12_yu_ear2.png",r.clip(0,255).astype(np.uint8)[:,:,::-1])
q("dd_e12_yu_ear2_12","e12_yu_ear2","e12_yu_ear2",65,seed=12,prio=.1,w=480,h=832,ts=[1000,757],hold=.5)
q("nd_e12_yu_ear2_12","e12_yu_ear2","e12_yu_ear2",65,seed=12,prio=.2,ts=[400],src="dd_e12_yu_ear2_12",hold=.5)
