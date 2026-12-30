"""e8_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 8 and queue their repainting as the cast -> t2/gen/e8_NAME.png ; -n only prints. e8_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"; Y="hair pulled back tight, bare forehead, "
F={"yu_ask8":[["yu","cold, determined, looking to the left, lips slightly open"]],"tao_no8":[["tao","nervous, caught, looking away to the side, lips slightly open"]],"gu_no8":[["gu","hostile, frowning, mouth open"]],"yu_fast":[["yu","suspicious, looking to the side, lips closed"]],
"shen_nerves":[["shen","gentle soothing smile, looking to the left, lips slightly open"]],"bei_yes":[["bei","sad, tired, looking into the camera, lips slightly open"]],"bei_met":[["bei","serious, sad, looking into the camera, lips slightly open"]],"gu_shut":[["gu","furious, shouting, mouth wide open"]],
"yu_why8":[["yu","tense, profile, looking to the left, lips slightly open"]],"bei_ticket":[["bei","looking down, thoughtful, sad, lips slightly open"]],"tao_too":[["tao","pale, frightened, eyes wide open, lips slightly open"]],"zhou_mine":[["zhou","crying, exhausted, looking down, clean-shaven, lips slightly open"]],
"tao_seventh":[["tao","confused, afraid, looking to the side, lips slightly open"]],"shen_wait":[["shen","serious, sudden doubt, looking to the left, lips slightly open"]],"shen_count":[["shen","thinking hard, serious, lips slightly open"]],"shen_turn":[["shen","cold, profile, looking to the right, lips closed"]],
"shen_who":[["shen","ice cold, looking straight into the camera, lips slightly open"]],"yu_who8":[["yu","calm, dangerous, looking straight into the camera, lips closed"]]}
PL={n:"abandoned old subway platform at night, dim cold light, mist" for n in ()}; O=W+"e8_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e8_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e8_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e8_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
