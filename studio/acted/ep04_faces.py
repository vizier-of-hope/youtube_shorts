"""e4_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 4 and queue their repainting as the cast -> t2/gen/e4_NAME.png ; -n only prints. e4_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"; Y="hair pulled back tight, bare forehead, "
F={"turn":[["bei","looking to the right, startled, lips closed"],["tao","looking to the right, startled, lips closed"],["zhou","looking to the right, serious, clean-shaven, lips closed"]],"yu_hear":[["yu","profile facing right, "+Y+"tense, listening, lips closed"]],
"bei_knock":[["bei","frightened, looking to the right, lips slightly open"]],"gu_shout":[["gu","angry, shouting, looking to the left, mouth open"]],"zhou_who":[["zhou","uneasy, looking up, clean-shaven, lips slightly open"]],
"nobody":[["bei","looking down, lips closed"],["tao","looking down, lips closed"],["gu","profile facing left, tense, lips closed"]],"shen_wind":[["shen","soft kind smile, calm, lips closed"]],"yu_wind":[["yu",Y+"doubtful, tense, lips closed"]],
"shen_wind2":[["shen","profile facing right, kind smile, lips slightly open"],["yu",Y+"serious, looking to the left, lips closed"]],"tao_rule":[["tao","excited, relieved, mouth open, looking to the left"]],"relief":[["zhou","relieved, clean-shaven, looking to the right, lips closed"],["tao","relieved, looking up, lips closed"],["gu","relieved, looking to the left, lips closed"]],
"yu_calm":[["yu","looking to the left, "+Y+"thoughtful, lips closed"]],"bei_ears":[["bei","crying, eyes shut, mouth open"]],"yu_bei":[["yu","looking down, "+Y+"worried, lips closed"]],"tao_phone":[["tao","looking down, confused, lips slightly open"]],
"tao_stream":[["tao","pale, frightened, looking at the camera, lips slightly open"]],"tao_end":[["tao","looking down, frightened, wet eyes, lips slightly open"]]}
PL={}; O=W+"e4_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e4_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e4_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e4_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
