"""e3_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 3 and queue their repainting as the cast -> t2/gen/e3_NAME.png ; -n only prints. e3_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"; Y="hair pulled back tight, bare forehead, "
F={"tao_cry":[["tao","crying, panicked, mouth open, wet eyes"]],"shen_tao":[["shen","profile facing right, kind and calm, lips slightly open"],["tao","profile facing left, wet eyes, lips closed"]],"shen_order":[["shen","calm, firm, in charge, lips closed"]],
"listen":[["gu","tense, listening, lips closed"]],"listen2":[["tao","looking up, wet eyes, lips closed"],["bei","looking up, worried, lips closed"],["zhou","looking up, serious, clean-shaven, lips closed"]],
"yu_doubt":[["yu","three quarter view facing left, "+Y+"thoughtful, lips closed"]],"yu_read":[["yu","profile facing left, "+Y+"shocked, lips slightly open"]],"qing_smile":[["qing","bright happy smile, looking at the camera"]],"yu_police":[["yu","looking down, exhausted, "+Y+"lips closed"]],
"yu_hold":[["yu","profile facing left, eyes closed, sad, "+Y+"lips closed"]],"bei_worry":[["bei","worried, shy, lips slightly open"]],"yu_fine":[["yu",Y+"pale, calm, looking to the right, lips closed"]],"bei_coat":[["bei","shy kind smile, lips closed"]],
"lookup":[["tao","looking up, frightened, lips closed"],["shen","looking up, tense, lips closed"],["zhou","looking up, frightened, clean-shaven, lips closed"]],"yu_voice":[["yu","looking up, "+Y+"stunned, wet eyes, lips slightly open"]],"yu_tear":[["yu","looking up, "+Y+"one tear on the cheek, sad, lips closed"]]}
PL=dict(qing_smile="evening street, warm shop lights",yu_police="dim office at night, desk lamp"); O=W+"e3_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e3_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e3_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e3_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
