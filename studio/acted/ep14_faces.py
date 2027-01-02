"""e14_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 14 and queue their repainting as the cast -> t2/gen/e14_NAME.png ; -n only prints. e14_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"
F={"shen_sorry":[["shen","tears in her eyes, sad, looking straight into the camera, lips slightly open"]],"shen_tears":[["shen","eyes full of tears, sad, looking straight into the camera, lips closed"]],"shen_hate":[["shen","broken, tired, looking beside the camera, lips slightly open"]],"yu_almost":[["yu","moved, uncertain, wet eyes, side view, lips slightly open"]],"yu_then14":[["yu","suddenly sharp and suspicious, looking to the side, lips slightly open"]],
"bei_still14":[["bei","frozen, eyes wide open, looking to the side, lips slightly open"]],"gu_still14":[["gu","tense, looking to the side, lips closed"]],"yu_dead14":[["yu","ice cold, looking straight into the camera, lips slightly open"]],"tao_wind14":[["tao","crying, looking beside the camera, lips slightly open"]],"bei_notwind":[["bei","shouting, tears on his cheeks, looking to the side, mouth open"]],
"tao_ears14":[["tao","terrified, eyes squeezed shut, lips pressed together, both hands on her ears"]],"yu_why14":[["yu","cold and angry, staring to the side, lips slightly open"]],"zhou_locked":[["zhou","frightened, eyes wide open, lips slightly open"]],"gu_notme":[["gu","frightened and angry, mouth open"]],"yu_who14":[["yu","calm and dangerous, looking to the side, lips slightly open"]],
"shen_silent14":[["shen","eyes lowered, lips closed"]],"yu_gone14":[["yu","side view, empty eyes, lips closed"]],"yu_key14":[["yu","ice cold, looking into the camera, lips closed"]],"yu_eyes14":[["yu","cold, burning eyes, looking straight into the camera, lips closed"]]}
PL={"tao_ears14":"corner of a dark subway carriage, faint cold light"}; O=W+"e14_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e14_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e14_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e14_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
