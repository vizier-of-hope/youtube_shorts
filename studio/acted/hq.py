"""hq.py : queue big takes. hq.q(name,emb,start,frames,...)"""
import json; S="/home/user/youtube_shorts/build/work/wan/"
def q(name,emb,start=None,frames=65,seed=1,prio=1.,w=704,h=1280,**k):
    j=dict(emb=emb,w=w,h=h,frames=frames,seed=seed,prio=prio,**k)
    if start: j["img"]=S+f"start2/{start}.png"
    json.dump(j,open(S+f"q/{name}.json","w"))
