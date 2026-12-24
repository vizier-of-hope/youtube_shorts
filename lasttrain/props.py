"""Close-ups of 末班车守则. fn(c, t, o) draws a full frame: a generated photo of the prop, plus whatever the story needs written on it."""
import functools, math, random
from engine.gfx import *
from engine.scenes import vig
from lasttrain.look import sway, lamps, flicker, plate
from lasttrain.dsl import RULES

# where things are in each photo (1080x1920)
AT = dict(bag=(470, 1265), rules=(540, 760, 760, 1020, 0), ticket=(512, 1226, 400, 252, 4.6), badge=(487, 1276, 262, 330, .4), schedule=(530, 1022, 505, 755, -.3), wristband=(540, 790, 860, 130, -9), cake=(425, 1080), scratch=(540, 760), chain_floor=(540, 800),
          handle_in=(560, 1400), hand_rail=(520, 1400), speaker=(500, 1180), coat=(465, 480), recorder=(540, 962), cake2=(560, 790))          # where things are in the photos
INKC = "#1a1512"
NEAR = dict(ticket=2.05, badge=2.1, schedule=1.38, handle_in=1.5, speaker=1.6, recorder=1.45, cake2=1.3, hand_rail=1.4, cake=1.46, cap=1.2, coat=1.06, hands=1.08, statements=1.05, phone_broken=1.15, panel=1.08)          # how close the camera stands
def shot(c, name, t, k=.028, z0=1.03, v=.5, x=None, y=None, train=True):
    """photo with a slow push towards its subject, held above the captions; leaves the camera transform on so overlays stick to the prop"""
    a = AT.get(name, (540, 780)); x = a[0] if x is None else x; y = a[1] if y is None else y; z = NEAR.get(name, 1.03) * z0 / 1.03 + k * t; dx, dy, r = sway(t, .8) if train else (0, 0, 0); m = 16 if train else 0
    tx = min(max(540, 1080 + m - (1080 - x) * z), x * z - m); ty = min(max(780, 1920 + m - (1920 - y) * z), y * z - m); M = c.getTotalMatrix()          # never past the edge of the photo
    c.translate(tx + dx, ty + dy); c.rotate(r); c.scale(z, z); c.translate(-x, -y); c.drawImage(plate(f"props/{name}.jpg"), 0, 0, skia.SamplingOptions(skia.CubicResampler.Mitchell())); c.save(); c.setMatrix(M); vig(c, v); c.restore()
def ring_mark(c, x, y, rx, ry, t, color=RED, t0=.5):
    a = ease((t - t0) / .4); p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), -60, 359 * a); c.drawPath(p, fill(color, .9, stroke=8))
def glint(c, x, y, s): [c.drawLine(x - s * a, y - s * b, x + s * a, y + s * b, fill("#ffffff", .9, stroke=3.2, blur=1.2)) for a, b in ((1, 0), (0, 1))]; circ(c, x, y, s * .3, fill("#ffffff", .8, blur=8))
def tick(c, x, y, s, u):
    """a red marker tick, drawn in one stroke"""
    P = [(x - s * .5, y - s * .05), (x - s * .12, y + s * .36), (x + s * .62, y - s * .58)]; p = skia.Path(); p.moveTo(*P[0]); u = min(1, max(0, u)) * 1.35
    p.lineTo(*[P[0][i] + (P[1][i] - P[0][i]) * min(1, u / .35) for i in (0, 1)])
    if u > .35: p.lineTo(*[P[1][i] + (P[2][i] - P[1][i]) * min(1, u - .35) for i in (0, 1)])
    c.drawPath(p, fill("#c8281a", .92, stroke=s * .15))

# ------------------------------------------------------------------ the rules
NUM = "一二三四五六七"
def rule_lines(i): s = RULES[i]; return [s] if len(s) < 12 else [s[:s.index("，") + 1], s[s.index("，") + 1:]]
@functools.lru_cache(8)
def sheet(ticks, eight):
    """the page as it is taped to the door, 900 x 1230 units, handwriting in black marker"""
    def f(c):
        q = random.Random(4); text(c, "末 班 车 守 则", 450, 118, "brush", 96, INKC, .94, align="c"); y = 218
        for i in range(7):
            c.save(); c.translate(0, q.uniform(-2, 2)); c.rotate(q.uniform(-.35, .35)); text(c, NUM[i], 78, y + 6, "brush", 62, INKC, .92, align="c"); text(c, "、", 104, y + 4, "brush", 56, INKC, .9)
            for l in rule_lines(i): text(c, l, 142, y, "brush", 59, INKC, .92); y += 71
            c.restore(); y += 27
            if i + 1 in ticks: tick(c, 836, y - 104 + (0 if len(rule_lines(i)) == 1 else -34), 66, 1)
        text(c, "以上七条，有一条是假的。", 822, 1096, "brush", 44, "#5c5148", .92, align="r")
        if eight: c.save(); c.translate(450, 1190); c.rotate(-3.2); text(c, EIGHT, 0, 0, "brush", 66, "#c01636", .95, align="c"); c.restore()
    return layer(f, 900, 1230)
@functools.lru_cache(1)
def page():
    """the sheet itself: old A4 paper with fold lines, uneven tone, curled corners and four strips of tape, 960 x 1290 units"""
    def f(c):
        q = random.Random(9); c.save(); c.translate(30, 30); body = skia.Path(); body.moveTo(0, 4); body.lineTo(300, 0); body.lineTo(620, 5); body.lineTo(900, 1); body.lineTo(897, 420); body.lineTo(901, 860); body.quadTo(900, 1215, 872, 1229); body.lineTo(430, 1226); body.lineTo(4, 1231); body.lineTo(1, 700); body.close()
        c.save(); c.translate(10, 20); c.drawPath(body, fill("#000000", .60, blur=22)); c.restore(); c.drawPath(body, skia.Paint(Shader=lin(0, 0, 900, 1230, [(0, "#d9d2bf"), (.45, "#cfc7b2"), (1, "#aea58f")]), AntiAlias=True)); c.save(); c.clipPath(body, True)
        for _ in range(26): circ(c, q.uniform(0, 900), q.uniform(0, 1230), q.uniform(40, 190), fill(q.choice(("#8a7a58", "#f2ecdc")), q.uniform(.03, .08), blur=50))
        for y in (410, 820): rect(c, 0, y, 900, 3, fill("#6d624b", .45, blur=1.2)); rect(c, 0, y + 4, 900, 4, fill("#fffdf4", .40, blur=2)); rect(c, 0, y - 60, 900, 60, skia.Paint(Shader=lin(0, y - 60, 0, y, [(0, ("#000000", 0)), (1, ("#000000", .07))])))
        rect(c, 452, 0, 2.5, 1230, fill("#6d624b", .30, blur=1.2)); rect(c, 456, 0, 4, 1230, fill("#fffdf4", .30, blur=2))
        for _ in range(900): x, y = q.uniform(0, 900), q.uniform(0, 1230); a = q.uniform(0, 3.2); r = q.uniform(4, 22); c.drawLine(x, y, x + r * math.cos(a), y + r * math.sin(a), fill(q.choice(("#6d5f42", "#fffaf0")), q.uniform(.03, .10), stroke=1))
        c.restore(); c.restore()
        for x, y, a in ((70, 44, -38), (888, 44, 36), (66, 1240, 40), (890, 1236, -40)): c.save(); c.translate(x, y); c.rotate(a); rrect(c, -74, -24, 148, 48, 3, fill("#d8d3bd", .50)); rect(c, -74, -24, 148, 5, fill("#ffffff", .22)); [rect(c, -74 + k * 148 - 1, -24, 2, 48, fill("#000000", .18)) for k in (0, 1)]; c.restore()
    return layer(f, 960, 1290)
EIGHT = "八、写守则的人，不能下车。"
def ypos(i): return 218 + sum(71 * len(rule_lines(k)) + 27 for k in range(i))
def rules(c, t, o):
    n = o.get("focus", 0); tk = tuple(o.get("ticks") or o.get("base") or ()); new = set(o.get("ticks") or ()) - set(o.get("base") or ()); eight = o.get("eight") or n == 9
    x, y, w, h, rot = AT["rules"]; k = min(w / 960, h / 1290); fy = dict([(8, 1080), (9, 1170)]).get(n) or (ypos(n - 1) + (24 if len(rule_lines(n - 1)) > 1 else -12) if n else 615); u = ease(t / .45) if n else 0; z = 1.0 + .012 * t + (.52 * u if n else 0)
    cy = min(max(y + (fy - 615) * k, 800 / z), 1905 - 1130 / z);          # never past the edge of the photo
    dx, dy, r = sway(t, .8); M = c.getTotalMatrix(); c.translate(540 + dx, 790 + dy); c.rotate(r + .5 * u); c.scale(z, z); c.translate(-(540 + (x - 540) * u), -(790 + (cy - 790) * u)); c.drawImage(plate("props/rules.jpg"), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.translate(-450, -615)
    c.drawImage(page(), -30, -30, SO)
    if n and n < 8:
        L = rule_lines(n - 1); y0 = ypos(n - 1); ww = max(tw(l, "brush", 59) for l in L); rrect(c, 130, y0 - 58, (ww + 26) * ease((t - .3) / .5), 71 * len(L) + 8, 8, skia.Paint(Color=col("#e3a13a", .42), BlendMode=skia.BlendMode.kMultiply))
    c.drawImage(sheet(tuple(sorted(set(tk) - new)), eight), 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kMultiply))
    for j, i in enumerate(sorted(new)): tick(c, 836, ypos(i) - 104 + (0 if len(rule_lines(i - 1)) == 1 else -34), 66, (t - .35 - .1 * j) / .3)
    c.restore(); lamps(c, t, .10); vig(c, .62); c.setMatrix(M); rect(c, 0, 1090, W, 830, skia.Paint(Shader=lin(0, 1090, 0, 1920, [(0, ("#04090b", 0)), (.24, ("#04090b", .80)), (.50, ("#04090b", .86)), (1, ("#04090b", .92))])))          # captions sit on the lower third

# ------------------------------------------------------------------ writing on other props
def on(c, name, fn, unit):
    """draw fn(c, w, h) on the flat part of a prop, in units where its width is `unit`"""
    x, y, w, h, rot = AT[name]; c.save(); c.translate(x, y); c.rotate(rot); k = w / unit; c.scale(k, k); fn(c, unit, h / k); c.restore()
def ticket(c, t, o):
    shot(c, "ticket", t, .05)          # the thumb covers the lower left, so everything is written above it
    def front(c, w, h): text(c, "七号线 · 末班车", 0, -h * .27, "serif", 50, "#3a2a1c", .92, align="c"); rect(c, -w * .43, -h * .22, w * .86, 2, fill("#3a2a1c", .5)); text(c, "请遵守守则", 0, h * .04, "brush", 76, "#8c1f18", .95, align="c"); text(c, "单程票", w * .27, h * .30, "serifm", 38, "#3a2a1c", .85, align="c")
    def back(c, w, h): s = o["back"]; i = s.index("，") + 1; text(c, s[:i], 0, -h * .20, "brush", 70, INKC, .94, align="c"); text(c, s[i:], 0, h * .05, "brush", 70, INKC, .94, align="c")
    on(c, "ticket", back if o.get("back") else front, 520)
def badge(c, t, o):
    shot(c, "badge", t, .035)
    def f(c, w, h): text(c, "地铁七号线", 0, -h * .22, "bold", 38, "#1d4a52", align="c"); text(c, "江　雨", 0, h * .06, "serif", 84, "#1a1512", align="c"); text(c, "信号工程师", 0, h * .28, "bold", 34, "#5a6668", align="c")
    on(c, "badge", f, 460)
def schedule(c, t, o):
    x, y, w, h, rot = AT["schedule"]; n = o.get("focus"); shot(c, "schedule", t, .03, y=y)
    def f(c, w, h):
        text(c, "夜间施工计划", 0, -h * .36, "serif", 74, INKC, align="c"); text(c, "七号线 · 凌晨", 0, -h * .29, "med", 36, "#6a5d4b", align="c")
        for i, (a, b) in enumerate((("00:30", "全线停运"), ("01:20", "接触网检修"), ("03:40", "隧道巡查"), ("05:12", "工程车进入隧道"), ("05:50", "首班车准备"))):
            yy = -h * .17 + i * h * .115; rect(c, -w * .44, yy + 24, w * .88, 2, fill("#8d8067", .5))
            if i == 3: rrect(c, -w * .46, yy - 50, w * .92 * ease((t - .4) / .5), 72, 6, fill("#e0452c", .26))
            text(c, a, -w * .42, yy, "mono", 50, "#8c1109" if i == 3 else INKC); text(c, b, -w * .10, yy, "bold" if i == 3 else "med", 48, INKC)
    on(c, "schedule", f, 700)
@functools.lru_cache(1)
def band():
    """a hospital wristband cut open and laid flat, 1000 x 240"""
    def f(c):
        q = random.Random(4); body = skia.Path(); body.moveTo(24, 92); body.quadTo(500, 58, 930, 86); body.quadTo(984, 92, 984, 140); body.quadTo(984, 188, 930, 192); body.quadTo(500, 166, 24, 196); body.quadTo(8, 144, 24, 92); body.close()
        c.save(); c.translate(8, 16); c.drawPath(body, fill("#000000", .55, blur=13)); c.restore(); c.drawPath(body, skia.Paint(Shader=lin(0, 66, 0, 196, [(0, "#ffffff"), (.35, "#e6eaea"), (.8, "#c3caca"), (1, "#a3abac")]), AntiAlias=True)); c.save(); c.clipPath(body, True)
        for k in range(9): circ(c, 726 + k * 27, 134 + k * .6, 7, fill("#4a5052")); circ(c, 727 + k * 27, 136 + k * .6, 6, fill("#8b9395"))
        rrect(c, 60, 78, 640, 104, 8, fill("#fbfcfa", .92)); rrect(c, 60, 78, 640, 104, 8, fill("#9aa3a4", .8, stroke=2)); rect(c, 60, 78, 12, 104, fill("#c33a34")); x = 566
        while x < 684: w = q.choice((2, 3, 5)); rect(c, x, 92, w, 62, fill("#20262a")); x += w + q.choice((2, 3, 4))
        text(c, "00417-F", 568, 174, "mono", 18, "#20262a"); text(c, "无名氏　女", 92, 128, "bold", 46, "#20262a"); text(c, "入院：三年前  11月12日", 92, 168, "med", 29, "#20262a")
        for _ in range(60): a, b = q.uniform(20, 980), q.uniform(70, 190); c.drawLine(a, b, a + q.uniform(-30, 30), b + q.uniform(-6, 6), fill(q.choice(("#6d7678", "#ffffff")), q.uniform(.10, .35), stroke=1))
        c.restore(); c.drawPath(body, fill("#7d8587", .6, stroke=2))
    return layer(f, 1000, 240)
def wristband(c, t, o):
    n = o.get("focus"); shot(c, "wristband", t, .05, 1.42 if n else 1.03); x, y, w, h, rot = AT["wristband"]; c.save(); c.translate(x, y); c.rotate(rot); c.scale(w / 1000, w / 1000); c.drawImage(band(), -500 if not n else -440, -130, SO); c.restore()
@functools.lru_cache(1)
def candles():
    """an unopened little box of birthday candles, 360 x 240"""
    def f(c):
        rrect(c, 26, 34, 320, 200, 8, fill("#000000", .6, blur=12)); rrect(c, 16, 16, 320, 200, 8, skia.Paint(Shader=lin(16, 16, 336, 216, [(0, "#e9dcc6"), (1, "#b3a48d")]), AntiAlias=True)); rrect(c, 32, 66, 288, 136, 5, fill("#5d5348"))
        for k in range(9): a = 46 + k * 31; h = ("#d8798a", "#e9e2d2", "#7fb0c0")[k % 3]; rect(c, a, 86, 15, 112, skia.Paint(Shader=lin(a, 0, a + 15, 0, [(0, "#6b6259"), (.35, h), (1, "#575049")]), AntiAlias=True)); rect(c, a + 6, 74, 3, 13, fill("#e8e2d8")); [c.drawLine(a, 104 + m * 24, a + 15, 96 + m * 24, fill("#ffffff", .55, stroke=3)) for m in range(4)]
        c.drawPath(poly([(40, 70), (150, 70), (70, 198), (40, 198)]), fill("#ffffff", .13)); text(c, "生日蜡烛", 176, 54, "bold", 32, "#a8404f", align="c")
    return layer(f, 360, 240)
def cake(c, t, o): shot(c, "cake", t, .03, train=False); c.save(); c.translate(520, 1262); c.rotate(-9); c.scale(.92, .60); c.drawImage(candles(), -180, -120, SO); c.drawImage(candles(), -180, -120, SO, skia.Paint(ColorFilter=skia.ColorFilters.Blend(col("#12202c", .42), skia.BlendMode.kSrcATop))); c.restore()
def recorder(c, t, o): shot(c, "recorder", t, .04); x, y = AT["recorder"][:2]; circ(c, x, y, 9 + 3 * math.sin(t * 6), fill(RED, .9, blur=2)); glow(c, x, y, 70, RED, .5)
@functools.lru_cache(1)
def keyimg():
    """a railway socket key: T handle, round shaft, three-sided end, on a snapped chain. 700 x 1100"""
    def f(c):
        q = random.Random(3); cyl = lambda x0, x1: skia.Paint(Shader=lin(x0, 0, x1, 0, [(0, "#3b4245"), (.22, "#e9eeee"), (.42, "#a4adaf"), (.72, "#596164"), (.92, "#8d9698"), (1, "#2c3234")]), AntiAlias=True)
        def shadow(p): c.save(); c.translate(22, 34); c.drawPath(p, fill("#000000", .6, blur=20)); c.restore()
        bar = skia.Path(); bar.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(110, 210, 480, 96), 46, 46)); shaft = poly([(300, 300), (400, 300), (396, 800), (304, 800)]); head = poly([(272, 790), (428, 790), (428, 985), (272, 985)]); [shadow(x) for x in (bar, shaft, head)]
        c.drawPath(shaft, cyl(300, 400)); c.drawPath(bar, skia.Paint(Shader=lin(0, 210, 0, 306, [(0, "#4a5254"), (.25, "#eef2f2"), (.5, "#a7b0b2"), (.8, "#545c5f"), (1, "#2a3032")]), AntiAlias=True)); c.drawPath(head, cyl(272, 428)); rect(c, 272, 790, 156, 9, fill("#1d2325", .6)); rect(c, 272, 930, 156, 5, fill("#1d2325", .5))
        e = skia.Rect.MakeLTRB(272, 950, 428, 1036); c.drawOval(e, fill("#7b8487")); c.drawOval(e, fill("#e5eaea", .8, stroke=4)); c.drawPath(poly([(350, 964), (406, 1012), (294, 1012)]), fill("#050708")); c.drawPath(poly([(350, 964), (406, 1012), (294, 1012)]), fill("#c9d0d1", .7, stroke=3))
        circ(c, 350, 170, 52, fill("#aab3b5", 1, stroke=20)); circ(c, 347, 166, 52, fill("#ffffff", .5, stroke=4))
        for _ in range(130): x, y = q.uniform(120, 580), q.uniform(212, 304); c.drawLine(x, y, x + q.uniform(-26, 26), y + q.uniform(-5, 5), fill(q.choice(("#ffffff", "#15191b")), q.uniform(.08, .35), stroke=q.uniform(.7, 1.8)))
        for _ in range(170): x, y = q.uniform(302, 398), q.uniform(310, 980); c.drawLine(x, y, x + q.uniform(-4, 4), y + q.uniform(-34, 34), fill(q.choice(("#ffffff", "#15191b")), q.uniform(.08, .35), stroke=q.uniform(.7, 1.8)))
        for sgn, n in ((-1, 9), (1, 7)):
            for k in range(n): x = 350 + sgn * (26 + k * 34); y = 116 - 44 * math.sin(k * .42) + (k * 3) ** 1.35 * .5; c.save(); c.translate(x, y); c.rotate(sgn * (-30 + k * 13)); c.drawOval(skia.Rect.MakeLTRB(-23, -11 if k % 2 else -5, 23, 11 if k % 2 else 5), fill("#c4cccd", 1, stroke=6)); c.drawOval(skia.Rect.MakeLTRB(-24, -12 if k % 2 else -6, 22, 10 if k % 2 else 4), fill("#ffffff", .45, stroke=2)); c.restore()
    return layer(f, 700, 1100)
def metal(c, t, zoom, at, dark=.0):
    """a plain part of the old door, very close"""
    c.save(); c.scale(zoom, zoom); c.drawImage(plate("places/door4.jpg"), -at[0], -at[1], SO); c.restore(); c.drawPaint(fill("#05090b", dark))
def key(c, t, o):
    dx, dy, r = sway(t, .8); z = 1 + .05 * t; c.translate(540 + dx, 780 + dy); c.scale(z, z); c.rotate(r - 24 + 2.4 * math.sin(t * 1.1)); c.save(); c.rotate(24); c.translate(-640, -860); metal(c, t, 2.4, (400, 980), .30); c.restore(); c.scale(.92, .92); c.drawImage(keyimg(), -350, -560, SO); u = (t * .7) % 1.5; glint(c, 8, 300, 60 * math.sin(u * 3.14)) if u < 1 else None; c.scale(1 / .92, 1 / .92); c.rotate(24); c.translate(-540, -780); vig(c, .7)
@functools.lru_cache(1)
def necklace():
    """the plain silver curb chain she always wears, torn open: 1000 x 1000"""
    def f(c):
        q = random.Random(12); path = skia.Path(); path.moveTo(170, 250); path.cubicTo(330, 90, 560, 170, 640, 330); path.cubicTo(720, 500, 420, 520, 400, 680); path.cubicTo(384, 830, 640, 880, 830, 740)
        m = skia.PathMeasure(path, False); L = m.getLength(); n = int(L / 23); P = [m.getPosTan(k * L / n) for k in range(n + 1)]; P = [(p.x(), p.y(), math.degrees(math.atan2(v.y(), v.x()))) for p, v in P]
        c.save(); c.translate(11, 17); c.drawPath(path, fill("#000000", .62, stroke=24, blur=9)); c.restore()
        def link(x, y, a, k, open_=False):
            b = max(.10, min(1, .58 + .34 * math.sin(math.radians(2 * a + 60)) + q.gauss(0, .20))); h = q.random() > .80; tone = lambda v: skia.Color(*[int(max(0, min(255, 255 * v * m))) for m in (.93, .98, 1.0)])          # every link catches the light differently
            c.save(); c.translate(x, y); c.rotate(a + (40 if k % 2 else 29) + q.uniform(-4, 4)); r = skia.Rect.MakeLTRB(-20, -11, 20, 11); arc = (30, 285, False) if open_ else (0, 360, False)
            c.drawArc(r, *arc, fill("#06090a", .75, stroke=9.6, blur=.6)); c.drawArc(r, *arc, skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(-16, -14), skia.Point(16, 14)], [tone(.50 + .52 * b), tone(.30 + .50 * b), tone(.13 + .22 * b), tone(.34 + .46 * b)], [0, .38, .72, 1]), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7.5))
            c.drawArc(skia.Rect.MakeLTRB(-21, -12, 19, 10), 195 + q.uniform(-15, 15), 46, False, fill("#ffffff", .95 if h else .55 * b, stroke=2.6, blur=.8)); circ(c, -13, -9, 5, fill("#ffffff", .55, blur=5)) if h else None; c.restore()
        [link(x, y, a, k, k in (0, n)) for k, (x, y, a) in enumerate(P)]; link(888, 812, 65, 1, True)          # the link that gave way, a little apart
        c.save(); c.translate(P[0][0] - 34, P[0][1] + 34); c.rotate(-48); rrect(c, -40, -13, 58, 26, 13, fill("#06090a", .9, stroke=10)); rrect(c, -40, -13, 58, 26, 13, fill("#8d979a", 1, stroke=7)); rrect(c, -41, -15, 58, 26, 13, fill("#ffffff", .5, stroke=2, blur=.6)); c.restore()
        c.drawPaint(skia.Paint(Shader=lin(100, 100, 900, 900, [(0, ("#000000", 0)), (1, ("#000000", .28))]), BlendMode=skia.BlendMode.kSrcATop))
    return blurred(layer(f, 1000, 1000), .5)
def chain_floor(c, t, o):
    n = o.get("focus"); shot(c, "chain_floor", t, .05, 1.42 if n else 1.03); x, y = AT["chain_floor"]; c.save(); c.translate(x, y); c.scale(.80, .80); c.drawImage(necklace(), -510, -500, SO); c.restore(); u = (t * .8) % 1.6
    if u < 1: glint(c, x + 304, y + 246, 54 * math.sin(u * 3.14))
    if flicker(t): c.drawPaint(fill("#000000", flicker(t)))
# the scratched words: a brush glyph filled with short hard hairpin strokes, bright metal where the paint is gone
@functools.lru_cache(4)
def scratched(s, size=168):
    w, h = int(tw(s, "brush", size)) + 80, int(size * 1.7); q = random.Random(11); g = font("brush", size); gl = g.textToGlyphs(s); xs = g.getWidths(gl); path = skia.Path(); x = 40
    for k, a in zip(gl, xs):
        p = g.getPath(k); x += a
        if p: p.offset(x - a, size * 1.2); path.addPath(p)
    def f(c):
        c.save(); c.translate(3, 4); c.drawPath(path, fill("#000000", .7, blur=2)); c.restore(); c.drawPath(path, fill("#7d8583", .85)); c.save(); c.clipPath(path, True)
        for _ in range(int(w * 5.5)): a = q.gauss(-1.05, .22); r = q.uniform(8, 30); u, v = q.uniform(0, w), q.uniform(0, h); c.drawLine(u, v, u + r * math.cos(a), v + r * math.sin(a), fill(q.choice(("#f4f7f4", "#dfe6e2", "#2b3030")), q.uniform(.35, .95), stroke=q.uniform(.8, 2.0)))
        c.restore()
        for _ in range(26): u, v = q.uniform(30, w - 40), q.uniform(size * .4, size * 1.35); a = q.gauss(-1.0, .3); r = q.uniform(14, 40); c.drawLine(u, v, u + r * math.cos(a), v + r * math.sin(a), fill("#dfe6e2", q.uniform(.12, .35), stroke=1.1))          # slips of the pin
    return layer(f, w, h)
def scratch(c, t, o):
    n = o.get("n", 0); x, y = AT["scratch"][:2]; z = 1.02 + .14 * min(n, 1) + .03 * t; dx, dy, r = sway(t, .8); c.translate(x + dx, y + dy); c.scale(z, z); c.translate(-x, -y); c.save(); c.translate(-60, -60); metal(c, t, 2.2, (420, 1010), .10); c.restore(); a = scratched("我没死。"); b = scratched("她知道。")
    def put(im, yy, u): w, h = im.width(), im.height(); c.save(); c.translate(x - w / 2, yy); c.rotate(-2.5); c.clipRect(skia.Rect.MakeWH(w * min(1, max(0, u)), h)); c.drawImage(im, 0, 0, SO); c.restore()
    if n: put(a, y - 250, (t - .15) / .7 if n == 1 else 1)
    if n > 1: put(b, y - 20, (t - .15) / .7)
    lx = x + (60 * math.sin(t * 1.1)); c.drawPaint(skia.Paint(Shader=rad(lx, y - 20, 760, [(0, ("#000000", 0)), (.55, ("#000000", .10)), (1, ("#000000", .86))]))); glow(c, lx, y - 20, 420, "#dff0ff", .13)
@functools.lru_cache(1)
def lockplate():
    """a railway door lock: brushed steel disc, triangular socket worn bright by the key. 900 x 900"""
    def f(c):
        q = random.Random(5); circ(c, 462, 474, 330, fill("#000000", .65, blur=26)); circ(c, 450, 450, 330, skia.Paint(Shader=skia.GradientShader.MakeSweep(450, 450, [col(x) for x in ("#c9cfd0", "#6f787b", "#d9dedd", "#5c6467", "#b9c0c1", "#737c7f", "#c9cfd0")]), AntiAlias=True))
        for _ in range(420): r = q.uniform(120, 326); a = q.uniform(0, 360); c.drawArc(skia.Rect.MakeLTRB(450 - r, 450 - r, 450 + r, 450 + r), a, q.uniform(8, 60), False, fill(q.choice(("#ffffff", "#1c2224")), q.uniform(.04, .16), stroke=q.uniform(.7, 1.8)))
        circ(c, 450, 450, 330, fill("#20272a", .9, stroke=7)); circ(c, 447, 447, 322, fill("#ffffff", .35, stroke=3)); circ(c, 450, 450, 186, fill("#1b2123", .75, stroke=9)); circ(c, 450, 450, 178, skia.Paint(Shader=rad(410, 400, 260, [(0, "#8d9799"), (1, "#3a4246")]), AntiAlias=True))
        tri = lambda r: poly([(450 + r * math.sin(a), 450 - r * math.cos(a)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)]); c.drawPath(tri(132), fill("#d5dbdb", .8, stroke=10)); c.drawPath(tri(126), skia.Paint(Shader=lin(450, 320, 450, 520, [(0, "#000000"), (1, "#14191b")]), AntiAlias=True))
        for _ in range(38): a = q.uniform(0, 6.28); r = q.uniform(95, 180); b = a + q.uniform(-.35, .35); r2 = r + q.uniform(10, 60); c.drawLine(450 + r * math.cos(a), 450 + r * math.sin(a), 450 + r2 * math.cos(b), 450 + r2 * math.sin(b), fill("#eef2f2", q.uniform(.25, .75), stroke=q.uniform(1, 2.4)))
        for k in range(4): a = math.pi / 4 + k * math.pi / 2; x, y = 450 + 262 * math.cos(a), 450 + 262 * math.sin(a); circ(c, x, y, 26, fill("#4b5457")); circ(c, x, y, 26, fill("#161b1d", .9, stroke=4)); c.drawLine(x - 16, y + 9, x + 16, y - 9, fill("#0d1113", .95, stroke=6))
    return layer(f, 900, 900)
def lock(c, t, o):
    dx, dy, r = sway(t, .8); z = 1.0 + .05 * t; c.translate(540 + dx, 790 + dy); c.rotate(r); c.scale(z, z); c.save(); c.scale(2.6, 2.6); c.drawImage(plate("places/door4.jpg"), -640, -1500, SO); c.restore(); c.drawImageRect(lockplate(), skia.Rect.MakeXYWH(-330, -330, 660, 660), SO); c.translate(-540, -790)
    x = -200 + 1500 * ((t * .35) % 1.2); c.drawPaint(skia.Paint(Shader=lin(x - 260, 0, x + 260, 140, [(0, ("#dfeeee", 0)), (.5, ("#dfeeee", .16)), (1, ("#dfeeee", 0))]), BlendMode=skia.BlendMode.kScreen)); vig(c, .6)
@functools.lru_cache(1)
def marker():
    """a red marker pen, 640 x 130"""
    def f(c):
        q = random.Random(8); sh = lambda st: skia.Paint(Shader=lin(0, 20, 0, 110, st), AntiAlias=True); rrect(c, 24, 34, 600, 88, 40, fill("#000000", .55, blur=14)); rrect(c, 20, 20, 420, 84, 20, sh([(0, "#8f9694"), (.2, "#f4f5f2"), (.5, "#d5d8d4"), (1, "#6f7674")])); rrect(c, 412, 14, 208, 96, 26, sh([(0, "#5e0d0a"), (.2, "#ff6a56"), (.5, "#c8281a"), (1, "#4d0906")])); rect(c, 408, 22, 9, 80, fill("#3c0705", .8))
        rrect(c, 520, 4, 96, 16, 8, fill("#8d1a12")); text(c, "油性记号笔", 74, 76, "bold", 38, "#b3231a", .9); rect(c, 280, 48, 96, 5, fill("#b3231a", .8)); rect(c, 280, 62, 70, 5, fill("#b3231a", .5)); [rect(c, q.uniform(30, 600), q.uniform(24, 100), q.uniform(6, 40), 1.2, fill("#ffffff", q.uniform(.1, .4))) for _ in range(40)]
    return layer(f, 640, 130)
def bag(c, t, o):
    dx, dy, r = sway(t, .8); z = 1.9 + .05 * t; x, y = AT["bag"]; M = c.getTotalMatrix(); c.translate(540 + dx, 760 + dy); c.rotate(r); c.scale(z, z); c.translate(-x, -y); c.drawImage(plate("props/bag.jpg"), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.save(); c.translate(x - 40, y + 84); c.rotate(14); c.scale(.42, .42); c.drawImage(marker(), 0, 0, SO); c.restore(); c.setMatrix(M); vig(c, .5)
def coat(c, t, o): shot(c, "coat", t, .05); c.drawPaint(fill("#000000", flicker(t))) if flicker(t) else None
def panel(c, t, o):
    shot(c, "panel", t); q = random.Random(int(t * 12))
    if q.random() > .72: glow(c, q.uniform(300, 780), q.uniform(500, 1000), q.uniform(120, 260), "#d6ecff", .7)
def handle_in(c, t, o): shot(c, "handle_in", t, .06); x, y = AT["handle_in"]; glow(c, x, y, 380, RED, .16 + .10 * math.sin(t * 6))
def cake2(c, t, o): shot(c, "cake2", t, .03, train=False); x, y = AT["cake2"]; glow(c, x, y, 200 + 16 * math.sin(t * 9) + 9 * math.sin(t * 23), "#ffcf7a", .5)
def hand_rail(c, t, o):
    """three taps: the picture itself gives a tiny dip on each"""
    d = sum(7 * math.exp(-(t - a) * 16) * math.sin((t - a) * 40) for a in (0, .55, 1.10) if t > a); c.translate(0, d); shot(c, "hand_rail", t, .03, train=False); x, y = AT["hand_rail"]
    for a in (0, .55, 1.10):
        u = (t - a) / .9
        if 0 < u < 1: circ(c, x, y, 40 + 230 * u, fill("#fff1cf", .34 * (1 - u) ** 2, stroke=4, blur=2))
def plain(name, k=.03, train=True): return lambda c, t, o: shot(c, name, t, k, train=train)
INS = dict(rules=rules, ticket=ticket, badge=badge, schedule=schedule, wristband=wristband, recorder=recorder, key=key, chain_floor=chain_floor, scratch=scratch, coat=coat, panel=panel, handle_in=handle_in, cake2=cake2, hand_rail=hand_rail,
           speaker=plain("speaker", .05), cap=plain("cap"), bag=bag, cake=cake, lock=lock, statements=plain("statements", train=False), phone_broken=plain("phone_broken", .04), hands=plain("hands", .05))
