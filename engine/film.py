"""Turns a screenplay into a timed shot list, a mix, subtitles and frames."""
import re, os, sys, json, subprocess, functools, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
import story.all
from engine.dsl import EPISODES
from engine import tts, audio
from engine.gfx import *
from engine.photo import figure, grain, closer
from engine.scenes import scene, backdrop, LIGHT, rain, vig
from engine.inserts import INS
from engine.ui import UIS, big, avatar, NAME
FPS = 30; SERIES = "23:59的我"; TOTAL = 30; MINLEN = 62.0
MINDUR = dict(scene=1.25, insert=1.15, ui=1.0, face=.5, big=.9)
storyday = lambda n: 30 if n == 29 else n          # episodes 29 and 30 are both the last night
RAINY = {"bedroom", "reservoir", "car"}

# ------------------------------------------------------------------ captions
def chunks(s, lim=12):
    parts = re.findall(r"[^，。！？、；：…]+[，。！？、；：…]*|[，。！？、；：…]+", s); out = []
    for p in parts:
        if len(p.strip("，。、；：")) > lim + 1:
            import jieba; acc = ""
            for w in jieba.cut(p):
                if len(acc) + len(w) > max(6, math.ceil(len(p) / 2)) and w not in "，。！？、；：…": out.append([acc, 0]); acc = w
                else: acc += w
            out.append([acc, 1])
        elif out and out[-1][1] == 1 and out[-1][0][-1] in "，、：" and len(out[-1][0]) + len(p.strip("，。、；：")) <= lim: out[-1][0] += p
        else: out.append([p, 1])
    w = [sum(1.0 if c not in "，。！？、；：…" else (1.3 if c in "，、：" else 2.0) for c in p) for p, _ in out]; W_ = sum(w); r = []; a = 0
    for (p, _), x in zip(out, w): r.append((p.strip("，。、；： "), a / W_, (a + x) / W_)); a += x
    return [x for x in r if x[0]]
KEY = re.compile(r"(23:59|23:58|二十三点五十[八九]分|二十三点|五十[八九]分|第?三十一?天零?点?|三十天|八百万|一千二百万|一年前|阿屿|梦游|铁盒子|枣树下?|青石水库|安神茶|八个月|四个月|一米六二|一米八|八百万|程序员|许曼|第三十天|六年|水库|录音笔)")
@functools.lru_cache(256)
def capimg(s, who):
    size = 68
    while tw(s, "black", size) > 940: size -= 2
    w = tw(s, "black", size)
    def f(c):
        x0 = 540 - w / 2; 
        for mode in (0, 1):
            x = x0
            for i, run in enumerate(KEY.split(s)):
                if not run: continue
                if mode == 0: text(c, run, x, 150, "black", size, paint=fill("#050a0c", .92, stroke=15)); text(c, run, x, 156, "black", size, paint=fill("#000000", .5, stroke=20, blur=8))
                else: text(c, run, x, 150, "black", size, AMBER if i % 2 else "#ffffff")
                x += tw(run, "black", size)
        if who: lw = tw(who, "bold", 36); rrect(c, 540 - lw / 2 - 24, 14, lw + 48, 58, 29, fill("#0a1214", .72)); text(c, who, 540, 56, "bold", 36, AMBER, align="c")
    return layer(f, 1080, 200)

# ------------------------------------------------------------------ timeline
class Film: pass
def build(n, g=1.0):
    ep = EPISODES[n]; F = Film(); F.ep, F.n = ep, n; T = 0.0; F.gaps = 0.0; F.shots, F.voices, F.fx, F.music, F.caps, F.subs, F.punch = [], [], [], [], [], [], []; bg = "bedroom"; flip = 0; items = []; conv = {}
    F.music.append((0, ep["mood"]))
    def shot(**k):
        nonlocal T
        k.pop("t", None)
        if F.shots:
            p = F.shots[-1]; T = max(T, p["t"] + MINDUR[p["type"]] * (.6 if p.get("cont") else 1)); p["d"] = T - p["t"]
        F.shots.append(dict(t=T, **k)); return F.shots[-1]
    def chatshot(**o):
        nonlocal items, conv
        if o.get("fakelog"): items = [dict(zh=z, t0=-9) for z in ("你终于知道他是谁了。", "明晚10点，一个人去青石水库。")]; conv = dict(day=15, time="23:58", phone="new", who="me")
        elif not o.get("keep"): items = []; conv = dict(day=storyday(n) - (1 if o.get("back") else 0), time=o.get("time", "23:59"), who=o.get("who", "me"), phone=o.get("phone"))
        if o.get("who") == "other": conv["label"] = "第1天  23:59"
        items = [dict(i, t0=-9) for i in items]; return shot(type="ui", name="chat", o=dict(conv, items=items, replies=[], zoomtime=o.get("zoomtime")))
    ischat = lambda: F.shots and F.shots[-1].get("name") == "chat" and not F.shots[-1]["o"].get("zoomtime")
    for b in ep["beats"]:
        k = b["k"]
        if k == "bg": bg = b["name"]
        elif k == "wait": T += b["s"]
        elif k == "music": F.music.append((T, b["name"]))
        elif k == "fx":
            if b["name"] == "rain": continue
            F.fx.append((T, b["name"], b["gain"])); 
            if b["name"] in ("hit", "boom", "glass"): F.punch.append((T, 1.0 if b["name"] != "boom" else .5))
        elif k == "shot":
            o = {a: v for a, v in b.items() if a not in ("k", "type", "name")}; ty = b["type"]
            if ty == "ui" and b["name"] == "chat": chatshot(**o)
            elif ty == "ui" and b["name"] == "typing": items = [dict(i, t0=-9) for i in items]; shot(type="ui", name="chat", o=dict(conv, items=items, replies=[], typing=1))
            elif ty == "ui":
                if b["name"] == "lock" and "day" in o: o["dayl"] = o.pop("day")
                if b["name"] == "call": first = next((p["t"] for p in F.shots if p.get("name") == "call" and p["o"].get("who") == o.get("who")), T); o["since"] = T - first          # the call timer keeps running across cutaways
                shot(type="ui", name=b["name"], o=dict(o, day=storyday(n) + (1 if o.get("time") == "00:00" else 0)))
                if b["name"] == "code": F.fx.append((T + .3, "typing", .6))
            elif ty == "big": shot(type="big", o=dict(zh=b["zh"])); F.subs.append((T, T + 1.4, b["zh"].replace("\n", ""), b["en"]))
            elif ty == "face": shot(type="face", who=b["who"], e=b["e"], bg=b.get("bg", bg), o=o, vo=True)
            else: shot(type=ty, name=b["name"], o=o)
        elif k == "reply":
            if not ischat(): chatshot(keep=1)
            s = F.shots[-1]; d = .5 + .075 * len(b["zh"]); F.fx.append((T, "typing", .8 * min(1, d))); s["o"]["replies"].append(dict(zh=b["zh"], t0=T - s["t"], t1=T + d - s["t"])); T0 = T; T += d; items.append(dict(zh=b["zh"], t0=T - s["t"], out=True)); F.fx.append((T - .1, "send", .8)); F.subs.append((T0, T + .9, b["zh"], b["en"])); T += .75
        elif k == "line":
            who, a = b["who"], tts.synth(b["who"], tts.spoken(b)); d = len(a) / tts.SR; vo = b.get("vo")
            if b.get("msg") and not b.get("nobub"):
                if not ischat(): chatshot(keep=1)
                s = F.shots[-1]
                if len(items) and items[-1]["t0"] > 0: T += .12
                items.append(dict(zh=b["zh"], t0=T - s["t"])); F.fx.append((T, "ding", .7)); F.voices.append((T + .22, a, "past" if who == "past" else "call", 1.0)); F.subs.append((T, T + .22 + d, b["zh"], b["en"])); T += .22 + d + .34 * g; F.gaps += .34; continue
            face = b.get("face") or (who if (b.get("e") and not b.get("hold")) else None)
            if face and not b.get("hold"):
                bg = b.get("bg", bg); p = F.shots[-1] if F.shots else None; same = p and p["type"] == "face" and p["who"] == face and p["bg"] == bg; flip = (flip + 1) if not same else flip
                shot(type="face", who=face, e=b.get("e", "calm"), bg=bg, o=b, vo=bool(vo) or face != who, tight=(0 if p.get("tight") else 1) if same else (2 if b.get("glare") and b.get("e") == "cold" else 0), flip=flip % 2, cont=1)
            elif b.get("hold") and b.get("e") and F.shots[-1]["type"] == "face" and F.shots[-1]["who"] == who and (F.shots[-1]["e"] != b["e"] or b.get("glare")):
                p = F.shots[-1]; shot(type="face", who=who, e=b["e"], bg=p["bg"], o=b, vo=bool(vo), tight=(2 if b.get("glare") or b["e"] == "cold" else 1) if not p.get("tight") else 0, flip=p.get("flip", 0), cont=1)
            else:
                p = F.shots[-1]
                if p["type"] in ("face", "scene") and p.get("lines", 0) >= 1 and T - p["t"] > 1.3:          # keep the picture moving: re-cut on each new line
                    q = {a: v for a, v in p.items() if a not in ("t", "d", "lines")}; q.update(cont=1, off=p.get("off", 0) + T - p["t"])
                    if p["type"] == "face": q.update(tight=((2 if p["e"] in ("cold", "fear", "shock", "cry") or b.get("glare") else 1) if not p.get("tight") else 0)); q["vo"] = p["vo"] if vo or p["who"] != who else False; q["o"] = dict(p["o"], glare=b.get("glare", 0))
                    else: q.update(punch=(p.get("punch", 0) + 1) % 3)
                    shot(**q)
            s = F.shots[-1]; s["lines"] = s.get("lines", 0) + 1
            if s["type"] == "face" and not vo and s["who"] == who: s["vo"] = False
            T += .06; kind = "past" if who == "past" else "radio" if b.get("radio") else "call" if (s.get("name") in ("call", "panel") and who not in ("wan",)) else "dry"
            if s.get("name") == "call" and who == "wan" and s["o"].get("state") != "old": kind = "dry"
            F.voices.append((T, a, kind, .72 if b.get("quiet") else 1.0)); label = None if vo else ("一年前的我" if n >= 19 else "我") if who == "past" else ("林晚" if who == "wan" else NAME[who])
            if who == "yuan" and n >= 24: label = "周屿"
            if who == "xuman" and n < 23: label = "许医生"
            if n == 23 and b.get("radio"): label = "录音"
            for tx, u, v in chunks(b["zh"]): F.caps.append((T + u * d, T + v * d, tx, label))
            F.subs.append((T, T + d, b["zh"], b["en"])); gp = .42 if b["zh"].rstrip("」").endswith(("…", "。", "？", "！")) else .28; T += d + gp * g; F.gaps += gp
    T += .45; F.shots[-1]["d"] = T - F.shots[-1]["t"]; F.end = T; card = 3.4 if n < TOTAL else 7.5
    F.fx += [(T, "whoosh", 1.0), (T + .55, "tick", 1.4), (T + .62, "boom", .7)] if n < TOTAL else [(T + .3, "ding", .6)]; F.shots.append(dict(type="end", t=T, d=card, o={})); F.T = T + card
    if g == 1.0 and F.T < MINLEN: return build(n, min(2.0, 1.001 + (MINLEN - F.T) / F.gaps))          # breathe between lines rather than fall under a minute
    F.rains = []
    for s in F.shots:
        nm = s.get("bg") if s["type"] == "face" else s.get("name"); o = s["o"]; g = 0
        if nm in RAINY - {"bedroom"} and s["type"] in ("scene", "face"): g = .10 if nm == "reservoir" else .06
        if nm in ("rail", "mirror"): g = .06
        if g:
            if F.rains and abs(F.rains[-1][1] - s["t"]) < .01 and F.rains[-1][2] == g: F.rains[-1][1] = s["t"] + s["d"]
            else: F.rains.append([s["t"], s["t"] + s["d"], g])
    # loudness envelope per frame for lip-sync and call waveforms
    N = int(F.T * FPS) + 2; F.lv = np.zeros(N); F.spk = [None] * N; hop = tts.SR // FPS; vi = 0
    for (t, a, kd, g) in F.voices:
        f0 = int(t * FPS)
        for i in range(len(a) // hop):
            if f0 + i < N: F.lv[f0 + i] = np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) / .15
    return F

# ------------------------------------------------------------------ frames
def speech(F, fr):
    """mouth position 0..4 from the voice envelope: quick to open, slower to close, with a rounded shape now and then"""
    lv = F.lv; g = lambda i: float(lv[min(max(i, 0), len(lv) - 1)]); v = max(g(fr + 1), .72 * g(fr), .40 * g(fr - 1)); o = 0 if v < .10 else min(3.0, .55 + 2.1 * (v - .10) ** .8)
    k = (fr // 5) * 7919 % 11                                                   # a new shape about every syllable
    if k in (2, 7) and .9 < o < 2.2: return 4.0
    return min(2.5, o * (.72 + .04 * k))
def wob(t, seed, f=1.0): return .55 * math.sin(t * .83 * f + seed) + .30 * math.sin(t * 1.47 * f + seed * 2.3) + .15 * math.sin(t * 2.9 * f + seed * 4.1)
def face(c, F, s, t, fr):
    bgn = s["bg"]; key, amb, side, hard = LIGHT[bgn]; o = s["o"]; u = t / max(.1, s["d"]); sd = side * (-1 if s.get("flip") else 1); T = s["t"] + t; who, e = s["who"], s["e"]; sid = sum(map(ord, who)) % 7
    if e in ("cold", "fear", "shock"): hard = min(.8, hard + .14)
    z = 1.04 + .05 * u; c.save(); c.translate(540, 760); c.scale(z, z); c.translate(-540 + (10 * u + 5 * wob(T, 1, .6)) * sd, -760 + 4 * wob(T, 3, .6)); c.drawImage(backdrop(bgn), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
    if o.get("police"): on = math.sin(T * 9) > 0; glow(c, 100 if on else 980, 700, 900, RED if on else "#2f6bff", .5)
    m = 0.0 if s["vo"] else speech(F, fr); talk = min(1, m / 2)
    bt = (T + sid * .43) % (2.6 + .9 * math.sin(int(T / 3.1) * 1.7 + sid)); bl = 0 if e in ("shock", "sleep") or bt > .24 else math.sin(math.pi * bt / .24) ** .7
    tg = int(s.get("tight") or 0); z = (1.02, 1.30, 1.78)[tg] + (.045, .05, .09)[tg] * u; z *= closer(who) if not tg else 1; ox = (46, 16, -20)[tg] * sd * (-1 if who == "wan" else 1) + 10 * u; oy = (712, 735, 790)[tg]
    jit = 2.0 * math.sin(t * 41) if e in ("fear", "shock") else 0; amp = 1.25 if e in ("fear", "cry") else .55 if e in ("cold", "sleep") else 1
    turn = dict(yaw=amp * wob(T, sid) + .5 * talk * math.sin(T * 5.1), nod=amp * .8 * wob(T, sid + 2) + 1.0 * talk * math.sin(T * 6.7 + 1), tilt=amp * .7 * wob(T, sid + 4, .8), breath=math.sin(T * (2.9 if e in ("fear", "shock", "cry") else 1.7)))
    gl = ease((t - min(.55, s["d"] * .3)) / .28) if o.get("glare") else 0
    c.save(); c.translate(540 + ox + jit + 5 * wob(T, 5, .5), oy + 4 * wob(T, 6, .5)); c.scale(z, z); figure(c, who, e, m, bl, max(0, gl), T, key=key, amb=amb, side=sd, hard=hard, police=1 if o.get("police") else 0, **turn); c.restore()
    if bgn in ("reservoir",): RAINFG(c, T)
    rect(c, 0, 1160, W, 760, skia.Paint(Shader=lin(0, 1160, 0, 1920, [(0, ("#04090b", 0)), (.36, ("#04090b", .52)), (1, ("#04090b", .93))])))
RAINFG = rain(120, a=.30)

def balance(s, f, size, maxw):
    if tw(s, f, size) <= maxw: return [s]
    cut = [i + 1 for i, ch in enumerate(s[:-1]) if ch in "，。！？："] or list(range(3, len(s) - 2)); i = min(cut, key=lambda k: abs(tw(s[:k], f, size) - tw(s[k:], f, size))); a, b = s[:i], s[i:]
    return balance(a, f, size, maxw) + balance(b, f, size, maxw)
def endcard(c, F, t):
    n = F.n; c.drawPaint(fill("#0a1114")); glow(c, 540, 700, 1000, "#2f746c", .20)
    if n == TOTAL:
        a = lambda d: min(1, max(0, (t - d) / .6)); text(c, "全剧终", 540, 560, "serif", 150, BONE, a(.1), align="c", track=24); text(c, SERIES, 540, 670, "serifm", 60, AMBER, a(.5), align="c")
        rect(c, 440, 760, 200, 3, fill(BONE, .4 * a(1))); L = ["如果你正在经历控制、威胁或伤害，", "请告诉一个你信任的人。"]; [text(c, l, 540, 880 + i * 80, "med", 50, BONE, a(1.2), align="c") for i, l in enumerate(L)]
        text(c, "中国大陆  报警 110 · 妇女维权 12338", 540, 1100, "bold", 44, AMBER, a(1.8), align="c"); text(c, "其他地区请联系当地求助热线", 540, 1170, "reg", 40, "#a9c0c1", a(1.8), align="c"); text(c, "你不是一个人。", 540, 1330, "serif", 72, BONE, a(2.6), align="c"); return
    u = eio((t - .45) / .32); old, new = (31 - n, 30 - n) if n < 29 else (1, 1); unit = "天" if n < 29 or u < .5 else "分钟"; text(c, "还剩", 540, 420, "serifm", 70, BONE, .9, align="c")
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 450, W, 470)); [text(c, str(v), 540, 850 + dy, "serif", 460, RED, align="c") for v, dy in ((old, -480 * u), (new, 480 * (1 - u)))]; c.restore(); text(c, unit, 540, 1010, "serifm", 70, BONE, .9, align="c")
    a = min(1, max(0, (t - .9) / .3)); rrect(c, 540 - 92, 1090, 184, 62, 31, fill(AMBER, a)); text(c, "下一集", 540, 1135, "bold", 40, "#17110a", a, align="c"); L = balance(F.ep["tease"], "serif", 68, 900); [text(c, l, 540, 1260 + i * 92, "serif", 68, BONE, a, align="c") for i, l in enumerate(L)]; text(c, SERIES, 540, 1560, "serifm", 40, "#7f9a9b", a, align="c")

@functools.lru_cache(4)
def titleimg(n):
    ep = EPISODES[n]; w1 = tw(ep["title"], "serif", 104); sz = 104 * 900 / w1 if 900 < w1 < 1060 else 104; L = wrap(ep["title"], "serif", sz, 902)          # just too long for a line: shrink rather than leave one character behind
    def f(c):
        h = 96 + len(L) * 124; c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 520, [(0, ("#04090b", 0)), (.35, ("#04090b", .55)), (.8, ("#04090b", .55)), (1, ("#04090b", 0))])))
        y = 120; rect(c, 80, y, 12, h - 20, fill(RED)); text(c, f"第{n}集", 124, y + 52, "bold", 50, AMBER); text(c, SERIES, 124 + tw(f"第{n}集", "bold", 50) + 26, y + 50, "serifm", 42, BONE, .75); [text(c, l, 120, y + 172 + i * 124, "serif", sz, BONE) for i, l in enumerate(L)]
    return layer(f, W, 540)
@functools.lru_cache(8)
def tagimg(pre, num, post):
    def f(c):
        rrect(c, 60, 10, tw(SERIES, "serif", 34) + 40, 58, 12, fill("#0a1214", .55)); text(c, SERIES, 80, 51, "serif", 34, BONE)
        if num: w = tw(pre, "bold", 34) + tw(num, "black", 42) + tw(post, "bold", 34) + 52; x = 1020 - w; rrect(c, x, 10, w, 58, 12, fill("#0a1214", .55)); text(c, pre, x + 18, 51, "bold", 34, BONE); x2 = x + 24 + tw(pre, "bold", 34); text(c, num, x2, 54, "black", 42, AMBER if num == "31" else RED); text(c, post, x2 + tw(num, "black", 42) + 6, 51, "bold", 34, BONE)
    return layer(f, W, 80)
def tag(F, t):
    if F.n < TOTAL: return ("还剩", str(31 - storyday(F.n)), "天")
    at = lambda k: next(s["t"] for s in F.shots if k(s))
    return ("最后", "1", "分钟") if t < at(lambda s: s["o"].get("time") == "00:00") else ("第", "31", "天") if t < at(lambda s: s.get("name") == "code") else ("", "", "")

def frame(c, F, fr, clean=False):
    t = fr / FPS; s = next((x for x in reversed(F.shots) if x["t"] <= t + 1e-6), F.shots[0]); lt = t - s["t"]; c.save()
    for pt, g in F.punch:
        if 0 <= t - pt < .34:
            k = (1 - (t - pt) / .34) ** 2 * g; z = 1 + .045 * k; c.translate(540 + 15 * k * math.sin(t * 95), 800 + 11 * k * math.cos(t * 83)); c.scale(z, z); c.translate(-540, -800)
    ty = s["type"]; c.save()
    if ty == "scene": o = s["o"]; q = scene(s["name"], o.get("fig"), bool(o.get("day")), bool(o.get("warm")), bool(o.get("dark"))); pz = (1, 1.34, 1.14)[s.get("punch", 0)]; fx_, fy_ = q.focus; c.translate(540, 800); c.scale(pz, pz); c.translate(-min(max(540 + (fx_ - 540) * (pz - 1) * 1.2, 540 / pz), 1080 - 540 / pz), -min(max(800 + (fy_ - 800) * (pz - 1) * .9, 800 / pz), 1920 - 1120 / pz)); q.draw(c, lt + s.get("off", 0) * .25, s["d"] + s.get("off", 0) * .25)
    elif ty == "insert": INS[s["name"]](c, lt, s["o"])
    elif ty == "ui": (UIS[s["name"]](c, lt, s["o"], min(1.2, F.lv[min(fr, len(F.lv) - 1)])) if s["name"] == "call" else UIS[s["name"]](c, lt, s["o"]))
    elif ty == "big": big(c, lt, s["o"])
    elif ty == "face": face(c, F, s, lt, fr)
    else: endcard(c, F, lt)
    c.restore(); c.restore()
    if ty in ("scene", "insert", "face"): grain(c, fr)
    if ty == "end":
        if F.T - t < .12: c.drawPaint(fill("#000000", 1 - (F.T - t) / .12))
        return
    if clean: return
    c.drawImage(tagimg(*tag(F, t)), 0, 128)
    if t < 3.0: a = min(1, t / .18) * min(1, (3.0 - t) / .3); c.drawImage(titleimg(F.n), 0, 900 - 0 + 30 * (1 - ease(t / .3)), skia.SamplingOptions(), skia.Paint(Alphaf=a))
    for a, b, tx, who in F.caps:
        if a <= t < b + .10 and not any(a2 <= t < b2 + .10 and a2 > a for a2, b2, _, _ in F.caps):
            z = .93 + .07 * ease((t - a) / .10); c.save(); c.translate(540, 1420); c.scale(z, z); c.translate(-540, -1420); c.drawImage(capimg(tx, who), 0, 1290, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore(); break

def srt(F, path, lang):
    f = lambda t: f"{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t)%60:02d},{int(t*1000)%1000:03d}"; S = sorted(F.subs)
    with open(path, "w") as fh:
        for i, (a, b, zh, en) in enumerate(S): b = min(b + .25, S[i + 1][0] - .02) if i + 1 < len(S) else b + .25; fh.write(f"{i+1}\n{f(a)} --> {f(max(b, a + .4))}\n{zh if lang == 'zh' else en}\n\n")

def mixdown(F):
    """Mix, encode to AAC, and lower the limiter ceiling until the encoded true peak is under -1 dBTP."""
    import soundfile as sf
    os.makedirs(f"{ROOT}/build/wav", exist_ok=True); wav = f"{ROOT}/build/wav/ep{F.n:02d}.wav"; m4a = wav[:-3] + "m4a"; pk = .82
    for _ in range(6):
        sf.write(wav, audio.mix(F.T, F.voices, F.fx, F.music, F.rains, pk), audio.SR, subtype="FLOAT"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "aac", "-b:a", "192k", m4a], check=True)
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", m4a, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
        if tp <= -1: break
        pk *= 10 ** (-(tp + 1.3) / 20)
    return m4a
def remux(n, out="episodes"):
    """Replace only the sound of an already rendered episode."""
    F = build(n); m = mixdown(F); mp4 = f"{ROOT}/{out}/ep{n:02d}.mp4"; tmp = mp4 + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-i", m, "-map", "0:v", "-map", "1:a", "-map_metadata", "0", "-c", "copy", "-movflags", "+faststart", tmp], check=True); os.replace(tmp, mp4)

def render(n, out="episodes", crf=21, preset="medium"):
    F = build(n); wav = mixdown(F)
    d = os.path.join(ROOT, out); os.makedirs(d + "/subtitles", exist_ok=True); srt(F, f"{d}/subtitles/ep{n:02d}.zh.srt", "zh"); srt(F, f"{d}/subtitles/ep{n:02d}.en.srt", "en"); mp4 = f"{d}/ep{n:02d}.mp4"
    arr = np.zeros((H, W, 4), np.uint8); sfc = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType); c = sfc.getCanvas()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-threads", "2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-shortest", "-movflags", "+faststart", "-metadata", f"title={SERIES} 第{n}集 {F.ep['title']}", mp4], stdin=subprocess.PIPE)
    for fr in range(int(F.T * FPS)): c.save(); c.clear(skia.ColorBLACK); frame(c, F, fr); c.restore(); sfc.flushAndSubmit() if hasattr(sfc, "flushAndSubmit") else None; p.stdin.write(arr.tobytes())
    p.stdin.close(); assert p.wait() == 0; return n, F.T

if __name__ == "__main__":
    import time
    if "--audio" in sys.argv: sys.argv.remove("--audio"); [remux(int(a)) for a in sys.argv[1:]]; sys.exit()
    for a in sys.argv[1:]: t0 = time.time(); n, T = render(int(a)); print(f"ep{n:02d} {T:.1f}s rendered in {time.time()-t0:.0f}s {os.path.getsize(f'{ROOT}/episodes/ep{n:02d}.mp4')/1e6:.1f}MB", flush=True)
