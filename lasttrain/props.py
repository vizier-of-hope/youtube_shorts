"""Close-ups of 末班车守则. fn(c, t, o) draws a full frame: a generated photo of the prop, plus whatever the story needs written on it."""
import functools, math, random
from engine.gfx import *
from engine.scenes import vig
from lasttrain.look import sway, lamps, flicker, plate
from lasttrain.dsl import RULES

# where things are in each photo (1080x1920)
AT = dict(rules=(540, 760, 760, 1020, 0), ticket=(540, 800, 420, 250, 0), badge=(540, 800, 400, 260, 0), schedule=(540, 760, 640, 860, 0), wristband=(540, 800, 420, 130, 0), scratch=(540, 760), chain_floor=(540, 800), chain_hand=(540, 800), key=(540, 800), lock=(540, 800),
          handle_in=(540, 800), hand_rail=(540, 800), speaker=(540, 700), lipstick=(540, 800), coat=(540, 700), recorder=(540, 800), cake2=(540, 700))
INKC = "#1a1512"
def shot(c, name, t, k=.028, z0=1.03, v=.5, x=None, y=None, train=True):
    """photo with a slow push towards its subject; leaves the camera transform on so overlays stick to the prop"""
    a = AT.get(name, (540, 780)); x = a[0] if x is None else x; y = a[1] if y is None else y; z = z0 + k * t; dx, dy, r = sway(t, .8) if train else (0, 0, 0)
    c.translate(x + dx, y + dy); c.rotate(r); c.scale(z, z); c.translate(-x, -y); c.drawImage(plate(f"props/{name}.jpg"), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); vig(c, v)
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
EIGHT = "八、写守则的人，不能下车。"
def ypos(i): return 218 + sum(71 * len(rule_lines(k)) + 27 for k in range(i))
def rules(c, t, o):
    n = o.get("focus", 0); tk = tuple(o.get("ticks") or o.get("base") or ()); new = set(o.get("ticks") or ()) - set(o.get("base") or ()); eight = o.get("eight") or n == 9
    x, y, w, h, rot = AT["rules"]; k = min(w / 960, h / 1290); fy = dict([(8, 1080), (9, 1170)]).get(n) or (ypos(n - 1) + (24 if len(rule_lines(n - 1)) > 1 else -12) if n else 615); u = ease(t / .45) if n else 0; z = 1.0 + .012 * t + (.52 * u if n else 0)
    cy = y + (fy - 615) * k; dx, dy, r = sway(t, .8); c.translate(540 + dx, 790 + dy); c.rotate(r + .5 * u); c.scale(z, z); c.translate(-(540 + (x - 540) * u), -(790 + (cy - 790) * u)); c.drawImage(plate("props/rules.jpg"), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.translate(-450, -615)
    if n and n < 8:
        L = rule_lines(n - 1); y0 = ypos(n - 1); ww = max(tw(l, "brush", 59) for l in L); rrect(c, 130, y0 - 58, (ww + 26) * ease((t - .3) / .5), 71 * len(L) + 8, 8, skia.Paint(Color=col("#e3a13a", .42), BlendMode=skia.BlendMode.kMultiply))
    c.drawImage(sheet(tuple(sorted(set(tk) - new)), eight), 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kMultiply))
    for j, i in enumerate(sorted(new)): tick(c, 836, ypos(i) - 104 + (0 if len(rule_lines(i - 1)) == 1 else -34), 66, (t - .35 - .1 * j) / .3)
    c.restore(); lamps(c, t, .10); vig(c, .62)

# ------------------------------------------------------------------ writing on other props
def on(c, name, fn, unit):
    """draw fn(c, w, h) on the flat part of a prop, in units where its width is `unit`"""
    x, y, w, h, rot = AT[name]; c.save(); c.translate(x, y); c.rotate(rot); k = w / unit; c.scale(k, k); fn(c, unit, h / k); c.restore()
def ticket(c, t, o):
    shot(c, "ticket", t, .04)
    def front(c, w, h): text(c, "七号线 · 末班车", 0, -h * .18, "serif", 58, "#3a2a1c", .92, align="c"); text(c, "单程票", 0, h * .02, "serifm", 40, "#3a2a1c", .85, align="c"); text(c, "请遵守守则", 0, h * .26, "brush", 74, "#8c1f18", .95, align="c")
    def back(c, w, h): s = o["back"]; i = s.index("，") + 1; text(c, s[:i], 0, -h * .08, "brush", 76, INKC, .94, align="c"); text(c, s[i:], 0, h * .22, "brush", 76, INKC, .94, align="c")
    on(c, "ticket", back if o.get("back") else front, 520)
def badge(c, t, o):
    shot(c, "badge", t, .035)
    def f(c, w, h): text(c, "地铁七号线", 0, -h * .22, "bold", 38, "#1d4a52", align="c"); text(c, "江　雨", 0, h * .06, "serif", 84, "#1a1512", align="c"); text(c, "信号工程师", 0, h * .28, "bold", 34, "#5a6668", align="c")
    on(c, "badge", f, 460)
def schedule(c, t, o):
    x, y, w, h, rot = AT["schedule"]; n = o.get("focus"); shot(c, "schedule", t, .05, y=y + h * .12)
    def f(c, w, h):
        text(c, "夜间施工计划", 0, -h * .36, "serif", 74, INKC, align="c"); text(c, "七号线 · 凌晨", 0, -h * .29, "med", 36, "#6a5d4b", align="c")
        for i, (a, b) in enumerate((("00:30", "全线停运"), ("01:20", "接触网检修"), ("03:40", "隧道巡查"), ("05:12", "工程车进入隧道"), ("05:50", "首班车准备"))):
            yy = -h * .17 + i * h * .115; rect(c, -w * .44, yy + 24, w * .88, 2, fill("#8d8067", .5))
            if i == 3: rrect(c, -w * .46, yy - 50, w * .92 * ease((t - .4) / .5), 72, 6, fill("#e0452c", .30))
            text(c, a, -w * .42, yy, "mono", 50, RED if i == 3 else INKC); text(c, b, -w * .10, yy, "bold" if i == 3 else "med", 48, INKC)
    on(c, "schedule", f, 700)
def wristband(c, t, o):
    n = o.get("focus"); shot(c, "wristband", t, .05, 1.35 if n else 1.03)
    def f(c, w, h): text(c, "无名氏　女", 0, -h * .06, "bold", 66, "#20262a", align="c"); text(c, "入院  三年前 11月12日", 0, h * .28, "med", 38, "#20262a", align="c")
    on(c, "wristband", f, 480)
def recorder(c, t, o): shot(c, "recorder", t, .04); x, y = AT["recorder"][:2]; circ(c, x, y, 9 + 3 * math.sin(t * 6), fill(RED, .9, blur=2)); glow(c, x, y, 70, RED, .5)
def key(c, t, o): shot(c, "key", t, .05); u = (t * .7) % 1.5; x, y = AT["key"]; glint(c, x, y, 60 * math.sin(u * 3.14)) if u < 1 else None
def chain(name):
    def f(c, t, o):
        n = o.get("focus"); shot(c, name, t, .05, 1.4 if n else 1.03); u = (t * .8) % 1.6; x, y = AT[name]
        if u < 1: glint(c, x, y, 54 * math.sin(u * 3.14))
        if name == "chain_floor" and flicker(t): c.drawPaint(fill("#000000", flicker(t)))
    return f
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
    n = o.get("n", 0); x, y = AT["scratch"][:2]; shot(c, "scratch", t, .03, 1.05 + .16 * min(n, 1)); a = scratched("我没死。"); b = scratched("她知道。")
    def put(im, yy, u): w, h = im.width(), im.height(); c.save(); c.translate(x - w / 2, yy); c.rotate(-2.5); c.clipRect(skia.Rect.MakeWH(w * min(1, max(0, u)), h)); c.drawImage(im, 0, 0, SO); c.restore()
    if n: put(a, y - 250, (t - .15) / .7 if n == 1 else 1)
    if n > 1: put(b, y - 20, (t - .15) / .7)
    lx = x + (60 * math.sin(t * 1.1)); c.drawPaint(skia.Paint(Shader=rad(lx, y - 20, 760, [(0, ("#000000", 0)), (.55, ("#000000", .10)), (1, ("#000000", .86))]))); glow(c, lx, y - 20, 420, "#dff0ff", .13)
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
INS = dict(rules=rules, ticket=ticket, badge=badge, schedule=schedule, wristband=wristband, recorder=recorder, key=key, chain_floor=chain("chain_floor"), chain_hand=chain("chain_hand"), scratch=scratch, coat=coat, panel=panel, handle_in=handle_in, cake2=cake2, hand_rail=hand_rail,
           speaker=plain("speaker", .05), cap=plain("cap"), bag=plain("bag"), cake=plain("cake", train=False), lock=plain("lock", .05), statements=plain("statements", train=False), phone_broken=plain("phone_broken", .04), hands=plain("hands", .05))
