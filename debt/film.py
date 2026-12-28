"""Renders 第三十笔账 with the film engine of 末班车守则, and its own cast, sound, ledger and look.
python -m debt.film plan 1     how long every clip has to be, in frames
python -m debt.film film 1     the finished episode, from the clips in assets/acted/ep01"""
import functools, importlib.util, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.gfx import *
from engine.scenes import vig
import lasttrain.film
from debt import dsl, inserts, papers, shots, voices, sound, story
HERE = os.path.dirname(os.path.abspath(__file__)); SERIES = "第三十笔账"; TOTAL = 30; GOLD = "#f2c14e"; WOOD = "#24140c"
_s = importlib.util.spec_from_file_location("debt.engine", lasttrain.film.__file__); E = importlib.util.module_from_spec(_s); _s.loader.exec_module(E)          # a second copy of the engine, so both series can be loaded at once

LABEL = dict(su="苏棠", lu="陆小舟", han="韩屹", luo="罗婶", unc="叔叔", ma="马师傅", guest="客人", guest2="街坊", fang="方晴", he="贺文昌", ding="丁伯", dad="苏长庚", chen="苏晨", kid="孩子", cop="警察")
def label(who, n): return "外卖骑手" if who == "lu" and n < 5 else LABEL[who]

def board(c, x, y, w, h):
    """a lacquered shop sign"""
    rrect(c, x, y, w, h, 14, skia.Paint(Shader=lin(0, y, 0, y + h, [(0, "#3a2114"), (.5, WOOD), (1, "#170c07")]), AntiAlias=True)); rrect(c, x + 9, y + 9, w - 18, h - 18, 9, fill(GOLD, .75, stroke=3))
@functools.lru_cache(4)
def titleimg(n):
    ep = dsl.EPISODES[n]; sz = min(118, 118 * 660 / tw(ep["title"], "serif", 118))
    def f(c):
        c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 420, [(0, ("#0b0705", 0)), (.35, ("#0b0705", .55)), (.8, ("#0b0705", .55)), (1, ("#0b0705", 0))])))
        board(c, 60, 100, 960, 220); circ(c, 176, 210, 72, fill("#a33226")); text(c, f"{n:02d}", 176, 238, "black", 78, "#fff3dc", align="c"); text(c, ep["title"], 286, 204 + sz * .20, "serif", sz, GOLD); text(c, f"第{n}集 · {SERIES}", 288, 288, "med", 36, "#d9c4a0")
    return layer(f, W, 420)
@functools.lru_cache(2)
def tagimg(hhmm, past, colon):
    def f(c): w = tw(SERIES, "serif", 34) + 44; rrect(c, 60, 10, w, 58, 10, fill(WOOD, .78)); rrect(c, 64, 14, w - 8, 50, 8, fill(GOLD, .5, stroke=2)); text(c, SERIES, 82, 51, "serif", 34, "#ffe9bd")
    return layer(f, W, 80)
def tally(c, y, n, t, a=1.0):
    """thirty debts, one per episode, struck off one by one"""
    for i in range(30):
        x, yy = 135 + (i % 15) * 58, y + (i // 15) * 74; rrect(c, x - 21, yy - 26, 42, 52, 6, fill("#efe0bd" if i < n else "#4b382a", a)); u = 1 if i < n - 1 else ease((t - .5) / .3) if i == n - 1 else 0
        if u: c.drawLine(x - 17, yy + 17, x - 17 + 34 * u, yy + 17 - 34 * u, fill("#a33226", a, stroke=7))
def endcard(c, F, t):
    n = F.n; c.drawPaint(fill("#0f0906")); glow(c, 540, 640, 760, "#ffb65a", .13); a = lambda d, k=.35: min(1, max(0, (t - d) / k))
    if n == TOTAL: text(c, "账清了", 540, 700, "serif", 170, GOLD, a(.1, .8), align="c"); text(c, SERIES + " · 全剧终", 540, 830, "serifm", 60, "#e9dfd0", a(.6, .6), align="c"); tally(c, 1100, 30, t, a(.5)); return
    nx = dsl.EPISODES[n + 1]; text(c, "下一集", 540, 420, "serifm", 60, "#d9c4a0", a(.1), align="c"); ls = E.balance(nx["title"], "serif", 132, 800); h = 170 * len(ls) + 90; board(c, 80, 480, 920, h)
    for i, l in enumerate(ls): text(c, l, 540, 480 + 45 + 126 + i * 170, "serif", 132, GOLD, a(.3), align="c")
    tally(c, 480 + h + 110, n, t, a(.5))
    for i, l in enumerate(E.balance(F.ep["tease"], "serif", 62, 900)): text(c, l, 540, 480 + h + 340 + i * 88, "serif", 62, "#f4e8d2", a(.95), align="c")
E.EPISODES, E.HERE, E.SERIES, E.FPS, E.INS, E.sound, E.label, E.titleimg, E.tagimg, E.endcard, E.AMBER = dsl.EPISODES, HERE, SERIES, 24, inserts.INS, sound, label, titleimg, tagimg, endcard, GOLD
E.KEY = re.compile(r"(第[一二三四五六七八九十]+笔|二十九[个碗味笔]+|统一社会信用代码|八万[块]?|十二个座位|账，?对了|别告诉他爸|不是你放的|账，?清了|三百个碗|没有放火|电炉子?|断的?电|停电通知|手术费?|东门市场|一句实话|苏记面馆|三十笔账|两百家|三块八|五千万|我儿子|逃出来|罗桂兰|三十万|那面墙|同一天|十七年|不是棠|苏长庚|八点半|封口费|着的火|小年夜|是冷的|三钱八|贺文昌|一碗面|一辈子|没穿鞋|我在场|八个字|锁着的|五十万|你儿子|那本账|五百万|香精|裁掉|腰上|真相|棉鞋|顺序|九点|六点|四块|签字|失火|秘方|荜拨|实话|老姜|朝北|大门|脸面|铁链|陈皮|是汤|伪造|着火|账本|锤子|钥匙|房本|韩屹|直播|三天|空的|苏晨|证据|方晴|查账|疤|汤|盐)")
_clock = E.build
def build(n):
    """then=(name, seconds): cut to another clip that many seconds into the shot; several cuts: ((name, seconds), ..). (name, seconds, "insert", options) cuts to a drawn picture"""
    F = _clock(n); F.clock = [(0, "00:00")]; F.clips = f"{HERE}/assets/acted/ep{n:02d}"; F.clips = F.clips if os.path.isdir(F.clips) else f"{HERE}/assets/acted/shared"; out = []
    F.fx = [(t, "thump" if x == "tick" and t > F.end else x, g) for t, x, g in F.fx if not (x == "chime" and t > F.end)]          # the end card strikes off a debt instead of chiming like a train
    for s in F.shots:
        out.append(s); th = s["o"].get("then") or (); end = s["t"] + s["d"]; th = (th,) if th and isinstance(th[0], str) else th
        for name, at, *x in th: out[-1]["d"] = s["t"] + at - out[-1]["t"]; out.append(dict(s, type=x[0] if x else "clip", name=name, t=s["t"] + at, d=end - s["t"] - at, o=x[1] if x else {}))
    seen = {}
    for s in out:          # a picture that comes back often was filmed more than once: another episode, another take
        if s["type"] == "clip":
            k = VARIANTS.get(s["name"], 1)
            if k > 1 and n > 1: v = s["o"]["take"] - 1 if s["o"].get("take") else PLACES[s["name"]](n) if s["name"] in PLACES else (n + seen.get(s["name"], 0)) % k; seen[s["name"]] = seen.get(s["name"], 0) + 1; s["name"] += str(v + 1) if v and any(os.path.exists(f"{d}/{s['name']}{v + 1}.mp4") for d in (F.clips, f"{HERE}/assets/acted/shared")) else ""          # a second take that is not filmed yet: the first one stands in
            if v_start(s): s["o"] = dict(s["o"], start=0)
            s["clip"] = s["name"]
            if not os.path.exists(f"{F.clips}/{s['name']}.mp4") and os.path.exists(f"{HERE}/assets/acted/shared/{s['name']}.mp4"): s["name"] = f"../shared/{s['name']}"
    F.shots = [q for s in out for q in speak(angles(F, s) if n > 1 else [s], n)]
    F.fx += [(s["t"] + (f - s["o"].get("start", 0)) / E.FPS, x, g) for s in F.shots if s["type"] == "clip" for f, x, g in HITS.get(s.get("clip"), ()) if 0 <= f - s["o"].get("start", 0) < s["d"] * E.FPS]; return F
HITS = dict(hammer=((18, "bang", .8), (42, "bang", .9), (66, "bang", 1.)))          # sounds that belong to a frame of a clip: every blow of the hammer
def speak(Q, n):
    """a line begins just before the actor's first word, as far as the clip is long enough (onset.json, measured on the finished clips)"""
    global ONSET
    if ONSET is None: f = f"{HERE}/assets/acted/shared/onset.json"; ONSET = json.load(open(f)) if os.path.exists(f) else {}
    q = Q[0]
    if n < 10 or len(Q) > 1 or q["type"] != "clip" or q["o"].get("start") or q["clip"] not in ONSET: return Q
    at, L = ONSET[q["clip"]]; f = int(q["d"] * E.FPS) + 3; k = min(at - 3, min(L, CUTS.get(q["clip"], 9999)) - f); return [dict(q, o=dict(q["o"], start=k))] if k > 1 else Q
ONSET = None
LONG, TAKE = 88, 72
def angles(F, s):
    """a line longer than one take is cut like an editor would: the same moment again from closer, the cut between two captions"""
    f = int(s["d"] * E.FPS); o = s["o"]
    if s["type"] == "clip" and not o.get("start") and f > CUTS.get(s["clip"], 999): d = CUTS[s["clip"]] / E.FPS; return [dict(s, d=d, o=dict(o, start=0)), dict(s, t=s["t"] + d, d=s["d"] - d, o=dict(o, start=CUTS[s["clip"]], zoom=1.24))]
    if s["type"] != "clip" or f + o.get("start", 0) <= LONG or s["clip"] in WIDE: return [s]
    k = -(-f // (TAKE - 2)); cuts = [s["t"]]
    for i in range(1, k): w = s["t"] + s["d"] * i / k; c = [a for a, *_ in F.caps if abs(a - w) < .7 and w - cuts[-1] > 1]; cuts.append(min(c, key=lambda a: abs(a - w)) if c and k == 2 else w)
    cuts.append(s["t"] + s["d"]); out = []
    for i in range(k): d = cuts[i + 1] - cuts[i]; q = int(d * E.FPS) + 2; out.append(dict(s, t=cuts[i], d=d, o=dict(o, start=max(0, TAKE - q) if i % 2 else 0, zoom=1.24 if i % 2 else 1)))
    return out
WIDE = {n for n, x in shots.SHOTS.items() if not x[2]}          # places and crowds: there is nobody to cut closer to
PLACES = dict(lu_say=lambda n: 0 if n == 5 else 1)          # these takes belong to a place: he stands in the rainy street only in episode 5
CUTS = dict(crowd_laugh=47)          # clips made of two good stretches of a take: the second one, from this frame on, is shown closer
FOCUS = dict(crowd_laugh=(436, 740))          # clip -> centre of the face in it, for the closer cut; 540, 700 if it is not listed
_clip = E.clip
def clip(c, F, s, lt):
    z = s["o"].get("zoom", 1)
    if z == 1: return _clip(c, F, s, lt)
    x, y = FOCUS.get(s["clip"], (540, 700)); x = min(max(x, 540 / z), 1080 - 540 / z); y = min(max(y, 760 / z), 1920 - 1160 / z); c.save(); c.translate(540, 760); c.scale(z, z); c.translate(-x, -y); _clip(c, F, s, lt); c.restore()
E.clip = clip
E.NOTAG = ("insert",)          # the label would cover the first words of a document
VARIANTS = dict(su_say=3, su_firm=3, su_hear=2, su_tear=2, su_smile=2, su_shock=2, su_led=2, lu_say=2, lu_serious=3, lu_smile=2, luo_say=2, luo_tear=2, luo_hear=2, unc_smile=2, han_say=2)
def v_start(s):
    """a second look at the same picture starts later in it, unless it is another take anyway"""
    return VARIANTS.get(s["name"].rstrip("0123456789"), 1) > 1 and s["o"].get("start") and not s["o"].get("keep")          # keep=1: really from there on
def plan(n):
    """clip name -> frames needed, rounded up to what the generator makes (4k + 1)"""
    out = {}
    for s in build(n).shots:
        if s["type"] == "clip": f = int(s["d"] * E.FPS) + 3 + s["o"].get("start", 0); out[s["clip"]] = max(out.get(s["clip"], 0), -(-(f - 1) // 4) * 4 + 1)
    return out
if __name__ == "__main__":
    import time
    for n in [int(a) for a in sys.argv[2:]]:
        if sys.argv[1] == "plan": p = plan(n); print(n, p, sum(p.values()))
        else: t0 = time.time(); T = E.render(n, F=build(n), d=f"{HERE}/episodes"); print(f"ep{n:02d} {T:.1f}s in {time.time() - t0:.0f}s", flush=True)
