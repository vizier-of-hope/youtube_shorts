"""e15_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 15 and queue their repainting as the cast -> t2/gen/e15_NAME.png ; -n only prints. e15_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"
F={"shen_thrown":[["shen","very calm, a faint cool smile, looking beside the camera, lips closed"]],"gu_exactly":[["gu","nervous, eyebrows raised, looking beside the camera, lips slightly open"]],"bei_apart":[["bei","sad and ashamed, looking down, lips closed"]],"zhou_apart":[["zhou","side view, stern, looking away, lips closed"]],
"gu_smoke":[["gu","nervous, a cigarette between his lips, looking to the side"]],"tao_hide":[["tao","crying, eyes lowered, lips closed"]],"shen_goes":[["shen","side view, calm, looking back over her shoulder, lips closed"]],"yu_seat15":[["yu","sad, head bowed, eyes lowered, lips closed"]],"yu_notme15":[["yu","startled, eyes wide open, looking straight ahead, lips closed"]],
"yu_smell":[["yu","frozen with fear, eyes wide open and turned to the side, lips closed"]],"yu_light15":[["yu","tense, narrowed eyes, looking to the side, lips closed"]],"tao_look15":[["tao","horrified, eyes wide open, looking up, lips slightly open"]],"gu_sick15":[["gu","furious, looking beside the camera, mouth half open"]],"yu_notmine":[["yu","pale, frightened, looking up past the camera, lips slightly open"]],
"yu_eight15":[["yu","shocked, eyes wide open, looking straight into the camera, one hand covering her mouth"]]}
D="dark subway carriage at night, faint cold light"; PL={k:D for k in ("gu_smoke","tao_hide","yu_notme15","yu_smell")}; O=W+"e15_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e15_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e15_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e15_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
