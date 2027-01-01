"""e17_faces.py [-n] NAME.. : find the faces in still/NAME.png of acted episode 17 and queue their repainting as the cast -> t2/gen/e17_NAME.png ; -n only prints. e17_boxes.json {NAME: {"who": [cx, cy, size, strength]}} overrides"""
import sys,os,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]
from fd import boxes; import numpy as np; from PIL import Image,ImageDraw
TR="modern subway train at night, cool white light"
F={'zhou_wires': [['zhou', 'serious, looking beside the camera, lips slightly open']], 'zhou_stop17': [['zhou', 'hopeless, eyes lowered, lips slightly open']], 'gu_driver': [['gu', 'panicked and angry, looking beside the camera, shouting, mouth open']], 'yu_calm17': [['yu', 'trying to stay calm, looking to the side, lips slightly open']], 'yu_wall17': [['yu', 'side view, puzzled, looking to the side, lips closed']], 'yu_plan17': [['yu', 'shocked, pale, eyes wide open, looking slightly past the camera, lips slightly open']], 'tao_crash': [['tao', 'frightened, eyes wide open, looking beside the camera, mouth open']], 'zhou_track': [['zhou', 'grim, looking past the camera, lips slightly open']], 'tao_mum': [['tao', 'crying softly, wet eyes, looking down, lips slightly open']], 'gu_fault': [['gu', 'furious, looking beside the camera, mouth open']], 'yu_guilt17': [['yu', 'guilty and sad, eyes lowered, lips closed']], 'shen_think': [['shen', 'calm, looking beside the camera, lips slightly open']], 'shen_where': [['shen', 'cold sharp eyes, looking beside the camera, lips slightly open']], 'bei_asked': [['bei', 'startled, eyes wide open, looking up beside the camera, lips closed']], 'bei_stammer': [['bei', 'frightened, looking beside the camera, lips slightly open']], 'stares17': [['gu', 'shocked, looking down beside the camera, lips closed'], ['tao', 'shocked, looking beside the camera, lips closed']]}
K="narrow dark cabin of a subway train, dim cold blue light"; PL={k:K for k in ('zhou_wires', 'zhou_stop17', 'gu_driver', 'yu_calm17', 'yu_wall17', 'yu_plan17', 'tao_crash', 'zhou_track')}; O=W+"e17_boxes.json"; OV=json.load(open(O)) if os.path.exists(O) else {}; dry="-n" in sys.argv; N=[a for a in sys.argv[1:] if a!="-n"] or [n for n in F if os.path.exists(W+f"still/e17_{n}.png")]
T=Image.new("RGB",(300*len(N),545))
for i,n in enumerate(N):
    f=W+f"still/e17_{n}.png"; I=Image.open(f).convert("RGB"); P=F[n]; o=OV.get(n,{}); L=[b for b in boxes(np.array(I)) if b[2]>.05][:len(P)]; L=sorted(L,key=lambda b:b[0]); C=[]
    for who,ex in P:
        v=o.get(who)
        if v: C.append([who,*v[:3],ex,v[3]]); continue
        if not L: print(n,"NO FACE for",who); continue
        b=L.pop(0); s=max(b[2]*1.15,b[3]); C.append([who,round(float(b[0]),3),round(float(b[1])-.012,3),round(float(max(.28,s*1.62+.02)),3),ex,.5 if s<.4 else .47])
    J=I.resize((296,538),Image.LANCZOS); d=ImageDraw.Draw(J)
    for w,x,y,s,_,_ in C: d.rectangle((x*296-s*148,y*538-s*148,x*296+s*148,y*538+s*148),outline="yellow"); d.text((x*296-s*148+3,y*538-s*148+2),w,fill="yellow")
    d.text((4,4),n,fill="cyan"); T.paste(J,(i*300,0))
    if C and not dry: json.dump(dict(p="cinematic film still",init=f,w=768,h=1392,steps=8,strength=0,seed=3,prio=5+i*.01,faces=C,place=PL.get(n,TR)),open(W+f"../t2/q/e17_{n}.json","w"))
    print(n,[(a[0],*a[1:4],a[5]) for a in C])
T.save(W+"x9.jpg",quality=88)
