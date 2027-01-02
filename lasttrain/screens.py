"""Phone, station-clock, statement and video screens. All fictional interfaces."""
import functools, math, os, random
import numpy as np
from engine.gfx import *
from engine.scenes import vig
from engine.photo import headshot, figure
from lasttrain.dsl import RULES
from lasttrain.look import backdrop, scene
BGC = dict(yu="#2c3a40", qing="#5c2a26", shen="#5a5140", tao="#6a3f4c", bei="#5b5320", gu="#3a2228", zhou="#43332a", qin="#28384c")
FULL = dict(shen="沈若华", tao="陶桃", bei="程北", gu="顾衍", zhou="周建国", qin="秦福")

IDS = None          # acted.py sets a folder here: photos of the acted cast instead of the portrait cast
@functools.lru_cache(16)
def idphoto(who): return skia.Image.open(f"{IDS}/{who}.jpg").makeRasterImage() if IDS and os.path.exists(f"{IDS}/{who}.jpg") else None
@functools.lru_cache(64)
def avatar(who, r=52):
    def f(c):
        c.clipPath(skia.Path().addOval(skia.Rect.MakeWH(2 * r, 2 * r)), True); p = idphoto(who)
        if p: c.drawImageRect(p, skia.Rect.MakeXYWH(0, 10, 400, 400), skia.Rect.MakeWH(2 * r, 2 * r), SO)
        else: c.drawImageRect(headshot(who, 4 * r, BGC[who]), skia.Rect.MakeWH(2 * r, 2 * r), SO)
    return layer(f, 2 * r, 2 * r)
def paper(c, x, y, w, h, r=6, tone=("#efe6d2", "#d3c6aa")):
    rrect(c, x + 8, y + 14, w, h, r, fill("#000000", .55, blur=20)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), skia.Paint(Shader=lin(x, y, x + w * .4, y + h, [(0, tone[0]), (1, tone[1])]), AntiAlias=True)); c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h)); q = random.Random(7)
    for _ in range(70): rect(c, x + q.uniform(0, w), y + q.uniform(0, h), q.uniform(10, 90), 1.2, fill("#6b5a3a", q.uniform(.03, .09)))
    c.restore()

# ------------------------------------------------------------------ LED
@functools.lru_cache(4)
def ledmask(w, h, p=8):
    def f(c):
        pa = fill("#000000", .42)
        for i in range(0, h, p): rect(c, 0, i, w, 2.2, pa)
        for i in range(0, w, p): rect(c, i, 0, 2.2, h, pa)
    return layer(f, w, h)
def led(c, s, x, y, size, color=AMBER, a=1.0, align="c", f="mono"):
    text(c, s, x, y, f, size, align=align, paint=fill(color, .55 * a, blur=size * .10)); text(c, s, x, y, f, size, color, a, align=align)
def clock(c, t, o):
    """the station clock running from a to b (or counting down what is left between them)"""
    mn = lambda s: int(s[:2]) * 60 + int(s[3:]); a, b = mn(o["a"]), mn(o["b"]); c.drawImage(backdrop("train"), 0, 0); c.drawPaint(fill("#04080a", .72)); rrect(c, 90, 470, 900, 560, 26, fill("#050708")); c.drawRoundRect(skia.Rect.MakeXYWH(90, 470, 900, 560), 26, 26, fill("#2b3438", 1, stroke=8))
    if o.get("down"):
        left = (b - a) * 60 - int(t * 7); led(c, "距离工程车进入隧道", 540, 590, 56, AMBER, f="bold"); led(c, f"{left // 3600:02d}:{left // 60 % 60:02d}:{left % 60:02d}", 540, 820, 178, RED if int(t * 2) % 2 == 0 else "#ff7a5c"); led(c, f"{o['b']}", 540, 960, 80, AMBER)
    else:
        u = min(1, max(0, (t - .5) / 2.4)); m = a + (b - a) * u
        if o.get("said"): m = a + float(np.interp(t, (.15,) + tuple(o["said"]), range(len(o["said"]) + 1))); u = (m - a) / (b - a)      # every full minute falls on its word
        led(c, "停车时间", 540, 590, 56, AMBER, f="bold"); led(c, f"{int(m) // 60:02d}:{int(m) % 60:02d}:{int(m * 60) % 60:02d}", 540, 820, 178, AMBER); k = m - a; led(c, f"{int(k)} 分 {int(k * 60) % 60:02d} 秒", 540, 960, 80, RED if u >= 1 else AMBER, f="bold")
    c.save(); c.clipRect(skia.Rect.MakeXYWH(100, 480, 880, 540)); c.drawImage(ledmask(1080, 1920), 0, 0); c.restore(); vig(c, .7)

# ------------------------------------------------------------------ livestream
def live(c, t, o):
    c.drawImage(backdrop("train"), 0, 0); c.save(); c.translate(560, 720 + 5 * math.sin(t * 1.3)); c.scale(1.18, 1.18); figure(c, "tao", "worry", t=t, yaw=.5 * math.sin(t * .8), key="#ffd9e2", amb="#4c6570", side=1, hard=.35, breath=math.sin(t * 2)); c.restore()
    live_over(c, t)
def live_over(c, t, filmed=False):
    """what the livestream app shows on top of the picture; acted.py lays it over a filmed shot (filmed: the messages sit above the eyes, the face stays free)"""
    up, g0, g1, dark = (-678, 1240, 1640, .5) if filmed else (0, 760, 1300, .82)
    rect(c, 0, 0, W, 420, skia.Paint(Shader=lin(0, 0, 0, 420, [(0, ("#000000", .65)), (1, ("#000000", 0))]))); rect(c, 0, g0, W, 1920 - g0, skia.Paint(Shader=lin(0, g0, 0, g1, [(0, ("#000000", 0)), (1, ("#000000", dark))])))
    rrect(c, 50, 232, 520, 108, 54, fill("#000000", .42)); c.drawImage(avatar("tao", 44), 60, 242); text(c, "桃子的末班车", 164, 284, "bold", 38, "#ffffff"); text(c, "直播中", 164, 324, "reg", 28, "#ffc2cf"); rrect(c, 400, 254, 150, 64, 32, fill("#ff4f73")); text(c, "关注", 475, 299, "bold", 34, "#ffffff", align="c")
    on = ease((t - .15) / .3); rrect(c, 690, 232, 330, 108, 54, fill("#000000", .5)); text(c, "无信号" if t < .15 else "1 人正在看", 855, 302, "bold", 42, RED if t < .15 else AMBER, align="c")
    if not filmed or t < .55: y = 372 if filmed else 930; rrect(c, 50, y, 700, 84, 42, fill("#000000", .45)); text(c, "网络已断开，直播已暂停", 86, y + 56, "med", 38, "#b9c7c9")
    a = back((t - .55) / .35)
    if a > 0:
        c.save(); c.translate(0, up); c.translate(60, 1140); c.scale(a, a); c.translate(-60, -1140); rrect(c, 50, 1040, 930, 196, 40, fill("#d9402e", .94)); c.drawImage(avatar("qing", 60), 78, 1078); text(c, "晴", 226, 1108, "bold", 42, "#ffe0c8"); text(c, "你不是说，我下车了吗？", 226, 1184, "black", 58, "#ffffff"); c.restore()

# ------------------------------------------------------------------ statements to the police
def doc(c, t, o):
    who, r = o["who"], o["rule"]; c.drawImage(backdrop("police_room", 1), 0, 0); c.drawPaint(fill("#04080a", .45)); z = 1.02 + .02 * t; c.save(); c.translate(540, 760); c.scale(z, z); c.rotate(-1.2 + (r % 3) * 1.1); c.translate(-540, -760); paper(c, 110, 210, 860, 1040)
    text(c, "询 问 笔 录", 540, 330, "serif", 68, "#2a2219", align="c"); rect(c, 170, 366, 740, 4, fill("#2a2219", .8)); c.save(); c.clipRect(skia.Rect.MakeXYWH(700, 400, 200, 240)); c.drawImageRect(idphoto(who), skia.Rect.MakeXYWH(700, 400, 200, 240), SO) if idphoto(who) else c.drawImageRect(headshot(who, 480, "#b9b6ab"), skia.Rect.MakeXYWH(680, 398, 240, 244), SO); c.restore(); c.drawRect(skia.Rect.MakeXYWH(700, 400, 200, 240), fill("#2a2219", .7, stroke=3))
    text(c, "被询问人", 180, 460, "med", 38, "#6d5f47"); text(c, FULL[who], 180, 540, "serif", 72, "#1d1712"); text(c, "十一月十二日", 180, 616, "med", 38, "#6d5f47"); [rect(c, 180, 700 + i * 46, 700 - (i * 131) % 260, 13, fill("#8d8067", .45)) for i in range(3)]
    s = RULES[r - 1]; u = min(1, max(0, (t - .25) / 1.0)); L = balance(s, 64, 700); y0 = 930 if len(L) > 1 else 970
    for i, l in enumerate(L): rrect(c, 172, y0 - 62 + i * 96, (tw(l, "brush", 68) + 30) * u, 82, 8, fill("#e0452c", .22)); text(c, l, 186, y0 + i * 96, "brush", 68, "#17120d")
    text(c, f"守则第{'一二三四五六七'[r - 1]}条", 180, 1190, "bold", 40, RED, min(1, max(0, (t - .9) / .3))); c.drawCircle(810, 1160, 44, fill(RED, .35)); [c.drawCircle(810, 1160, 10 + 9 * i, fill(RED, .55, stroke=3)) for i in range(4)]; c.restore(); vig(c, .6)
def balance(s, size, maxw):
    if tw(s, "brush", size) <= maxw: return [s]
    cut = [i + 1 for i, ch in enumerate(s[:-1]) if ch in "，。"]; i = min(cut, key=lambda k: abs(k - len(s) / 2)) if cut else len(s) // 2; return [s[:i], s[i:]]
TRUTH = ["列车，停了四分钟。", "她没有下车。", "她喊了救命。是我推的。", "车上，有七个人。", "那是敲门声，不是风。"]
def doc2(c, t, o):
    """the same five people, three years later, telling the truth. A line appears as each of them speaks"""
    c.drawImage(backdrop("platformday"), 0, 0); c.drawPaint(fill("#04080a", .30)); c.save(); z = 1 + .006 * t; c.translate(540, 740); c.scale(z, z); c.translate(-540, -740); paper(c, 90, 200, 900, 1060, tone=("#f6efdf", "#e2d8c0")); text(c, "补 充 笔 录", 540, 320, "serif", 68, "#2a2219", align="c"); rect(c, 150, 356, 780, 4, fill("#2a2219", .8))
    for i, (s, w) in enumerate(zip(TRUTH, ("zhou", "tao", "gu", "qin", "bei"))):
        t0 = (o.get("at") or [])[i] if i < len(o.get("at") or []) else 1e9; u = min(1, max(0, (t - t0) / .8)); y = 470 + i * 158
        if u > 0: a = min(1, (t - t0) / .2); c.saveLayerAlpha(None, int(255 * a)); c.drawImage(avatar(w, 48), 150, y - 66); n = max(1, int(len(s) * u)); text(c, s[:n], 268, y, "brush", 62, "#17120d"); c.restore()
    c.restore(); vig(c, .5)

# ------------------------------------------------------------------ voice messages
def voice(c, t, o, level=0.0):
    n = o.get("n", 1); c.drawImage(backdrop("hospital" if o.get("day") else "platform"), 0, 0); c.drawPaint(fill("#0b1012", .80)); rect(c, 0, 0, W, 300, fill("#15191b")); text(c, "姐姐", 540, 262, "bold", 50, BONE, align="c"); c.drawPath(svg("M 86 222 L 62 246 L 86 270"), fill(BONE, .8, stroke=6))
    def msg(y, tm, sec, on, sub):
        text(c, tm, 540, y - 34, "med", 36, "#8fa0a2", align="c"); c.drawImage(avatar("qing", 60), 70, y); w = 430 + sec * 26; rrect(c, 216, y, w, 128, 34, fill("#e9b09f" if on else "#3a4447")); c.drawPath(poly([(222, y + 40), (200, y + 54), (222, y + 68)]), fill("#e9b09f" if on else "#3a4447")); ink = "#2a1512" if on else "#c4cfd0"
        for i in range(int((w - 190) / 20)): h = (14 + 62 * abs(math.sin(i * 1.7) * math.sin(i * .6 + 1))) * ((.35 + 1.1 * level * abs(math.sin(t * 9 + i))) if on else .5); rrect(c, 262 + i * 20, y + 64 - h / 2, 9, max(8, h), 4, fill(ink, .85))
        text(c, f"{sec}″", 216 + w - 34, y + 80, "bold", 42, ink, align="r"); text(c, sub, 226, y + 184, "reg", 36, "#8fa0a2")
    if n == 1: msg(520, "23:49", 6, True, "已播放")
    else: msg(430, "23:49", 6, False, "已播放"); msg(800, "00:52", 11, True, "最后一条语音")
    vig(c, .5)

# ------------------------------------------------------------------ the eleven seconds
def video(c, t, o, level=0.0):
    """the eleven seconds on the phone; filmed=1: only the frame of the player, over a real clip"""
    t0 = o.get("t", 0); T = min(11, t0 + t); c.save(); sh = 14 if T < 4 else 5; c.translate(540 + sh * math.sin(t * 9.1), 800 + sh * math.sin(t * 11.7 + 1)); c.rotate(1.6 * math.sin(t * 5.3)); c.scale(1.16, 1.16); c.translate(-540, -800)
    if o.get("filmed"): pass
    elif T < 4: scene("gu_shove", 0, 1).draw(c, t, 4)
    else: c.drawPaint(fill("#050607")); glow(c, 300, 500, 700, "#3b2a1c", .20 + .06 * math.sin(t * 3))
    c.restore(); q = random.Random(int(t * 15)); [rect(c, q.uniform(0, W), q.uniform(0, 1250), q.uniform(8, 60), 2, fill("#ffffff", q.uniform(.03, .10))) for _ in range(40)]
    rrect(c, 60, 232, 210, 70, 14, fill("#000000", .55)); circ(c, 98, 267, 13, fill(RED if int(t * 2) % 2 == 0 else "#5a1b12")); text(c, "回放", 128, 283, "bold", 42, "#ffffff"); text(c, "三年前  00:3" + str(int(T) % 10), 1020, 283, "mono" if 0 else "med", 38, "#ffffff", .85, align="r")
    if T >= 4:
        for i in range(45): h = 10 + 150 * (level + .05) * abs(math.sin(i * .9 + t * 13)) * (1 - abs(i - 22) / 26); rrect(c, 540 + (i - 22) * 19 - 5, 720 - h / 2, 10, h, 5, fill(AMBER, .9))
        text(c, "仅有声音", 540, 900, "med", 40, "#9fb0b2", align="c")
    rect(c, 90, 1200, 900, 8, fill("#ffffff", .28)); rect(c, 90, 1200, 900 * T / 11, 8, fill(RED)); circ(c, 90 + 900 * T / 11, 1204, 17, fill(RED)); text(c, f"00:{int(T):02d}", 90, 1176, "mono", 40, "#ffffff"); text(c, "00:11", 990, 1176, "mono", 40, "#ffffff", align="r"); vig(c, .5)
UIS = dict(clock=clock, live=live, doc=doc, doc2=doc2, voice=voice, video=video)
OVER = dict(live=lambda c, t: live_over(c, t, True), video=lambda c, t: video(c, t, dict(filmed=1)))
LEVEL = ("voice", "video")
