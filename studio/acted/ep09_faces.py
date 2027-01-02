"""e9_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 9 and queue their repainting as the cast -> t2/gen/e9_NAME.png ; -n only prints. e9_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"; Y="hair pulled back tight, bare forehead, "
F={"yu_home":[["yu","uneasy, trying to look harmless, lips slightly open"]],"gu_search":[["gu","furious, shouting, mouth wide open, deep frown"]],"yu_away":[["yu","frightened, looking to the side, lips slightly open"]],"shen_soft":[["shen","gentle motherly smile, looking to the left, lips slightly open"]],
"shen_look":[["shen","soft kind smile, warm eyes, looking straight into the camera, lips closed"]],"yu_yield":[["yu","uncertain, torn, looking to the right, lips closed"]],"tao_red":[["tao","horrified, eyes wide open, mouth open"]],"gu_knew":[["gu","angry, triumphant, mouth open, looking to the left"]],
"zhou_jiang":[["zhou","shocked, eyes wide open, clean-shaven, mouth open"]],"bei_sister":[["bei","stunned, eyes wide open, lips slightly open"]],"shen_white":[["shen","pale, stunned, no smile, eyes wide open, looking straight into the camera, lips closed"]],"tao_white":[["tao","pale with fear, eyes wide open, looking into the camera, hands over her mouth"]],
"yu_name9":[["yu","deeply moved, wet eyes full of tears, looking to the right, lips closed"]],"zhou_alike":[["zhou","frightened, staring to the right, clean-shaven, lips slightly open"]],"gu_tricked":[["gu","furious, shouting, mouth wide open"]],"tao_kill":[["tao","crying, panicked, tears on her cheeks, mouth open"]],
"yu_heart":[["yu","tense, profile, looking down to the right, lips slightly open"]],"shen_rules":[["shen","calm, cold, looking down to the left, lips slightly open"]],"yu_done":[["yu","ice cold, a hint of a smile, looking straight into the camera, lips closed"]]}
PL={n:"abandoned old subway platform at night, dim cold light, mist" for n in ()}; O=W+"e9_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e9_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e9_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e9_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
