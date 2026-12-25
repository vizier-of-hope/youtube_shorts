"""e2_faces.py [NAME..] : clean each picked start picture and redraw its faces as our cast -> t2/gen/v3_NAME.png. Face: who, centre x, centre y, box width (fractions of the width), what the face does, strength"""
import json,sys,os; S="/home/user/youtube_shorts/build/work/"; W=S+"wan/"; P=json.load(open(W+"e2.json")); D=json.load(open(W+"e2_faces.json")); B="cinematic film still, photorealistic, film grain, natural colours, "
for i,(n,(st,fc)) in enumerate(D.items()):
    if (len(sys.argv)<2 or n in sys.argv[1:]) and os.path.exists(W+f"still/{n}.png"): json.dump(dict(p=B+P["E2F_"+n].replace("Realistic film still.","")[:330],init=W+f"still/{n}.png",w=768,h=1392,steps=8,strength=st,seed=3,prio=i*.01,faces=fc),open(S+f"t2/q/v3_{n}.json","w")); print(n,end=" ")
