"""Phone, CCTV, document and terminal screens. All fictional interfaces."""
import random, functools
from .gfx import *
from .scenes import scene, vig, backdrop, city, glow, rain
from .figures import staged, woman, C
from .portrait import portrait
NAME = dict(wan="我", yuan="周予安", suhe="苏禾", xuman="许曼", chen="陈警官", mom="妈妈", xiaoma="小马", xiaoman="小满", past="我")
import re
CJK = re.compile(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef“”‘’…—·♥]")

def mtext(c, s, x, y, size, color, a=1.0, cjk="reg"):
    for run in re.findall(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef“”‘’…—·]+|[^\u2e80-\u9fff\u3000-\u303f\uff00-\uffef“”‘’…—·]+", s):
        f = cjk if CJK.match(run) else "mono"; text(c, run, x, y, f, size, color, a); x += tw(run, f, size)
    return x

@functools.lru_cache(64)
def avatar(who, r=52):
    key = {"yuan": "#f0b566", "suhe": "#ffb266"}.get(who, "#f3c98b"); bgc = dict(wan="#2f4d54", yuan="#3b3226", suhe="#5a3420", xuman="#56706a", chen="#22323f", mom="#5c3a45", xiaoma="#24463c", xiaoman="#57384a")[who]
    def f(c): c.clipPath(skia.Path().addOval(skia.Rect.MakeWH(2 * r, 2 * r)), True); c.drawPaint(fill(bgc)); c.scale(2 * r / 560, 2 * r / 560); c.translate(-260, -250); c.drawImage(portrait(who, "calm", hard=.35, key=key), 0, 0, SO)
    return layer(f, 2 * r, 2 * r)

def statusbar(c, t="", a=.8): text(c, t, 70, 92, "bold", 34, BONE, a); rrect(c, 930, 66, 62, 30, 9, fill(BONE, a, stroke=4)); rrect(c, 936, 72, 34, 18, 4, fill(BONE, a))

# ------------------------------------------------------------------ chat
MAXW, FS, LH = 640, 54, 74
@functools.lru_cache(512)
def bubble(zh, out):
    L = wrap(zh, "med", FS, MAXW); mw = MAXW
    while len(L) > 1 and len(L[-1].strip("，。？！…")) < 4 and mw > 380 and len(wrap(zh, "med", FS, mw - 20)) == len(L): mw -= 20; L = wrap(zh, "med", FS, mw)
    w = max(tw(l, "med", FS) for l in L) + 76; h = len(L) * LH + 50
    def f(c):
        cl = "#2f746c" if out else "#f1e8d9"; rrect(c, 10, 4, w, h, 34, fill("#000000", .35, blur=8)); rrect(c, 10, 0, w, h, 34, fill(cl)); c.drawPath(poly([(w - 4, 34), (w + 20, 46), (w - 4, 62)] if out else [(16, 34), (-8 + 2, 46), (16, 62)]), fill(cl))
        for i, l in enumerate(L): text(c, l, 48, 25 + 54 + i * LH, "med", FS, "#f4fffc" if out else "#15181a")
    return layer(f, w + 40, h + 24), w, h

@functools.lru_cache(8)
def chatbg(tone):
    def f(c):
        c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, [(0, "#142327"), (1, "#0b1417")] if tone == "old" else [(0, "#17202c"), (1, "#0b0f16")]))); glow(c, 540, 700, 900, "#3f7f86" if tone == "old" else "#4a5f8c", .16); vig(c, .5)
    return layer(f)

def chat(c, t, o):
    """o: items=[dict(zh,out,t0,who)], who, time, day"""
    who = o.get("who", "me"); hdr = {"me": "我", "other": "陌生号码"}.get(who) or NAME[who]; c.drawImage(chatbg("new" if o.get("phone") == "new" else "old"), 0, 0)
    c.save()
    if o.get("zoomtime"): u = eio((t - .15) / .6); z = 1 + 1.25 * u; c.translate(540, 372 + 330 * u); c.scale(z, z); c.translate(-540, -372)
    items = [i for i in o["items"] if t >= i["t0"]]; y = 452; pos = []
    for it in items:
        im, w, h = bubble(it["zh"], it.get("out", False)); pos.append((it, im, w, h, y)); y += h + 30
    typing = o.get("typing_at"); over = max(0, y + (90 if o.get("typing") else 0) - 1268)
    last = items[-1] if items else None; scroll = over
    if last and over > 0: prev = max(0, pos[-1][4] - 1268); scroll = prev + (over - prev) * ease((t - last["t0"]) / .28)
    if o.get("zoomtime"): scroll = 0
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, 300, 1480, 1300)); c.translate(0, -scroll)
    lab = o.get("label") or f"第{o['day']}天  {o['time']}"; bad = o.get("zoomtime"); W2 = tw(lab, "bold", 36); rrect(c, 540 - W2 / 2 - 26, 340, W2 + 52, 62, 31, fill("#ffffff", .09)); text(c, lab, 540, 384, "bold", 36, RED if bad and t > .7 else "#a9c0c1", align="c")
    if bad and t > .7: u = ease((t - .7) / .3); c.drawOval(skia.Rect.MakeLTRB(540 - W2 / 2 - 60, 318, 540 - W2 / 2 - 60 + (W2 + 120) * u + 1, 424), fill(RED, 1, stroke=7))
    for it, im, w, h, yy in pos:
        a = back((t - it["t0"]) / .26); out = it.get("out", False); av = avatar({"me": "wan", "other": "xiaoman" if out else "wan"}.get(who, "wan" if out else who))
        c.save(); ax = 960 if out else 120
        px = (ax - 78 - w - 10) if out else (ax + 74 - 10); cx = ax - 60 if out else ax + 60; c.translate(cx, yy + 40); c.scale(max(.01, a), max(.01, a)); c.translate(-cx, -yy - 40); c.drawImage(im, px, yy); c.restore(); c.drawImage(av, ax - 52, yy - 4)
    if o.get("typing"):
        c.drawImage(avatar("wan"), 68, y - 4); rrect(c, 194, y, 190, 96, 34, fill("#f1e8d9")); [circ(c, 244 + i * 45, y + 48 - 9 * max(0, math.sin(t * 7 - i * .9)), 12, fill("#57666a")) for i in range(3)]
    c.restore(); c.restore()
    if o.get("zoomtime"): rect(c, 0, 1080, W, 840, skia.Paint(Shader=lin(0, 1080, 0, 1920, [(0, ("#070a10", 0)), (.30, ("#070a10", .92)), (1, ("#070a10", 1))])))
    if not o.get("zoomtime"):
        rect(c, 0, 0, W, 300, fill("#101c20" if o.get("phone") != "new" else "#121824")); rect(c, 0, 298, W, 2, fill("#ffffff", .10)); c.drawPath(svg("M 86 222 L 62 246 L 86 270"), fill(BONE, .8, stroke=6)); text(c, hdr, 540, 262, "bold", 50, BONE, align="c")
        if who == "me": x = 540 + tw(hdr, "bold", 50) / 2 + 20; rrect(c, x, 224, 96, 44, 10, fill(AMBER, .18)); text(c, "自己", x + 48, 257, "med", 30, AMBER, align="c")
        [circ(c, 960 + i * 24, 246, 5, fill(BONE, .8)) for i in range(3)]
        # input bar
        rect(c, 0, 1560, W, 360, fill("#101c20" if o.get("phone") != "new" else "#121824")); rrect(c, 60, 1596, 800, 96, 48, fill("#22343a")); circ(c, 950, 1644, 46, fill(AMBER)); c.drawPath(svg("M 932 1644 L 966 1644 M 952 1628 L 968 1644 L 952 1660"), fill("#17110a", 1, stroke=7))
        ty = o.get("reply")
        for r in o.get("replies", []):
            if r["t0"] <= t < r["t1"]:
                n = int(len(r["zh"]) * min(1, (t - r["t0"]) / (r["t1"] - r["t0"] - .22))); s = r["zh"][:n]; rrect(c, 80, 1318, 920, 116, 58, fill("#22343a")); rrect(c, 80, 1318, 920, 116, 58, fill(AMBER, .8, stroke=4)); s2 = s if tw(s, "med", 46) < 820 else "…" + s[-17:]; text(c, s2, 130, 1392, "med", 46, BONE)
                if int(t * 3) % 2 == 0 or n < len(r["zh"]): x = 134 + tw(s2, "med", 46); rect(c, x, 1348, 4, 56, fill(AMBER))

# ------------------------------------------------------------------ lock screen
@functools.lru_cache(4)
def lockbg(day):
    def f(c):
        if day: c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, [(0, "#6f8f94"), (.6, "#d9b98c"), (1, "#8f7a66")]))); glow(c, 540, 1250, 900, "#ffe3b0", .5)
        else: c.drawImage(backdrop("bedroom"), 0, 0); c.drawPaint(fill("#071114", .45)); glow(c, 540, 420, 700, "#4f98a0", .22)
        vig(c, .6)
    return layer(f)
def lock(c, t, o):
    c.drawImage(lockbg(bool(o.get("dayl"))), 0, 0); statusbar(c, "准点", .6); hh, mm = o["time"].split(":"); s = 250; f = "light"; w = tw(hh, f, s); colon = .55 + .45 * (math.sin(t * 6.28) > 0)
    text(c, hh, 540 - 34, 600, f, s, BONE, align="r"); text(c, ":", 540, 580, f, s, AMBER, colon, align="c"); text(c, mm, 540 + 34, 600, f, s, BONE); text(c, f"第{o['day']}天", 540, 330, "med", 46, BONE, .85, align="c")
    if o.get("notif"):
        a = back((t - .15) / .4); y = 760 - 60 * (1 - min(1, a)); al = min(1, max(0, (t - .15) / .2)); who, msg = o["notif"]; c.saveLayerAlpha(None, int(255 * al)); rrect(c, 60, y + 6, 960, 216, 44, fill("#000000", .4, blur=16)); rrect(c, 60, y, 960, 216, 44, fill("#f1e8d9", .97)); c.drawImage(avatar("wan", 60), 92, y + 48); text(c, who, 240, y + 84, "bold", 40, "#6a5434"); text(c, "现在", 980, y + 82, "reg", 32, "#8f8470", align="r"); text(c, msg, 240, y + 156, "bold", 56, "#15110c"); c.restore()
        if t < 1.2: u = (t - .15) / 1.0; [c.drawRoundRect(skia.Rect.MakeXYWH(60 - 60 * v, y - 60 * v, 960 + 120 * v, 216 + 120 * v), 44 + 40 * v, 44 + 40 * v, fill(AMBER, .5 * (1 - v), stroke=5)) for v in [max(0, min(1, u))] if u > 0]

# ------------------------------------------------------------------ call
def call(c, t, o, level=0.0):
    who, old = o["who"], o.get("state") == "old"; c.drawImage(backdrop("police" if old else "street" if who == "suhe" else "office" if who == "xiaoma" else "yard" if who == "mom" else "living"), 0, 0); c.drawPaint(fill("#0a1214", .50))
    for i in range(3): r = 200 + i * 60 + 70 * level * (1 + i * .5); circ(c, 540, 600, r, fill(AMBER if not old else "#9cc4cc", (.24 - i * .07) * (.4 + level), stroke=5))
    c.drawImage(avatar(who, 190), 350, 410); text(c, NAME[who], 540, 910, "bold", 82, BONE, align="c"); s = int(t + o.get("since", 0)) + 3; text(c, "通话录音 · 去年7月3日" if old else f"00:{s:02d}", 540, 984, "reg" if old else "mono", 44, "#a9c0c1", align="c")
    for i in range(41): h = 8 + 96 * level * abs(math.sin(i * .9 + t * 13)) * (1 - abs(i - 20) / 24); rrect(c, 540 + (i - 20) * 16 - 4, 1070 - h / 2, 8, h, 4, fill(BONE, .75))
    circ(c, 540, 1210, 66, fill(RED)); c.save(); c.translate(540, 1212); c.rotate(135); c.drawPath(svg("M -26 -30 C -34 -20 -30 10 -8 26 C 12 40 30 36 34 26 L 20 10 L 8 16 C -4 8 -12 0 -14 -10 L -6 -20 L -18 -38 Z"), fill("#ffffff")); c.restore(); [(circ(c, x, 1210, 52, fill("#ffffff", .14))) for x in (300, 780)]; c.drawPath(svg("M 284 1190 L 284 1222 C 284 1240 316 1240 316 1222 L 316 1190 M 300 1236 L 300 1246"), fill(BONE, 1, stroke=6)); c.drawPath(svg("M 760 1200 L 774 1200 L 792 1186 L 792 1234 L 774 1220 L 760 1220 Z"), fill(BONE))

# ------------------------------------------------------------------ cctv
GRAY = skia.ColorFilters.Matrix([.24, .55, .12, 0, -.02, .28, .62, .14, 0, .01, .25, .56, .13, 0, .0, 0, 0, 0, 1, 0])
@functools.lru_cache(8)
def cctvplate(_=0): s = scene("corridor", None); return layer(lambda c: c.drawImage(layer(lambda q: s.draw(q, .3, 9)), 0, 0, SO, skia.Paint(ColorFilter=GRAY)))
@functools.lru_cache(4)
def gownfig():
    def f(c): woman(c, "gown", dress=True); c.drawOval(skia.Rect.MakeLTRB(-130, -516, -94, -500), fill("#ffffff", 1, stroke=9))
    im = staged(f, 540, 1262, .795, "#cfd8d0", "#ffffff", 5, 3, .12); return layer(lambda c: c.drawImage(im, 0, 0, SO, skia.Paint(ColorFilter=GRAY)))
def cctv(c, t, o):
    mk = o.get("mark"); c.save()
    if mk == 2: u = eio((t - .2) / .9); z = 1.25 + 3.4 * u; c.translate(540, 800); c.scale(z, z); c.translate(-(540 - 88 * u), -(800 + 62 * u))
    elif mk == 1: z = 1.35; c.translate(540, 640); c.scale(z, z); c.translate(-540, -640)
    elif o.get("zoom"): z = 1.15 + .05 * t; c.translate(540, 800); c.scale(z, z); c.translate(-540, -780)
    c.drawImage(cctvplate(), 0, 0)
    c.save(); 
    if not mk: k = t if not o.get("zoom") else t * .5; c.translate(540 + 7 * math.sin(k * 5), 1262); q = (.98 + .035 * k); c.scale(q, q); c.translate(-540, -1262 + 3 * abs(math.sin(k * 5)))
    c.drawImage(gownfig(), 0, 0); c.restore()
    if mk == 1:
        a = ease((t - .3) / .5); y0 = 1262 - 795; [c.drawLine(540 - 240 * a, y, 540 + 240 * a, y, fill(RED, 1, stroke=5)) for y in (y0,)]; c.drawRect(skia.Rect.MakeXYWH(454, 442, 172, 84), fill(RED, a, stroke=5)); c.drawLine(250, y0, 250, 1262, fill(RED, a, stroke=5)); [c.drawLine(236, y, 264, y, fill(RED, a, stroke=5)) for y in (y0, 1262)]; text(c, "≈175 cm", 268, 1010, "bold", 38, RED, a)
    if mk == 2: a = ease((t - 1.0) / .4); c.drawOval(skia.Rect.MakeLTRB(451 - 34, 858 - 26, 451 + 34, 858 + 22), fill(RED, a, stroke=3))
    c.restore()
    p = fill("#000000", .20); [rect(c, 0, y, W, 3, p) for y in range(0, H, 8)]; r = random.Random(int(t * 24))
    for _ in range(80): rect(c, r.uniform(0, W), r.uniform(0, H), r.uniform(4, 60), 2, fill("#e9fff2", r.uniform(.05, .22)))
    yy = (t * 420) % (H + 300) - 150; rect(c, 0, yy, W, 120, fill("#d6ffe6", .05)); vig(c, .85)
    text(c, "CAM 02  18F", 70, 330, "mono", 42, "#dff5e6"); 
    if int(t * 2) % 2 == 0: circ(c, 890, 316, 14, fill(RED))
    text(c, "REC", 920, 330, "mono", 42, "#dff5e6"); hh, mm, ss = o["clock"].split(":"); text(c, f"{hh}:{mm}:{int(ss) + int(t):02d}", 70, 390, "mono", 42, "#dff5e6")
    for x, y, a, b in ((50, 270, 1, 1), (1030, 270, -1, 1), (50, 1290, 1, -1), (1030, 1290, -1, -1)): c.drawPath(poly([(x + 60 * a, y), (x, y), (x, y + 60 * b)], False), fill("#dff5e6", .7, stroke=5))

# ------------------------------------------------------------------ documents
ROWS = dict(policy=("人身保险单", [("被保险人", "林　晚"), ("受益人", "周予安"), ("保险金额", "8,000,000 元"), ("等待期", "30 天"), ("生效时间", "第31天 00:00")]),
            policy2=("人身保险单", [("被保险人", "许　曼"), ("受益人", "周　屿"), ("保险金额", "12,000,000 元"), ("等待期", "30 天"), ("生效时间", "已生效")]),
            marriage=("婚姻登记信息", [("姓名", "周屿（曾用名 周予安）"), ("配偶", "许　曼"), ("登记日期", "六年前"), ("婚姻状态", "已婚")]))
@functools.lru_cache(16)
def paper(kind):
    def f(c):
        rect(c, 110, 250, 860, 1240, fill("#000000", .5, blur=20)); rect(c, 100, 230, 880, 1240, fill("#efe6d2"))
        if kind == "victims":
            rect(c, 100, 230, 880, 120, fill("#24343b")); text(c, "意外身亡 · 关联人员", 540, 308, "serif", 56, "#efe6d2", align="c")
            for i, (n, a, w) in enumerate([("沈某", "24岁", "溺水"), ("赵某", "26岁", "坠楼")]):
                y = 420 + i * 420; rect(c, 160, y, 300, 350, fill("#b9c4c2")); c.save(); c.clipRect(skia.Rect.MakeXYWH(160, y, 300, 350)); circ(c, 310, y + 140, 74, fill("#4d5c60")); c.drawPath(svg(f"M 180 {y+360} C 190 {y+240} 430 {y+240} 440 {y+360} Z"), fill("#4d5c60")); c.drawPath(svg(f"M 232 {y+150} C 220 {y+30} 400 {y+30} 388 {y+150} C 400 {y+230} 220 {y+230} 232 {y+150} Z"), fill("#2c383c", .8)); circ(c, 310, y + 146, 52, fill("#7d8b8d")); c.restore()
                text(c, n, 510, y + 80, "serif", 76, "#221c14"); text(c, a, 700, y + 76, "med", 46, "#6b6150"); text(c, "死因：" + w, 510, y + 176, "bold", 56, "#8c1f1a"); text(c, "恋爱关系：周屿", 510, y + 250, "med", 42, "#4b4336"); text(c, "投保后第31天", 510, y + 316, "bold", 46, "#4b4336")
            return
        ti, rows = ROWS[kind]; cl = "#7a1f26" if kind != "marriage" else "#24343b"; rect(c, 100, 230, 880, 150, fill(cl)); text(c, ti, 540, 330, "serif", 78, "#f4e3bf", align="c", track=10); text(c, "No. 2359-0031-1802", 540, 436, "mono", 32, "#8f8470", align="c")
        for i, (k, v) in enumerate(rows):
            y = 520 + i * 158; text(c, k, 160, y + 62, "med", 42, "#7a705c"); text(c, v, 390 if len(v) < 11 else 350, y + 66, "serif", 60 if len(v) < 11 else 46, "#221c14"); rect(c, 160, y + 112, 760, 3, fill("#c9bfa8"))
        if kind != "marriage": c.save(); c.translate(800, 1330); c.rotate(-14); circ(c, 0, 0, 104, fill("#b8302a", .75, stroke=8)); text(c, "合同专用章", 0, 64, "bold", 30, "#b8302a", .8, align="c"); c.drawPath(poly([(38 * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5), -8 - 38 * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5)) for i in range(10)]), fill("#b8302a", .8)); c.restore(); text(c, "投保人签名", 160, 1370, "med", 36, "#7a705c"); text(c, "林晚" if kind == "policy" else "许曼", 380, 1376, "brush", 84, "#1b2a4a")
    return layer(f)
def doc(c, t, o):
    k, hl = o["kind"], o.get("hl", 0); c.drawImage(backdrop("study" if k != "marriage" and k != "victims" else "police"), 0, 0); c.save(); y = (520 + hl * 158 + 45) if k != "victims" else (600 + hl * 420); u = eio(t / .55); z = 1 + (.17 if k != "victims" else .06) * u + .012 * t; c.translate(540, 760); c.rotate(-1.2); c.scale(z, z); c.translate(-540, -(700 + (y - 760) * .42 * u)); c.drawImage(paper(k), 0, 0, SO)
    a = ease((t - .25) / .4)
    if k != "victims":
        v = ROWS[k][1][hl][1]; w = (tw(v, "serif", 60 if len(v) < 11 else 46) + 40) * a; rect(c, (390 if len(v) < 11 else 350) - 18, y - 36, w, 78, fill(AMBER, .55, blend="mul")); 
        if a > .9: c.drawRect(skia.Rect.MakeXYWH(136, y - 60, 808, 122), fill(RED, 1, stroke=6))
    else: c.drawRect(skia.Rect.MakeXYWH(136, 396 + hl * 420, 808, 398), fill(RED, a, stroke=7))
    c.restore(); rect(c, 0, 1180, W, 740, skia.Paint(Shader=lin(0, 1180, 0, 1920, [(0, ("#04090b", 0)), (.22, ("#04090b", .86)), (1, ("#04090b", 1))]))); vig(c, .7)

def mail(c, t, o):
    c.drawImage(chatbg("old"), 0, 0); u = ease(t / .4); c.translate(0, 60 * (1 - u)); rrect(c, 60, 300, 960, 950, 36, fill("#efe6d2")); text(c, "已发送", 110, 390, "bold", 38, "#8c1f1a"); text(c, "03:12", 970, 390, "mono", 44, "#8c1f1a", align="r"); text(c, "辞职申请", 110, 490, "serif", 84, "#221c14"); text(c, "发件人：林晚", 110, 570, "med", 40, "#6b6150"); rect(c, 110, 610, 860, 3, fill("#c9bfa8"))
    n = int(t * 22); L = ["本人因个人原因，即日起离职。", "不再接受任何形式的沟通。", "你们每一个人，都让我恶心。", "林晚"]; k = 0
    for i, l in enumerate(L): text(c, l[:max(0, n - k)], 110, 710 + i * 100, "med", 50, "#221c14" if i != 2 else "#8c1f1a"); k += len(l)
    if t > 1.6: a = min(1, (t - 1.6) * 4); rrect(c, 640, 1120, 320, 90, 45, fill("#8c1f1a", a)); text(c, "无法撤回", 800, 1181, "bold", 44, "#f4e3bf", a, align="c")

def shots(c, t, o):
    c.drawImage(chatbg("new"), 0, 0)
    for i, (r, x, y, L) in enumerate([(-6, 90, 330, ["她那个失忆，八成是装的", "你怎么受得了她"]), (5, 170, 760, ["说真的，她配不上你", "你值得更好的"])]):
        u = back((t - i * .7) / .4)
        if u <= 0: continue
        c.save(); c.translate(x + 400, y + 220); c.rotate(r); c.scale(u, u); c.translate(-400, -220); rrect(c, 0, 0, 800, 440, 24, fill("#000000", .5, blur=16)); rrect(c, 0, 0, 800, 440, 24, fill("#dfe6e4")); rrect(c, 0, 0, 800, 84, 24, fill("#24343b")); text(c, "苏禾", 400, 58, "bold", 40, BONE, align="c")
        for j, l in enumerate(L): yy = 116 + j * 150; c.drawImage(avatar("suhe", 46), 30, yy); w = tw(l, "med", 44) + 60; rrect(c, 146, yy, w, 100, 26, fill("#ffffff")); text(c, l, 176, yy + 66, "med", 44, "#1c2326")
        c.restore()
    if t > 1.7: a = min(1, (t - 1.7) * 5); c.save(); c.translate(560, 760); c.rotate(-12); s = 1 + .5 * (1 - ease((t - 1.7) / .2)); c.scale(s, s); c.drawRect(skia.Rect.MakeXYWH(-200, -80, 400, 150), fill(RED, a, stroke=12)); text(c, "伪造", 0, 42, "black", 118, RED, a, align="c", track=16); c.restore()

def keypad(c, t, o):
    c.drawImage(backdrop("study"), 0, 0); rrect(c, 230, 300, 620, 960, 60, fill("#0d1417")); rrect(c, 230, 300, 620, 960, 60, fill("#56666c", 1, stroke=6)); n = min(4, int(t / .24)); ok = t > 1.25
    for i in range(4): circ(c, 390 + i * 100, 420, 22, fill("#57e0a0" if ok else AMBER if i < n else "#2c383c"))
    code = "0921"; cur = code[n - 1] if 0 < n and not ok and (t % .24) < .14 else None
    for i, k in enumerate("123456789*0#"):
        x, y = 370 + (i % 3) * 170, 580 + (i // 3) * 165; on = k == cur; circ(c, x, y, 66, fill(AMBER if on else "#1c282d")); text(c, k, x, y + 22, "med", 62, "#17110a" if on else BONE, align="c")
    if ok: glow(c, 540, 420, 420, "#57e0a0", .4)
    vig(c, .7)

# ------------------------------------------------------------------ code + smart panel
CODE = [
 ["$ crontab -l -u linwan", "", "# 任务名称  wake_up.py", "59 23 * * *  ./wake_up.py", "", "状态      运行中", "所有者    林晚", "已执行    365 次", "创建时间  一年前  07-02 03:41"],
 ["# 如果你在读这段代码，", "# 说明他回来了。", "", "TARGET = \"周屿\"", "", "def watch(contact):", "    if contact.is_him():", "        wake_up(days=30)", "", "watch(emergency_contact)"],
 ["# 对不起，", "# 我没有直接告诉你真相。", "", "# 因为一年前，", "# 也有人告诉过我。", "# 我不信。", "", "# 人，只相信自己", "# 亲眼看见的。"],
 ["MSG = {", "  1: \"你还有30天。\",", "  2: \"别喝他的茶。\",", " 14: \"答应他。\",", " 30: \"******\",   # 已加密", "}", "", "# 证据，我藏好了。", "# 在只有我们", "# 知道的地方。"],
 ["# wake_up.py", "", "- SEND_TO = \"林晚\"", "", "+ SEND_TO = \"每一个", "+   不敢说出口的人\"", "", "$ git commit -m \"别怕\"", "$ run wake_up.py", "[ok] 23:59 已启动"]]
def code(c, t, o):
    p = o["part"]; c.drawPaint(fill("#0a1114")); glow(c, 540, 700, 900, "#2f746c", .16); rrect(c, 50, 300, 980, 980, 30, fill("#0f1b1f")); rrect(c, 50, 300, 980, 980, 30, fill("#ffffff", .12, stroke=3)); rrect(c, 50, 300, 980, 76, 30, fill("#1a292e")); [circ(c, 96 + i * 40, 338, 11, fill(k)) for i, k in enumerate((RED, AMBER, "#57b08a"))]; text(c, "wake_up.py", 540, 352, "mono", 34, "#a9c0c1", align="c")
    L = CODE[p]; n = int(t * (62, 34, 34, 34, 30)[p]); k = 0
    for i, l in enumerate(L):
        s = l[:max(0, n - k)]; y = 462 + i * 80; cl = "#7fc7a8" if l.startswith("#") else "#ef7a63" if l.startswith("-") else "#8fe0b0" if l.startswith(("+", "[ok]")) else "#f3c67a" if "=" in l or '"' in l else BONE
        hot = p == 0 and i == 8
        if hot and s: rect(c, 80, y - 54, 900, 76, fill(RED, .85)); cl = "#ffffff"
        if s: x = mtext(c, s, 100, y, 44, cl, cjk="bold" if l.startswith("#") or hot else "med")
        if s and len(s) < len(l) or (i == len(L) - 1 and n >= k + len(l) and int(t * 3) % 2): rect(c, (x if s else 100) + 6, y - 40, 22, 50, fill(AMBER))
        k += len(l) + 1
    vig(c, .6)

def panel(c, t, o):
    p = o["part"]; c.drawImage(backdrop("living"), 0, 0); rrect(c, 80, 290, 920, 990, 50, fill("#05090a")); rrect(c, 80, 290, 920, 990, 50, fill("#4a5a5f", 1, stroke=6)); rrect(c, 110, 320, 860, 930, 30, fill("#12302f" if p != 2 else "#16343a")); text(c, "准点", 160, 410, "serif", 60, AMBER); text(c, "提醒，从不迟到", 300, 404, "reg", 34, "#a9c9c4"); text(c, "14:32", 920, 408, "mono", 42, BONE, align="r"); rect(c, 150, 446, 780, 2, fill("#ffffff", .18))
    def row(y, k, v, a=1, big=54): text(c, k, 160, y, "med", 36, "#8fb5b0", a); text(c, v, 160, y + 78, "bold", big, BONE, a)
    ty = lambda s, t0, sp=9: s[:max(0, int((t - t0) * sp))]
    if p == 0:
        text(c, "今日提醒", 160, 540, "med", 40, "#8fb5b0"); [(rrect(c, 160, 570 + i * 130, 760, 106, 24, fill("#ffffff", .08)), text(c, s, 200, 638 + i * 130, "med", 44, BONE), text(c, h, 890, 638 + i * 130, "mono", 40, "#8fb5b0", align="r")) for i, (s, h) in enumerate([("给绿萝浇水", "09:00"), ("喝安神茶", "22:00")])]; a = .7 + .3 * math.sin(t * 5); rrect(c, 160, 900, 760, 130, 65, fill(AMBER, a)); text(c, "＋ 新建提醒", 540, 986, "bold", 56, "#17110a", align="c"); circ(c, 540 + 200 * (1 - ease(t / 1)), 1010 + 120 * (1 - ease(t / 1)), 40, fill("#ffffff", .45))
    if p in (1, 3):
        who, msg = ("小马", "恢复那个任务。快。") if p == 1 else ("苏禾", "外婆家，枣树下。求你。"); text(c, "新建提醒", 160, 530, "bold", 50, BONE); row(620, "发送给", ty(who, .1, 7)); row(800, "内容", ty(msg, .5, 8), 1, 60); a = 1 if t > 1.9 else .35; rrect(c, 160, 1040, 760, 130, 65, fill(AMBER, a)); text(c, "发送", 540, 1126, "bold", 56, "#17110a", align="c")
    if p == 4:
        u = back(t / .4); c.save(); c.translate(540, 700); c.scale(u, u); circ(c, 0, 0, 96, fill("#57b08a")); c.drawPath(svg("M -42 2 L -10 36 L 46 -30"), fill("#ffffff", 1, stroke=16)); c.restore(); text(c, "已发送给 苏禾", 540, 890, "bold", 58, BONE, align="c"); text(c, "外婆家，枣树下。求你。", 540, 980, "med", 50, "#a9c9c4", align="c")
    if p == 2:
        text(c, "收到新提醒", 160, 530, "bold", 50, BONE); c.drawImage(avatar("xiaoma", 60), 160, 580); text(c, "小马", 310, 654, "bold", 50, BONE); [(rrect(c, 160, 740 + i * 170, 760, 140, 26, fill("#ffffff", .1)), text(c, s, 200, 830 + i * 170, "med", 46, k)) for i, (s, k, t0) in enumerate([("✓ 任务已恢复运行".replace("✓ ", ""), "#8fe0b0", .3), ("附件：wake_up.py", AMBER, 1.6)]) if t > t0]
    c.drawPath(poly([(110, 320), (420, 320), (220, 1250), (110, 1250)]), fill("#ffffff", .03)); vig(c, .7)

UIS = dict(chat=chat, lock=lock, call=call, cctv=cctv, doc=doc, mail=mail, shots=shots, keypad=keypad, code=code, panel=panel, typing=chat)

# ------------------------------------------------------------------ typography cards
def big(c, t, o):
    L = o["zh"].split("\n"); c.drawPaint(fill(RED)); 
    c.drawPaint(skia.Paint(Shader=rad(540, 800, 1200, [(0, ("#ff6a45", .55)), (1, ("#8c1710", .75))]))); s = 1 + .35 * (1 - ease(t / .16)) + .012 * t; size = min(230, 900 / max(len(l) for l in L)); c.save(); c.translate(540, 800); c.scale(s, s)
    for i, l in enumerate(L): text(c, l, 0, (i - (len(L) - 1) / 2) * size * 1.25 + size * .36, "serif", size, "#140504", align="c")
    c.restore(); rect(c, 540 - 380 * ease(t / .3), 800 + len(L) * size * .62 + 60, 760 * ease(t / .3), 10, fill("#140504"))
    if t < .07: c.drawPaint(fill("#ffffff", .85))
