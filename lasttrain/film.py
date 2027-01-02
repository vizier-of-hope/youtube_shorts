"""Renders 末班车守则.  python -m lasttrain.film N...  makes episodes;  --audio N... replaces only the sound of finished ones."""
import functools, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, skia
from engine import audio
from engine.film import chunks, speech, wob, balance
from engine.gfx import *
from lasttrain.look import HERE, LIGHT, MOVING, WIDE, backdrop, scene, sway, lamps, flicker
from engine.photo import figure, grain, closer
from lasttrain.dsl import EPISODES
import lasttrain.story1, lasttrain.story2, lasttrain.story3
from lasttrain import sound
from lasttrain.voices import tts
from lasttrain.props import INS
from lasttrain.screens import UIS, OVER, LEVEL, led, ledmask
FPS = 30; SERIES = "末班车守则"; TOTAL = 30; MINLEN = 62.0
MINDUR = dict(clip=1.2, scene=1.25, insert=1.15, ui=1.0, face=.5, big=.7)

def label(who, n):
    """names appear only once the heroine has a reason to know them"""
    if who == "yu": return "我" if n < 9 else "江雨"
    if who == "bei": return "外卖员" if n < 9 else "程北"
    if who == "gu": return "西装男" if n < 7 else "顾衍"
    if who == "zhou": return "皮夹克大叔" if n < 7 else "周师傅"
    if who == "shen": return "风衣女人" if n < 3 else "沈医生" if n < 25 else "沈若华"
    return dict(tao="陶桃", qin="老秦", qing="江晴", nurse="护士", cop="警察")[who]

# ------------------------------------------------------------------ captions
KEY = re.compile(r"(末班车|守则|第[一二三四五六七八]条|四号车厢|敲门声|不是风|是风|红衣服|红色大衣|六个人|七个人|六个|七个|四秒|四分钟|四十一分钟|三角钥匙|钥匙|槐安|三年前|我没死|她知道|口红|无名氏|五点十二分|江晴|天亮之前)")
@functools.lru_cache(256)
def capimg(s, who):
    size = 68
    while tw(s, "black", size) > 940: size -= 2
    w = tw(s, "black", size)
    def f(c):
        for mode in (0, 1):
            x = 540 - w / 2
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
    ep = EPISODES[n]; F = Film(); F.ep, F.n = ep, n; T = 0.0; F.gaps = 0.0; F.shots, F.voices, F.fx, F.music, F.caps, F.subs, F.punch, F.clock = [], [], [], [], [], [], [], [(0, ep["clock"])]; bg = "train"; flip = 0; past = 0
    F.music.append((0, "lt_" + ep["mood"]))
    def shot(**k):
        nonlocal T
        if F.shots: p = F.shots[-1]; T = max(T, p["t"] + MINDUR[p["type"]] * (.6 if p.get("cont") else 1)); p["d"] = T - p["t"]
        k.setdefault("past", past); F.shots.append(dict(t=T, **k)); return F.shots[-1]
    def again(p, **k):
        """re-cut on the same picture so it keeps moving"""
        q = {a: v for a, v in p.items() if a not in ("t", "d", "lines")}; q.update(cont=1, off=p.get("off", 0) + T - p["t"], **k); return shot(**q)
    for b in ep["beats"]:
        k = b["k"]
        if k == "bg": bg = b["name"]
        elif k == "past": past = b["on"]
        elif k == "clock": F.clock.append((T, b["s"]))
        elif k == "wait": T += b["s"]
        elif k == "music": F.music.append((T, "lt_" + b["name"]))
        elif k == "fx":
            F.fx.append((T, b["name"], b["gain"]))
            if b["name"] in ("hit", "boom", "glass", "bang", "brake"): F.punch.append((T, dict(hit=1.0, glass=1.0, bang=.6, brake=1.3).get(b["name"], .5)))
        elif k == "shot":
            o = {a: v for a, v in b.items() if a not in ("k", "type", "name")}; ty = b["type"]
            if ty == "big": shot(type="big", o=dict(zh=b["zh"])); F.subs.append((T, T + 1.2, b["zh"], b["en"]))
            elif ty == "face": flip += 1; shot(type="face", who=b["who"], e=b["e"], bg=b.get("bg", bg), o=o, vo=True, flip=flip % 2)
            else:
                if n >= 20 and b.get("name") in ("group", "surround"): b = dict(b, name=b["name"] + "_b")          # her chain is gone by now
                if b.get("name") == "rules": o = dict(base=ep["ticks"], eight=ep["eight"], **o)
                shot(type=ty, name=b["name"], o=o)
        elif k == "line":
            who, a = b["who"], tts.synth(b["who"], tts.spoken(b)); d = len(a) / tts.SR; vo = b.get("vo"); face = b.get("face") or (who if b.get("e") and not b.get("hold") else None); p = F.shots[-1] if F.shots else None
            if face:
                bg_ = b.get("bg", bg); same = p and p["type"] == "face" and p["who"] == face and p["bg"] == bg_ and p["past"] == past; flip += not same; cold = b.get("e") in ("cold", "fear", "shock", "cry")
                shot(type="face", who=face, e=b.get("e", "calm"), bg=bg_, o=b, vo=bool(vo) or face != who, tight=((2 if cold else 1) if not p.get("tight") else 0) if same else 0, flip=flip % 2, cont=1 if same else 0)
            elif p["type"] in ("face", "scene") and p.get("lines", 0) >= 1 and T - p["t"] > 1.3:
                if p["type"] == "face": again(p, tight=((2 if p["e"] in ("cold", "fear", "shock", "cry") else 1) if not p.get("tight") else 0), vo=False if (not vo and p["who"] == who) else True)
                else: again(p, punch=(p.get("punch", 0) + 1) % 3)
            s = F.shots[-1]; s["lines"] = s.get("lines", 0) + 1
            if s["type"] == "face" and not vo and s["who"] == who: s["vo"] = False
            if s.get("name") == "doc2": s["o"].setdefault("at", []).append(T - s["t"])
            T += .06; kind = "pa" if b.get("pa") or b.get("cab") else "phone" if b.get("phone") else "old" if b.get("old") else "muffled" if b.get("muffled") else "dry"
            F.voices.append((T, sound.treat(a, kind), "dry", .72 if b.get("quiet") else 1.0)); lb = None if vo else "广播" if b.get("pa") else "广播 · 沈若华" if b.get("cab") else label(who, n)
            for tx, u, v in chunks(b["zh"]): F.caps.append((T + u * d, T + v * d, tx, lb))
            F.subs.append((T, T + d, b["zh"], b["en"])); gp = .40 if b["zh"].endswith(("…", "。", "？", "！")) else .28; T += d + gp * g; F.gaps += gp
    T += .45; F.shots[-1]["d"] = T - F.shots[-1]["t"]; F.end = T; card = 3.4 if n < TOTAL else 7.0
    F.fx += [(T + .1, "chime", .9), (T + 1.0, "tick", 1.2)] if n < TOTAL else [(T + .4, "knock_soft", .8)]; F.shots.append(dict(type="end", t=T, d=card, o={}, past=0)); F.T = T + card
    if g == 1.0 and F.T < MINLEN: return build(n, min(2.3, 1.001 + (MINLEN - F.T) / F.gaps))          # breathe between lines rather than fall under a minute
    N = int(F.T * FPS) + 2; F.lv = np.zeros(N); hop = tts.SR // FPS
    for (t, a, _, _) in F.voices:
        f0 = int(t * FPS)
        for i in range(len(a) // hop):
            if f0 + i < N: F.lv[f0 + i] = max(F.lv[f0 + i], np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) / .15)
    return F

# ------------------------------------------------------------------ frames
def face(c, F, s, t, fr):
    bgn = s["bg"]; key, amb, side, hard = LIGHT[bgn]; o = s["o"]; u = t / max(.1, s["d"]); sd = side * (-1 if s.get("flip") else 1); T = s["t"] + t; who, e = s["who"], s["e"]; sid = sum(map(ord, who)) % 7; tr = bgn in MOVING
    if s["past"]: key, amb = "#ffce8c", "#6a5a48"
    if who == "shen" and F.n >= 20 and not s["past"]: who = "shen2"          # the chain she always wore is gone, before anyone finds it
    if e in ("cold", "fear", "shock"): hard = min(.8, hard + .14)
    dx, dy, _ = sway(T, 1) if tr else (0, 0, 0)
    z = 1.05 + .05 * u; c.save(); c.translate(540, 760); c.scale(z, z); c.translate(-540 + (10 * u + 5 * wob(T, 1, .6)) * sd + 1.6 * dx, -760 + 1.6 * dy); c.drawImage(backdrop(bgn, s["past"]), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
    m = 0.0 if s["vo"] else speech(F, fr); talk = min(1, m / 2); bt = (T + sid * .43) % (2.6 + .9 * math.sin(int(T / 3.1) * 1.7 + sid)); bl = 0 if e in ("shock", "sleep") or bt > .24 else math.sin(math.pi * bt / .24) ** .7
    tg = int(s.get("tight") or 0); z = (1.02, 1.30, 1.72)[tg] + (.045, .05, .09)[tg] * u; z *= closer(who) if not tg else 1; ox = (40, 16, -20)[tg] * sd + 10 * u; oy = (712, 735, 790)[tg]
    jit = 2.0 * math.sin(t * 41) if e in ("fear", "shock") else 0; amp = 1.25 if e in ("fear", "cry") else .55 if e in ("cold", "sleep") else 1
    turn = dict(yaw=amp * wob(T, sid) + .5 * talk * math.sin(T * 5.1), nod=amp * .8 * wob(T, sid + 2) + 1.0 * talk * math.sin(T * 6.7 + 1), tilt=amp * .7 * wob(T, sid + 4, .8), breath=math.sin(T * (2.9 if e in ("fear", "shock", "cry") else 1.7)))
    c.save(); c.translate(540 + ox + jit + 5 * wob(T, 5, .5) + dx, oy + 4 * wob(T, 6, .5) + dy); c.scale(z, z); figure(c, who, e, m, bl, 0, T, key=key, amb=amb, side=sd, hard=hard, **turn); c.restore()
    if tr: lamps(c, T + sid, .12, color="#ffe2b4" if s["past"] else "#cfe9ea")
    if bgn == "car4" and flicker(T): c.drawPaint(fill("#000000", flicker(T) * .8))
    rect(c, 0, 1160, W, 760, skia.Paint(Shader=lin(0, 1160, 0, 1920, [(0, ("#04090b", 0)), (.36, ("#04090b", .52)), (1, ("#04090b", .93))])))

def linemap(c, y, n, t, a=1.0):
    """thirty stations, one per episode"""
    x0, x1 = 90, 990; st = (x1 - x0) / 29; rect(c, x0, y - 3, x1 - x0, 6, fill("#3a464b", a)); rect(c, x0, y - 3, st * (n - 1 + min(1, max(0, t - .4))) if n < TOTAL else x1 - x0, 6, fill(RED, a))
    for i in range(30): done = i < n; circ(c, x0 + i * st, y, 7, fill(RED if done else "#3a464b", a))
    i = min(29, n); on = .55 + .45 * math.sin(t * 7); circ(c, x0 + i * st, y, 15, fill(AMBER, a * on)); circ(c, x0 + i * st, y, 8, fill("#fff3d6", a))
def endcard(c, F, t):
    n = F.n; c.drawPaint(fill("#050708")); a = lambda d, k=.35: min(1, max(0, (t - d) / k))
    if n == TOTAL:
        text(c, "全剧终", 540, 560, "serif", 150, BONE, a(.1, .8), align="c", track=24); text(c, SERIES, 540, 670, "serifm", 60, AMBER, a(.6, .6), align="c"); rect(c, 440, 760, 200, 3, fill(BONE, .4 * a(1)))
        for i, l in enumerate(("如果你听见有人求救，", "请别说，那是风。")): text(c, l, 540, 900 + i * 96, "serif", 66, BONE, a(1.6, .7), align="c")
        text(c, "中国大陆  报警 110 · 急救 120", 540, 1160, "bold", 44, AMBER, a(2.6, .6), align="c"); text(c, "其他地区请拨打当地紧急电话", 540, 1230, "reg", 40, "#a9c0c1", a(2.6, .6), align="c"); linemap(c, 1420, 30, t, a(.5)); return
    nx = EPISODES[n + 1]; rrect(c, 60, 430, 960, 560, 24, fill("#0b0e10")); c.drawRoundRect(skia.Rect.MakeXYWH(60, 430, 960, 560), 24, 24, fill("#2b3438", 1, stroke=6)); led(c, "下一站", 540, 540, 66, AMBER, a(.1), f="bold"); L = balance(nx["title"], "black", 150, 860); sz = 150 if len(L) == 1 else 128
    for i, l in enumerate(L): led(c, l, 540, 770 + i * 140 - (len(L) - 1) * 60, sz, AMBER, a(.45), f="black")
    led(c, f"第 {n + 1} 集", 540, 930, 56, "#d9b27a", a(.6), f="bold"); c.save(); c.clipRect(skia.Rect.MakeXYWH(64, 434, 952, 552)); c.drawImage(ledmask(1080, 1920), 0, 0); c.restore()
    linemap(c, 1110, n, t); L = balance(F.ep["tease"], "serif", 64, 900); [text(c, l, 540, 1270 + i * 88, "serif", 64, BONE, a(.95), align="c") for i, l in enumerate(L)]; text(c, SERIES, 540, 1560, "serifm", 40, "#7f9a9b", a(.95), align="c")

@functools.lru_cache(4)
def titleimg(n):
    """the episode title as a station sign"""
    ep = EPISODES[n]; w1 = tw(ep["title"], "serif", 116); sz = min(116, 116 * 700 / w1)
    def f(c):
        c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 420, [(0, ("#04090b", 0)), (.35, ("#04090b", .55)), (.8, ("#04090b", .55)), (1, ("#04090b", 0))])))
        rrect(c, 60, 110, 960, 210, 18, fill("#0d1316", .93)); rect(c, 60, 300, 960, 20, fill(RED)); circ(c, 172, 206, 74, fill(RED)); text(c, f"{n:02d}", 172, 234, "black", 80, "#fff6ea", align="c"); text(c, ep["title"], 280, 206 + sz * .20, "serif", sz, BONE); text(c, f"第{n}集 · {SERIES}", 282, 282, "med", 36, "#b9c7c9")
    return layer(f, W, 420)
@functools.lru_cache(16)
def tagimg(hhmm, past, colon):
    def f(c):
        rrect(c, 60, 10, tw(SERIES, "serif", 34) + 40, 58, 12, fill("#0a1214", .60)); text(c, SERIES, 80, 51, "serif", 34, BONE)
        if past: w = tw("三年前", "black", 38) + 44; rrect(c, 1020 - w, 10, w, 58, 12, fill(RED, .92)); text(c, "三年前", 1020 - w / 2, 53, "black", 38, "#fff3e4", align="c")
        elif hhmm: rrect(c, 846, 10, 174, 58, 12, fill("#050708", .82)); led(c, hhmm[:2], 924, 55, 44, AMBER, align="r"); led(c, ":", 933, 53, 44, AMBER, 1 if colon else .25); led(c, hhmm[3:], 942, 55, 44, AMBER, align="l")
    return layer(f, W, 80)
def bigword(c, t, o): c.drawPaint(fill("#050708")); z = 1.25 - .25 * ease(t / .14); c.save(); c.translate(540, 800); c.scale(z, z); text(c, o["zh"], 0, 130, "serif", 420, RED, align="c"); c.restore()

@functools.lru_cache(2)
def footage(path):
    """every frame of an acted shot"""
    w, h = 1080, 1920; raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},unsharp=5:5:0.45:5:5:0", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 4)
def clip(c, F, s, lt):
    A = footage(f"{F.clips}/{s['name']}.mp4"); a0 = s["o"].get("start", max(0, min(6, len(A) - 1 - int(s["d"] * FPS))))          # the first frames of a clip are duller than the rest
    i = a0 + int(lt * FPS + .5) * s["o"].get("speed", 1); i = min(int(i), len(A) - 1)
    c.drawImage(skia.Image.fromarray(A[i], colorType=skia.kRGBA_8888_ColorType), 0, 0)

def frame(c, F, fr, clean=False):
    t = fr / FPS; s = next((x for x in reversed(F.shots) if x["t"] <= t + 1e-6), F.shots[0]); lt = t - s["t"]; c.save()
    for pt, g in F.punch:
        if 0 <= t - pt < .34: k = (1 - (t - pt) / .34) ** 2 * g; z = 1 + .045 * k; c.translate(540 + 15 * k * math.sin(t * 95), 800 + 11 * k * math.cos(t * 83)); c.scale(z, z); c.translate(-540, -800)
    ty = s["type"]; c.save()
    if ty == "scene":
        q = scene(s["name"], int(bool(s["o"].get("go"))), s["past"]); pz = ((1, 1.13, 1.06) if s["name"] in WIDE else (1, 1.34, 1.14))[s.get("punch", 0)]; fx_, fy_ = q.focus
        if s["name"] in MOVING: dx, dy, rot = sway(t, .9); c.translate(540 + dx, 800 + dy); c.rotate(rot); c.scale(1.012, 1.012); c.translate(-540, -800)
        c.translate(540, 800); c.scale(pz, pz); c.translate(-min(max(540 + (fx_ - 540) * (pz - 1) * 1.2, 540 / pz), 1080 - 540 / pz), -min(max(800 + (fy_ - 800) * (pz - 1) * .9, 800 / pz), 1920 - 1120 / pz)); q.draw(c, lt + s.get("off", 0) * .25, s["d"] + s.get("off", 0) * .25)
    elif ty == "clip":
        clip(c, F, s, lt)
        if s["o"].get("over"): OVER[s["o"]["over"]](c, lt)          # what a phone screen shows on top of the shot
    elif ty == "insert": INS[s["name"]](c, lt, s["o"])
    elif ty == "ui": UIS[s["name"]](c, lt, s["o"], min(1.2, F.lv[min(fr, len(F.lv) - 1)])) if s["name"] in LEVEL else UIS[s["name"]](c, lt, s["o"])
    elif ty == "big": bigword(c, lt, s["o"])
    elif ty == "face": face(c, F, s, lt, fr)
    else: endcard(c, F, lt)
    c.restore(); c.restore()
    if ty in ("scene", "insert", "face", "clip"): grain(c, fr)
    if ty == "end":
        if F.T - t < .12: c.drawPaint(fill("#000000", 1 - (F.T - t) / .12))
        return
    if clean: return
    ck = next(x for a, x in reversed(F.clock) if a <= t); m = int(ck[:2]) * 60 + int(ck[3:]) + int(t // 60); c.drawImage(tagimg(f"{m // 60 % 24:02d}:{m % 60:02d}", s["past"], int(t * 2) % 2), 0, 128)
    if t < 3.0: a = min(1, t / .18) * min(1, (3.0 - t) / .3); c.drawImage(titleimg(F.n), 0, 880 + 30 * (1 - ease(t / .3)), skia.SamplingOptions(), skia.Paint(Alphaf=a))
    for a, b, tx, who in F.caps:
        if a <= t < b + .10 and not any(a2 <= t < b2 + .10 and a2 > a for a2, b2, _, _ in F.caps):
            z = .93 + .07 * ease((t - a) / .10); c.save(); c.translate(540, 1420); c.scale(z, z); c.translate(-540, -1420); c.drawImage(capimg(tx, who), 0, 1290, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore(); break

# ------------------------------------------------------------------ output
def srt(F, path, lang):
    f = lambda t: f"{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t)%60:02d},{int(t*1000)%1000:03d}"; S = sorted(F.subs)
    with open(path, "w") as fh:
        for i, (a, b, zh, en) in enumerate(S): b = min(b + .25, S[i + 1][0] - .02) if i + 1 < len(S) else b + .25; fh.write(f"{i+1}\n{f(a)} --> {f(max(b, a + .4))}\n{zh if lang == 'zh' else en}\n\n")
def mixdown(F):
    """Mix, encode to AAC, and lower the limiter ceiling until the encoded true peak is under -1 dBTP."""
    import soundfile as sf
    d = f"{os.path.dirname(HERE)}/build/lasttrain"; os.makedirs(d, exist_ok=True); wav = f"{d}/ep{F.n:02d}.wav"; m4a = wav[:-3] + "m4a"; pk = .82
    for _ in range(6):
        sf.write(wav, audio.mix(F.T, F.voices, F.fx, F.music, [], pk), audio.SR, subtype="FLOAT"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "aac", "-b:a", "192k", m4a], check=True)
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", m4a, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
        if tp <= -1: break
        pk *= 10 ** (-(tp + 1.3) / 20)
    os.remove(wav); return m4a
def remux(n):
    F = build(n); m = mixdown(F); mp4 = f"{HERE}/episodes/ep{n:02d}.mp4"; tmp = mp4 + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-i", m, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", tmp], check=True); os.replace(tmp, mp4)
def render(n, crf=21, preset="medium", F=None, d=None):
    F = F or build(n); m4a = mixdown(F); d = d or f"{HERE}/episodes"; os.makedirs(d + "/subtitles", exist_ok=True); [srt(F, f"{d}/subtitles/ep{n:02d}.{l}.srt", l) for l in ("zh", "en")]; mp4 = f"{d}/ep{n:02d}.mp4"; tmp = mp4 + ".tmp.mp4"
    arr = np.zeros((H, W, 4), np.uint8); sfc = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType); c = sfc.getCanvas()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", m4a, "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-threads", "2", "-g", "60",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for fr in range(int(F.T * FPS)): c.save(); c.clear(skia.ColorBLACK); frame(c, F, fr); c.restore(); p.stdin.write(arr.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, mp4); return F.T

if __name__ == "__main__":
    import time
    if "--audio" in sys.argv: sys.argv.remove("--audio"); [remux(int(a)) for a in sys.argv[1:]]; sys.exit()
    for a in sys.argv[1:]: t0 = time.time(); T = render(int(a)); print(f"ep{int(a):02d} {T:.1f}s rendered in {time.time()-t0:.0f}s {os.path.getsize(f'{HERE}/episodes/ep{int(a):02d}.mp4')/1e6:.1f}MB", flush=True)
