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

EP(2, "四秒", "Four Seconds", "23:58", OLD[2]["tease"], OLD[2]["tease_en"], [
 CL("tao_read"),
 T("谁贴的啊？怪吓人的。", "Who put this up? It's creepy.", hold=1),
 IN("rules"),
 J("守则，一共七条。", "There were seven rules."),
 IN("rules", focus=2, then=("tao_read2", 1.45)),
 T("四号车厢的灯坏了，里面什么也没有。", "The lights in car four are broken. There is nothing inside.", hold=1),
 IN("rules", focus=3, then=("zhou_read", 1.0)),
 Z("那不是敲门声，是风。", "That isn't knocking. It's the wind.", hold=1),
 CL("hush"),
 J("念到这里，没有人再往下念。", "After that one, nobody wanted to read any further."),
 CL("yu_lean"),
 J("最下面，还有一行小字。", "And at the very bottom, in small writing:"),
 IN("rules", focus=8),
 J("以上七条，有一条是假的。", "One of these seven is a lie."), FX("hit"),
 CL("bei_ask"),
 B("哪……哪一条，是假的？", "Which… which one is false?", hold=1),
 CL("gu_rage"), BG("train"),
 G("装神弄鬼！我现在就下车！", "What a joke! I'm getting off now!", hold=1),
 CL("handle", then=("gu_stuck", 1.7)), FX("metal"),
 J("他拉下紧急手柄。什么也没发生。", "He pulled the emergency handle. Nothing happened."),
 CL("qin_up"),
 K("都坐好。我在地铁，干了三十年。", "Sit down, all of you. I've worked the metro for thirty years.", hold=1),
 CL("qin_torch"),
 K("四号车厢是吧？我去看看。", "Car four, is it? I'll take a look.", hold=1),
 CL("shen_warn"),
 D("大爷，别去。里面黑。", "Don't go in, sir. It's dark in there.", hold=1),
 CL("qin_smile"),
 K("没事。灯坏了而已。", "It's fine. It's only a broken light.", hold=1),
 CL("qin_walk"), FX("steps"), WAIT(1.1),
 CL("qin_door", then=("yu_watch", 1.9)), FX("door"), WAIT(.15),
 J("他推开了，四号车厢的门。", "He pushed open the door to car four."), WAIT(.35),
 CL("yu_dark"), FX("powerdown"), WAIT(1.0),
 CL("torch"), FX("metal"), WAIT(.3),
 J("灯，灭了四秒。", "The lights went out for four seconds."), FX("heart"), WAIT(.9),
 CL("cap"), FX("powerup"), MU("tense"),
 J("再亮起来，只剩下一顶帽子。", "When they came back, only his cap was left."),
 CL("cap_hand"),
 J("帽子，还是热的。", "The cap was still warm."),
 CL("tao_scream"),
 T("人呢？！人去哪儿了？！", "Where is he?! Where did he go?!", hold=1),
 CL("c_shen", then=(("c_zhou", .5), ("c_gu", .97), ("c_bei", 1.42), ("c_tao", 1.87))),
 J("我又数了一遍。六个人。", "I counted again. Six."),
 CL("yu_end", then=("rules", 1.3, "insert", dict(focus=1))),
 J("守则第一条，应验了。", "Rule one had come true."), FX("boom"), WAIT(.4),
], mood="mystery")

EP(3, "姐姐的字", "My Sister's Handwriting", "00:09", OLD[3]["tease"], OLD[3]["tease_en"], [
 CL("tao_cry"),
 T("他是不是死了？他是不是死了！", "Is he dead? He's dead, isn't he!", hold=1),
 CL("shen_tao"),
 D("看着我。慢慢呼吸。我是医生，我姓沈。", "Look at me. Breathe slowly. I'm a doctor. My name is Shen.", hold=1),
 CL("shen_order", then=("listen", 1.7)),
 D("从现在起，谁也别单独走动。", "From now on, nobody walks around alone.", hold=1),
 CL("listen2"),
 J("她的声音很稳。所有人，都听她的。", "Her voice was steady. Everyone did as she said."),
 CL("yu_doubt"),
 J("连我，都想听她的。", "Even I wanted to listen to her."), WAIT(.3),
 CL("yu_go"),
 J("我走到那张守则前面。", "I walked up to the sheet of rules."),
 IN("rules", focus=7, then=("yu_read", 1.5)),
 J("这笔字，和我姐姐的，一模一样。", "The handwriting was exactly like my sister's."), FX("hit"), WAIT(.3),
 CL("qing_smile"), MU("sad"),
 J("她叫江晴。晴天的晴。", "Her name is Jiang Qing. Qing, as in clear skies."),
 CL("qing_board"),
 J("三年前的今天，她上了这趟末班车。", "Three years ago today, she got on this last train."),
 CL("gone"),
 J("然后，再也没有回来。", "She never came back."), WAIT(.35),
 CL("police"),
 J("警察说，监控里没有她。", "The police said she wasn't on the cameras."),
 CL("yu_police"),
 J("车上的人都说，没见过她。", "Everyone on board said they never saw her."),
 CL("yu_hands", then=("yu_hold", 1.8)),
 J("一个大活人，就这样，没了。", "A living person, just gone."),
 CL("bei_worry"),
 B("你……没事吧？你的手在抖。", "Are you… all right? Your hands are shaking.", hold=1),
 CL("yu_fine"),
 U("没事。有点冷。", "I'm fine. Just cold.", hold=1),
 CL("bei_coat"),
 B("那……你要不要，穿我的外套？", "Then… do you want my jacket?", hold=1),
 CL("speaker"), FX("chime"), WAIT(.3), MU("tense"),
 PA("各位乘客，晚上好。", "Good evening, passengers."),
 CL("lookup"),
 PA("七号线，末班车，由我为您报站。", "This is the Line 7 last train. I'll be calling your stops."),
 CL("yu_voice"),
 J("这个声音，我听了二十年。", "I had listened to that voice for twenty years."),
 CL("yu_tear"),
 J("是我姐姐。", "It was my sister."), FX("boom"), WAIT(.6),
], mood="mystery")

EP(4, "敲门声", "The Knocking", "00:21", OLD[4]["tease"], OLD[4]["tease_en"], [
 CL("door4", then=("turn", 2.5)), FX("knock"), WAIT(1.0),
 J("零点二十一分。四号车厢里，有声音。", "12:21 a.m. There was a sound in car four."),
 CL("yu_hear"), FX("knock"), WAIT(.9),
 J("三下。停一停。又三下。", "Three knocks. A pause. Three more."),
 CL("bei_knock"),
 B("有人……有人在敲门。", "Someone… someone's knocking.", hold=1),
 CL("gu_shout"),
 G("是那老头吧？叫他滚过来！", "It's that old man! Tell him to get over here!", hold=1),
 CL("zhou_who"),
 Z("要不……谁去看看？", "Maybe… someone should go and look?", hold=1),
 CL("nobody"),
 J("可是，没有一个人，站起来。", "But nobody got up."), FX("knock"), WAIT(.7),
 CL("shen_wind"),
 D("别怕，是风。", "Don't be afraid. It's the wind.", hold=1), WAIT(.3),
 CL("yu_wind"),
 J("隧道里，哪来的风？", "What wind? We were in a tunnel."),
 CL("shen_wind2"),
 D("车一跑，隧道里就有风。很正常的。", "A moving train stirs up wind in the tunnel. It's perfectly normal.", hold=1),
 IN("rules", focus=3, then=("tao_rule", 1.2)),
 T("守则上写了！那不是敲门声，是风！", "It says so in the rules! It isn't knocking, it's the wind!", hold=1),
 CL("relief"),
 J("所有人，都松了一口气。", "Everyone breathed out."),
 CL("yu_calm"),
 J("好像只要有人说是风，那就真的是风。", "As if someone saying it was the wind made it so."),
 CL("bei_ears"),
 B("别敲了……求你，别敲了。", "Stop knocking… please, stop.", hold=1),
 CL("yu_bei"),
 J("他不像是，第一次听见。", "This didn't sound like his first time hearing it."), MU("tense"),
 CL("dark_door"),
 J("敲门声停了。安静，比声音更可怕。", "The knocking stopped. The silence was worse."),
 CL("tao_phone"),
 T("等等。没信号，怎么会有人看直播？", "Wait. There's no signal. How is someone watching my stream?", hold=1),
 CL("tao_stream", over="live"), FX("ding"), WAIT(1.0),
 T("你不是说，我下车了吗？", "“Didn't you say I got off?”", hold=1), FX("hit"),
 CL("tao_end"), WAIT(1.2),
], mood="mystery")

def build(n):
    """then=(name, seconds): cut to another clip that many seconds into the shot; several cuts: ((name, seconds), ..). (name, seconds, "insert", options) cuts to a drawn picture"""
    F = film.build(n); F.clips = f"{film.HERE}/assets/acted/ep{n:02d}"; L = []
    for s in F.shots:
        L.append(s); th = s["o"].get("then") or (); end = s["t"] + s["d"]; th = (th,) if th and isinstance(th[0], str) else th
        for i, (name, at, *x) in enumerate(th):
            L[-1]["d"] = s["t"] + at - L[-1]["t"]; L.append(dict(s, type=x[0] if x else "clip", name=name, t=s["t"] + at, d=end - s["t"] - at, o=x[1] if x else {}))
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
