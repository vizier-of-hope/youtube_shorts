"""fullface.py NAME.. : re-develop the face windows (wan/faces.json, in cells of 16 px) of each shot's take with the full decoder -> wan/ff/NAME.npy + first frame. The quick decoder smears a face for a few frames whenever the head moves."""
import sys; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from facedec import *; import os,re
T=json.load(open(W+"takes.json")); V=load()
for n in sys.argv[1:]:
    B=json.load(open(W+"faces.json")); key=re.sub(r"_\d$","",n); f,_,i=T[key].partition(":"); f=re.sub("_fix$","",f); z=torch.load(W+f"out/{f}.pt"); a=int(i) if i else 8; t0=(a-1)//4+1; t=time.time()
    y=dec(V,z,B[n],t0,z.shape[2]); np.save(W+f"ff/{n}.tmp.npy",y); json.dump({"first":1+4*(t0-1),"box":B[n],"take":f},open(W+f"ff/{n}.json","w")); os.replace(W+f"ff/{n}.tmp.npy",W+f"ff/{n}.npy"); print("DONE",n,y.shape,round(time.time()-t),"s",flush=True); del y,z; gc.collect()
