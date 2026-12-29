"""e6_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 6 and queue their repainting as the cast -> t2/gen/e6_NAME.png ; -n only prints. e6_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"; Y="hair pulled back tight, bare forehead, "
F={"gu_yell":[["gu","furious, shouting, mouth wide open, looking up"]],"gu_price":[["gu","arrogant, angry, shouting, mouth open, looking up"]],"gu_cards":[["gu","desperate and angry, sweat, looking up, mouth open"]],"yu_money":[["yu",Y+"cold, quiet contempt, looking to the side, lips closed"]],
"gu_read":[["gu","annoyed, profile, looking to the right, lips slightly open"]],"listen6":[["tao","startled, eyes wide open, looking up, lips slightly open"],["bei","startled, eyes wide open, looking up, lips slightly open"]],"yu_call":[["yu","deeply shaken, wet eyes, looking up to the right, lips slightly open"]],
"zhou_white":[["zhou","very pale, frozen with fear, eyes wide open, clean-shaven, lips slightly open"]],"gu_off":[["gu","furious, shouting, looking up, mouth wide open"]],"gu_never":[["gu","out of control, screaming, mouth wide open, sweat, frowning"]],"yu_told":[["yu",Y+"ice cold, looking straight into the camera, lips slightly open"]],
"gu_mute":[["gu","caught, frightened, looking to the side, mouth half open"]],"tao_back":[["tao","frightened, worried frown, lips slightly open"]],"shen_sit":[["shen","gentle calm smile, looking down, lips closed"]],"gu_obey":[["gu","exhausted, looking down, eyes lowered, lips closed"]],
"shen_still":[["shen","gentle frozen smile, calm eyes looking straight into the camera, lips closed"]],"yu_name":[["yu","thinking hard, looking down to the side, small frown, lips closed"]],"yu_name2":[["yu","sudden realisation, eyes wide open, lips slightly open"]]}
PL={n:"abandoned old subway platform at night, dim cold light, mist" for n in ()}; O=W+"e6_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e6_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e6_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e6_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
