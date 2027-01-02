"""e12_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 12 and queue their repainting as the cast -> t2/gen/e12_NAME.png ; -n only prints. e12_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"; WM="warm evening light"; GR="cold grey morning light"; DR="dark room at night, soft phone glow"
F={"sisters12":[["yu","happy smile, looking beside the camera"],["qing","laughing softly, happy smile"]],"qing_cook":[["qing","warm loving smile, looking beside the camera, lips closed"]],"qing_rain":[["qing","tender happy smile, looking into the camera, lips closed"]],"booth12":[["qing","happy, reading, lips slightly open"]],
"yu_proud":[["yu","proud happy smile, looking up to the side, lips closed"]],"booth13":[["qing","gentle smile, looking beside the camera, lips slightly open"]],"qing_shop":[["qing","happy smile, looking down, lips closed"]],"qing_call":[["qing","happy smile, lips slightly open"]],
"yu_wait12":[["yu","tired, waiting, looking to the side, lips closed"]],"yu_found":[["yu","frightened, eyes wide open, looking ahead, lips closed"]],"yu_night12":[["yu","sad, empty look, lying on her side, lips closed"]],"yu_ear12":[["yu","eyes full of tears, very sad, looking ahead, lips closed"]],
"yu_said12":[["yu","tears on her cheeks, calm, looking straight into the camera, lips slightly open"]],"yu_which12":[["yu","ice cold, chin raised, looking to the side, lips slightly open"]],"yu_last12":[["yu","wet eyes full of anger, looking straight into the camera, lips slightly open"]]}
PL={**{n:WM for n in ("sisters12","qing_cook","booth12","booth13","qing_shop")},"qing_rain":"soft daylight after rain","yu_proud":"bright metro train in the daytime","yu_wait12":GR,"yu_found":GR,"yu_night12":DR,"yu_ear12":DR}; O=W+"e12_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if n not in ("yu_night12","yu_ear12") and os.path.exists(W+f"still/e12_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e12_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e12_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
