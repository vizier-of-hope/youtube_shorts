import json,sys
S="/home/user/youtube_shorts/build/work/"; P=json.load(open(S+"wan/p2.json"))
D=dict(
 sit=("F_sit_2",[["shen",.36,.44,.34,"profile, leaning in, soft smile, lips slightly parted, speaking",.5],["yu",.75,.425,.34,"three quarter view, wary, looking at the person beside her",.5]]),
 touch=("F_touch_1",[["shen",.335,.30,.42,"profile, looking down kindly",.5],["yu",.74,.335,.38,"three quarter view, looking down, uneasy",.5]]),
 taobei=("F_taobei_1",[["tao",.36,.46,.42,"three quarter view, cheerful smile, looking at a phone",.5],["bei",.80,.39,.42,"profile, annoyed, turning away, mouth closed",.55]]),
 pound=("F_pound_4",[["gu",.63,.28,.38,"shouting furiously, mouth open",.5]]),
 pound2=("F_pound_3",[["gu",.58,.27,.36,"three quarter view, shouting furiously, mouth open",.5]]),
 phone=("F_phone_2",[["gu",.60,.24,.34,"looking up at his phone, annoyed, clean shaven",.55]]),
 window=("F_window_1",[["zhou",.72,.345,.55,"three quarter view, alarmed, staring, grey buzz cut, no moustache",.6]]),
 ink=("F_ink_2",[["yu",.50,.31,.55,"profile, looking down, uneasy",.45]]),
 group=("F_group_1",[["tao",.09,.42,.32,"looking up, frightened",.5],["gu",.28,.30,.32,"looking up, tense",.5],["shen",.56,.41,.32,"looking up, tense",.5],["zhou",.83,.27,.36,"looking up, frightened, no moustache",.55]]),
 lurch=("F_lurch_5",[["tao",.255,.455,.26,"frightened, mouth open",.5],["gu",.54,.355,.26,"shocked",.5],["bei",.77,.38,.28,"frightened, yellow hood up",.6]]),
 seven2=("F_seven2_1",[["bei",.30,.44,.34,"profile, head down, tired",.5],["tao",.51,.48,.28,"three quarter view, looking down",.5],["zhou",.815,.45,.30,"looking down, tired, no moustache",.55]]))
for i,(n,(f,fc)) in enumerate(D.items()):
    b=P["F_"+n.rstrip("2") if "F_"+n not in P else "F_"+n].replace("Cinematic thriller film, realistic.","").strip()
    json.dump(dict(p="cinematic film still, photorealistic, film grain, "+b[:330],init=S+f"wan/ff/{f}.png",w=768,h=1344,steps=8,strength=.36,seed=3,prio=i*.01,faces=fc),open(S+f"t2/q/r_{n}.json","w"))
