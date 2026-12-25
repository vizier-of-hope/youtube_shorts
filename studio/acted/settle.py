import sys,json; sys.path.insert(0,"wan"); from sr import rd; import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
T=json.load(open("wan/takes.json")); import os
def go(n):
    f=f"wan/out/{T[n]}.mp4"
    if not os.path.exists(f): return n,None,None
    A=rd(f); g=A[:24].astype(np.float32).mean(-1); lap=np.abs(4*g[:,1:-1,1:-1]-g[:,:-2,1:-1]-g[:,2:,1:-1]-g[:,1:-1,:-2]-g[:,1:-1,2:]).mean((1,2)); m=g.mean((1,2)); return n,(lap[:10]/np.median(lap[9:20])),(m[:10]-np.median(m[9:20]))
with ThreadPoolExecutor(2) as ex: R=list(ex.map(go,T))
for n,l,m in R:
    if l is not None: print(f"{n:9s} detail "+" ".join(f"{x:4.2f}" for x in l)+"   light "+" ".join(f"{x:5.1f}" for x in m))
