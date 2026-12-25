"""The acted version of 末班车守则: people move through real scenes, filmed as short clips instead of portraits.
python -m lasttrain.acted plan 1     how long every clip of episode 1 has to be, in frames
python -m lasttrain.acted film 1     the finished episode, from the clips in assets/acted/ep01"""
import os, sys
from lasttrain import film
from lasttrain.dsl import *
film.FPS = 24          # the clips are made at 24 frames a second
OLD = dict(EPISODES)

EP(1, "七个人", "Seven People", "23:47", OLD[1]["tease"], OLD[1]["tease_en"], [
 IN("rules", focus=1),
 J("守则第一条：车上只有六个人。", "Rule one: there are only six people on this train."),
 CL("seven"),
 J("可我数了两遍。七个。", "But I counted twice. Seven."), FX("hit"), WAIT(.35),
 CL("ink"),
 J("字是手写的。墨，好像还没有干。", "The rules were written by hand. The ink still looked wet."),
 CL("arrive", then=("board", 1.7)),
 J("二十三点四十七分。七号线，末班车。", "11:47 p.m. Line 7. The last train."), FX("steps"),
 CL("walkin"), FX("doors"),
 J("车门，在我身后关上了。", "The doors closed behind me."),
 CL("phone"),
 G("喂？喂？什么破地铁，没信号！", "Hello? Hello? No signal down here!", hold=1),
 CL("tao_live"),
 T("家人们，末班车，好空哦。", "Hey everyone! Last train. So empty.", hold=1),
 CL("taobei", then=("bei", 1.6)),
 T("桃子今晚，带你们坐末班车。", "Peach is taking you on the last train tonight.", hold=1),
 B("别拍我。", "Don't film me.", hold=1),
 CL("doze"),
 J("一个穿制服的老人，靠着门打瞌睡。", "An old man in uniform was dozing by the door."),
 CL("seven2"),
 J("奇怪的是，他们谁也不看谁。", "The odd thing was, none of them would look at each other."),
 CL("stare"),
 J("像是，早就约好了一样。", "As if they had agreed on it beforehand."),
 CL("sit"),
 D("姑娘，这么晚，一个人？", "Out alone this late, miss?", hold=1),
 CL("nod"),
 J("我点点头。这趟车，我等了很久。", "I nodded. I'd waited a long time for this train."),
 CL("touch"),
 D("别怕。一会儿，就到站了。", "Don't be afraid. We'll be there soon.", hold=1),
 CL("pass"), FX("rush"),
 J("第一站到了。车，没有减速。", "We reached the first station. The train didn't slow down."),
 CL("window"), MU("tense"),
 Z("哎？怎么不停啊？", "Hey, why aren't we stopping?", hold=1),
 CL("pass2", then=("lurch", 1.55)), FX("rush"),
 J("第二站，也没有停。第三站，也没有。", "It didn't stop at the second station. Or the third."),
 CL("pound2"), FX("bang"), WAIT(.55), FX("bang"), WAIT(.65),
 CL("pound"),
 G("司机！停车！我要下车！", "Driver! Stop the train! Let me off!", hold=1), FX("bang"),
 CL("speaker"), FX("chime"), WAIT(.3),
 PA("本次列车，不停靠任何车站。", "This train will not stop at any station."), FX("hit"),
 CL("group", then=("yuup", 2.0)),
 PA("请各位乘客，遵守守则。", "Passengers, please follow the rules."), WAIT(.3),
], mood="mystery")

def build(n):
    """then=(name, seconds): cut to another clip that many seconds into the shot"""
    F = film.build(n); F.clips = f"{film.HERE}/assets/acted/ep{n:02d}"; L = []
    for s in F.shots:
        L.append(s); th = s["o"].get("then")
        if th: L.append(dict(s, name=th[0], t=s["t"] + th[1], d=s["d"] - th[1], o={})); s["d"] = th[1]
    F.shots = L; return F
def plan(n):
    """clip name -> frames needed, rounded up to what the generator makes (4k + 1)"""
    out = {}
    for s in build(n).shots:
        if s["type"] == "clip": f = int(s["d"] * film.FPS) + 3 + s["o"].get("start", 0); out[s["name"]] = max(out.get(s["name"], 0), -(-(f - 1) // 4) * 4 + 1)
    return out
if __name__ == "__main__":
    import time
    what, ns = sys.argv[1], [int(a) for a in sys.argv[2:]]
    for n in ns:
        if what == "plan": p = plan(n); print(n, p, sum(p.values()))
        else: t0 = time.time(); T = film.render(n, F=build(n), d=f"{film.HERE}/acted"); print(f"ep{n:02d} {T:.1f}s in {time.time() - t0:.0f}s", flush=True)
