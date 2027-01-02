"""e13_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 13 and queue their repainting as the cast -> t2/gen/e13_NAME.png ; -n only prints. e13_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"
F={"bei_say":[["bei","determined, pale, looking up to the side, lips slightly open"]],"gu_stop":[["gu","furious, shouting to the side, mouth open"]],"bei_three":[["bei","shouting, tears in his eyes, looking to the side, mouth open"]],"bei_door13":[["bei","frightened, hesitating, lips slightly open"]],"gu_drunk13":[["gu","messy black hair on his forehead, drunk, crooked arrogant grin, looking down"]],
"tao_wrist":[["tao","sad, wet eyes, looking down, lips slightly open"]],"bei_past13":[["bei","ashamed, eyes lowered, lips closed"]],"zhou_dare":[["zhou","ashamed, eyes lowered, lips slightly open"]],"qing_rise":[["qing","fearless, chin raised, looking to the side, lips closed"]],"qing_let":[["qing","ice cold, fearless, looking to the side, lips slightly open"]],
"gu_what13":[["gu","messy black hair on his forehead, drunk, contemptuous, mouth open"]],"gu_push13":[["gu","panicking, sweat on his forehead, mouth open"]],"zhou_nothing":[["zhou","crying silently, eyes red, lips slightly open"]],"bei_dead":[["bei","tears on his cheeks, staring to the side, lips slightly open"]],"yu_who13":[["yu","ice cold, looking straight into the camera, lips slightly open"]],
"tao_turn13":[["tao","frightened, looking to the right side, lips slightly open"]],"zhou_turn13":[["zhou","afraid, looking to the right side, lips closed"]],"shen_me":[["shen","sad, calm, lips slightly open"]],"shen_doctor":[["shen","calm, unreadable, wet eyes, looking straight into the camera, lips slightly open"]]}
PL={"bei_door13":"dim apartment corridor at night"}; O=W+"e13_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e13_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e13_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e13_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
