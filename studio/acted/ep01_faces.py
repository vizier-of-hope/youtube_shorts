"""v2jobs.py [NAME..] : queue the clean-up + cast-face jobs for the new start pictures (all if no names)"""
import json,sys
S="/home/user/youtube_shorts/build/work/"; B="cinematic film still, photorealistic, film grain, natural colours, "
P={**json.load(open(S+"wan/h1.json")),**json.load(open(S+"wan/h1c.json")),**json.load(open(S+"wan/h2.json"))}
D=dict(
 yuup=("F_yuup_11","F_yuup",.28,[["yu",.63,.30,.62,"three quarter view from below, looking up, tense, lips closed",.42]]),
 bei=("F_bei_11","F_bei",.28,[["bei",.51,.40,.52,"looking sideways, annoyed, mouth closed",.5]]),
 window=("F_window2_1","F_window2",.28,[["zhou",.76,.375,.56,"profile, staring out of the window, worried, stubble, no moustache",.58]]),
 tao2=("F_tao2_1","F_tao2",.28,[["tao",.66,.36,.50,"profile, smiling brightly, looking at a phone",.45]]),
 seven2=("F_seven3_1","F_seven3",.28,[["bei",.32,.445,.30,"head down, eyes lowered, tired",.45],["tao",.65,.44,.28,"head down, looking down",.45],["zhou",.86,.42,.27,"profile, looking away, tired, stubble",.5]]),
 seven=("F_seven4_1","F_seven4",.28,[["bei",.13,.49,.24,"head down, tired, serious",.45],["tao",.30,.455,.22,"looking down, serious",.45],["qin",.92,.41,.26,"looking down, tired, navy cap",.45],["gu",.785,.385,.17,"serious, looking away",.45],["zhou",.70,.365,.15,"serious, looking down",.45]]),
 board=("F_board2_11","F_board2",.24,[]), arrive=("F_arrive_11","F_arrive",.24,[]))
for i,(n,(f,b,st,fc)) in enumerate(D.items()):
    if len(sys.argv)<2 or n in sys.argv[1:]: json.dump(dict(p=B+P[b].replace("Realistic film still.","")[:330],init=S+f"wan/ff2/{f}.png",w=768,h=1392,steps=8,strength=st,seed=3,prio=i*.01,faces=fc),open(S+f"t2/q/v2_{n}.json","w"))
