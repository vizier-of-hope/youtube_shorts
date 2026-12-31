"""e16_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 16 and queue their repainting as the cast -> t2/gen/e16_NAME.png ; -n only prints. e16_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"
F={"yu_onething":[["yu","side view, thoughtful, guilty, eyes lowered, lips closed"]],"qin_mine":[["qin","peaked cap, gentle secret look, looking beside the camera, lips closed"]],"qin_table":[["qin","tired, looking down, lips closed"]],"qin_ill":[["qin","pale and tired, gentle, looking beside the camera, lips slightly open"]],"qin_lie":[["qin","ashamed, wet eyes, looking down, lips slightly open"]],"qin_seven":[["qin","serious, looking straight into the camera, lips slightly open"]],
"yu_seven16":[["yu","shocked, eyes wide open, looking beside the camera, lips closed"]],"qin_cab":[["qin","side view, peaked cap, calm, looking ahead, lips closed"]],"qin_last16":[["qin","peaked cap, a faint sad smile, looking ahead, lips closed"]],"yu_radio":[["yu","side view, tense and worried, speaking into a black two way radio, lips slightly open"]],"yu_worry16":[["yu","very worried, looking to the side, lips closed"]],
"qin_floor16":[["qin","unconscious, eyes closed, peaceful, lips closed"]],"yu_qin16":[["yu","horrified, looking to the side, calling out, mouth half open"]],"shen_check":[["shen","concentrated, looking down, lips slightly open"]],"shen_care":[["shen","a soft kind smile, but cold eyes, looking up beside the camera, lips slightly open"]],"yu_end16":[["yu","afraid, eyes turned to the side, lips closed"]]}
T="small old Chinese tea house in the evening, warm lamp light"; K="narrow dark cabin of a subway train, dim cold blue light"; PL={**{k:T for k in ("qin_table","qin_ill","qin_lie","qin_seven","yu_seven16")},**{k:K for k in ("qin_cab","qin_last16","yu_qin16","shen_check","shen_care","yu_end16","qin_floor16")}}; O=W+"e16_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e16_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e16_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e16_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
