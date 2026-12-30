"""e11_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 11 and queue their repainting as the cast -> t2/gen/e11_NAME.png ; -n only prints. e11_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"; Y="hair pulled back tight, bare forehead, "
RO="small bare interview room at night, one lamp above, deep shadows"
F={"yu_notrules":[["yu","calm, contemptuous, looking to the side, lips slightly open"]],"gu_where":[["gu","shocked, staring to the side, mouth open"]],"yu_more":[["yu","ice cold, looking straight into the camera, lips slightly open"]],
"bei_state":[["bei","scared, guilty, looking down, lips closed"]],"tao_state":[["tao","tearful, looking away to the side, lips closed"]],"gu_state":[["gu","arrogant, looking straight into the camera, lips closed"]],"zhou_state":[["zhou","ashamed, looking down, lips closed"]],"shen_state":[["shen","composed, faint polite smile, looking straight into the camera, lips closed"]],
"yu_unchanged":[["yu","very calm, looking to the side, lips closed"]],"yu_recite":[["yu","exhausted, sad, looking into the distance, lips closed"]],"zhou_sent":[["zhou","trembling, frightened, looking to the side, lips slightly open"]],"yu_forgot":[["yu","thin bitter smile, looking down to the side, lips slightly open"]],
"tao_false":[["tao","confused, frightened, looking up to the side, lips slightly open"]],"yu_reverse":[["yu","calm, dangerous, looking into the camera, lips slightly open"]],"yu_six11":[["yu","stern, chin raised, looking to the side, lips slightly open"]],"gu_nonsense":[["gu","furious, shouting, mouth wide open"]],
"yu_true":[["yu","solemn, looking straight into the camera, lips slightly open"]],"tao_which":[["tao","anxious, looking straight into the camera, lips slightly open"]],"yu_silent11":[["yu","silent, sad, looking down, lips closed"]],"yu_glass11":[["yu","tender faint smile, wet eyes, side view, looking to the side, lips closed"]]}
PL={**{n:RO for n in ("bei_state","tao_state","gu_state","zhou_state","shen_state")},"yu_recite":"dark small room at night, pale street light"}; O=W+"e11_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e11_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e11_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e11_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
