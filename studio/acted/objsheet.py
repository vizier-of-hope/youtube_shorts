"""objsheet.py EP NAME.. : eight moments of finished clips, one clip per row -> wan/x8.jpg"""
import cv2,numpy as np,sys
R=[]
for n in sys.argv[2:]:
    c=cv2.VideoCapture(f'/home/user/youtube_shorts/lasttrain/assets/acted/ep{sys.argv[1]}/{n}.mp4');F=[]
    while 1:
        o,x=c.read()
        if not o:break
        F.append(x)
    R.append(np.hstack([cv2.resize(F[int(t*(len(F)-1))],(220,400),interpolation=cv2.INTER_AREA) for t in(0,.15,.25,.4,.55,.68,.85,1)]))
cv2.imwrite('/tmp/claude-0/s/943993868521/scratchpad/wan/x8.jpg',np.vstack(R))
