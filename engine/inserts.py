"""Close-ups. fn(c, t, o) draws a full frame: a generated photo of the prop, plus whatever the story needs written on it."""
import random
from .gfx import *
from .scenes import vig, rain, floorfade
from .photo import plate, figure

def shot(c, name, t, k=.028, x=540, y=780, z0=1.03, v=.5):
    """photo with a slow push towards (x, y); leaves the camera transform on so overlays stick to the prop"""
    z = z0 + k * t; c.translate(x, y); c.scale(z, z); c.translate(-x, -y); c.drawImage(plate(f"props/{name}.jpg"), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); vig(c, v)
def steam(c, t, x, y, a=.16, s=1):
    for i in range(6):
        u = (t * .24 + i / 6) % 1; circ(c, x + 50 * s * math.sin(u * 5 + i * 1.7), y - u * 440 * s, (30 + 80 * u) * s, fill("#f4f8f8", a * (1 - u) * min(1, u * 6), blur=30))
def strand(c, pts):
    """one long black hair: thin, slightly shiny, with a soft shadow on what it lies against"""
    p = smooth(pts, close=False); c.save(); c.translate(3, 5); c.drawPath(p, fill("#000000", .5, stroke=5, blur=4)); c.restore(); c.drawPath(p, fill("#0a0807", .96, stroke=3.2)); c.save(); c.translate(-.9, -.6); c.drawPath(p, fill("#b9a898", .30, stroke=.9)); c.restore()
def ring_mark(c, x0, y0, x1, y1, t, color=RED):
    """hand-held highlighter circle round a clue"""
    a = ease((t - .5) / .4); p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x0, y0, x1, y1), -60, 359 * a); c.drawPath(p, fill(color, .85, stroke=7))

def tea(c, t, o): shot(c, "tea", t); steam(c, t, *AT["tea"])
def plant(c, t, o): shot(c, "plant_dead" if o.get("dead") else "plant", t)
def finger(c, t, o): shot(c, "finger", t, .035)
def cup_broken(c, t, o): shot(c, "cup_broken", t, .03)
def shoes(c, t, o): shot(c, "shoes", t)
def bangle(c, t, o):
    shot(c, "bangle", t, .035); u = (t * .8) % 1.6; x, y = AT["bangle"]
    if u < 1: s = 60 * math.sin(u * 3.14); [c.drawLine(x - s * a, y - s * b, x + s * a, y + s * b, fill("#ffffff", .85, stroke=3.5, blur=1.2)) for a, b in ((1, 0), (0, 1))]; circ(c, x, y, s * .3, fill("#ffffff", .8, blur=8))
def hair(c, t, o): k = "hair_floor" if o.get("fallen") else "hair"; shot(c, k, t, .045); strand(c, HAIR[k]); ring_mark(c, *AT[k], t)
def ring(c, t, o):
    n = o.get("inner", 0)
    if not n: shot(c, "ring", t); x, y = AT["ring"]; s = 80 * abs(math.sin(t * 2)); [c.drawLine(x - s * a, y - s * b, x + s * a, y + s * b, fill("#ffffff", .85, stroke=3.5, blur=1)) for a, b in ((1, 0), (0, 1))]; return
    shot(c, "ring_in", t); x, y = AT["ring_in"]; a = min(1, .3 + t * .5) if n == 1 else 1; a *= .6 if n == 1 else 1
    for dx, dy, cl, k in ((2, 3, "#ffeec0", .55), (0, 0, "#3a2204", 1)): text(c, "屿 ♥ 晚", x + dx, y + dy, "serifm", 112, cl, a * k, align="c", track=16); text(c, "06 . 18", x + dx, y + 92 + dy, "serifm", 56, cl, a * k, align="c", track=10)
def phone_dark(c, t, o):
    """a dark screen: she sees herself, then the man behind her"""
    c.save(); x, y, w, h, rot = AT["phone_dark"]; shot(c, "phone_dark", t, x=x, y=y, z0=1.62); c.translate(x, y); c.rotate(rot); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 40, 40), True); a = ease((t - .35) / .8)
    def ghost(who, e, dx, dy, k, al, **kw): c.saveLayerAlpha(None, int(255 * al)); c.save(); c.translate(dx, dy); c.scale(k, k); figure(c, who, e, t=t, yaw=.4 * math.sin(t), key="#c9dfe2", amb="#22363c", hard=.7, **kw); c.restore(); c.drawPaint(skia.Paint(Shader=lin(0, h * .02, 0, h * .16, [(0, ("#ffffff", 0)), (1, "#ffffff")]), BlendMode=skia.BlendMode.kDstOut)) if who == "yuan" else None; c.restore()
    if a > 0: ghost("yuan", "cold", w * .20 + 24 * (1 - a), -h * .20, w / 1080, .62 * a, glare=a)
    ghost("wan", "fear", -w * .14, h * .12, w / 800, .55); c.drawPath(poly([(-w / 2, -h / 2), (w * .05, -h / 2), (-w * .3, h / 2), (-w / 2, h / 2)]), fill("#ffffff", .05)); c.restore()
def old_phone(c, t, o):
    sh = 7 * math.sin(t * 90) * (1 if (t % 1.3) < .7 else 0); c.translate(sh, 0); shot(c, "old_phone", t); x, y, w, h, rot = AT["old_phone"]; glow(c, x, y, 620, "#9fe0e4", .20 + .04 * math.sin(t * 9)); c.translate(x, y); c.rotate(rot); k = w / 464; c.scale(k, k)
    text(c, "23:59", 0, -170, "light", 150, "#effffc", align="c"); rrect(c, -206, -60, 412, 150, 26, fill("#f1e8d9", .92)); text(c, "我", -176, -4, "bold", 34, "#5a4630"); text(c, "1条新消息", -176, 54, "med", 42, "#15110c")
def rail(c, t, o): c.save(); c.translate(6 * math.sin(t * 23) * max(0, 1 - t), 0); shot(c, "rail", t, .05); c.restore(); rain(150, a=.34)(c, t)
def seat(c, t, o):
    """how far back the seat was: the driver was 180 cm, not her"""
    shot(c, "seat", t, .02); u = eio((t - .4) / 1.1); x0, x1, y = AT["seat"]; x = x0 + (x1 - x0) * (.72 + .28 * u); c.drawLine(x0, y, x, y, fill(RED, 1, stroke=6)); [c.drawLine(a, y - 26, a, y + 26, fill(RED, 1, stroke=6)) for a in (x0, x)]
    rrect(c, 540 - 235, 262, 470, 96, 48, fill("#071013", .72)); text(c, "驾驶座位置", 540, 330, "bold", 58, BONE, align="c"); m = (x0 + x) / 2; rrect(c, m - 150, y - 128, 300, 92, 20, fill("#071013", .72)); text(c, f"{int(162 + 18 * u)} cm", m, y - 62, "bold", 62, "#ff6a5a" if u > .9 else BONE, align="c")
def recorder(c, t, o):
    shot(c, "recorder", t); x, y, w, h, rot = AT["recorder"]; c.save(); c.translate(x, y); c.rotate(rot); k = w / 272; c.scale(k, k); rrect(c, -136, -h / k / 2, 272, h / k, 10, fill("#cfe3b8", .94)); text(c, "REC 01", -116, -62, "mono", 32, "#26331c"); text(c, f"00:{int(t) + 7:02d}", 0, 14, "mono", 68, "#26331c", align="c")
    for i in range(17): b = 8 + 34 * abs(math.sin(t * 11 + i * 1.3) * math.sin(t * 5 + i * .7)); rrect(c, -116 + i * 14, 44 - b / 2, 8, b, 3, fill("#26331c"))
    text(c, "去年 7月2日", 0, 96, "med", 26, "#26331c", align="c"); c.restore()
def box(c, t, o): shot(c, "box", t, .03); x, y = AT["box"]; glow(c, x, y, 260 + 20 * math.sin(t * 3), "#ffe2a0", .28)
def drawer(c, t, o):
    shot(c, "drawer", t)
    def paper(x, y, a, title, name, hl):
        c.save(); c.translate(x, y); c.rotate(a); c.drawRect(skia.Rect.MakeXYWH(-230, -290, 460, 580), fill("#000000", .6, blur=18)); c.drawRect(skia.Rect.MakeXYWH(-230, -290, 460, 580), skia.Paint(Shader=lin(-230, -290, 230, 290, [(0, "#f3ead6"), (1, "#c9bda3")]))); rect(c, -230, -290, 460, 90, fill("#7a1f26")); text(c, title, 0, -228, "serif", 48, "#f4e3bf", align="c"); text(c, "被保险人", -190, -130, "med", 32, "#6b6150"); text(c, name, 0, -20, "serif", 92, RED if hl else "#221c14", align="c"); [rect(c, -190, 60 + i * 40, 380 - (i * 53) % 130, 12, fill("#a99e87")) for i in range(5)]; c.restore()
    u = ease(t / .9); paper(660 + 130 * u, 920 + 20 * u, 7 + 5 * u, "人身保险单", "许　曼" if o.get("reveal") else "？", o.get("reveal")); paper(430 - 110 * u, 910 + 10 * u, -5 - 5 * u, "人身保险单", "林　晚", False)
def thermos(c, t, o): shot(c, "thermos", t); steam(c, t, *AT["thermos"])
def mirror(c, t, o):
    """her eyes in the rear-view mirror: asleep, then open"""
    c.save(); shot(c, "mirror", t, .04); x, y, w, h, rot = AT["mirror"]; c.translate(x, y); c.rotate(rot); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), h * .3, h * .3), True); c.drawPaint(fill("#0a1518")); glow(c, w * .3, 0, w * .6, "#4a7c82", .35)
    c.translate(0, h * .42); k = w / 640; c.scale(k, k); op = ease((t - .75) / .12); figure(c, "wan", "cold" if op > 0 else "sleep", blink=1 - op if op > 0 else 0, t=t, key="#a9d8d2", amb="#24424a", hard=.62); c.restore(); c.save(); c.translate(x, y); c.rotate(rot); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), h * .3, h * .3), True); c.drawPath(poly([(-w * .5, -h), (-w * .22, -h), (-w * .42, h), (-w * .7, h)]), fill("#ffffff", .06)); c.restore(); rain(60, a=.18)(c, t)

# where things sit in each photo: (x, y), (x, y, w, h, angle), (left, top, right, bottom) or, for the seat, (pedal x, seat x, y)
AT = dict(tea=(430, 830), bangle=(664, 1016), hair=(600, 640, 890, 960), hair_floor=(270, 690, 850, 1010), ring=(590, 890), ring_in=(540, 955), phone_dark=(544, 866, 336, 812, 0), old_phone=(548, 948, 478, 830, 0), seat=(745, 200, 960), recorder=(668, 852, 300, 226, 22), box=(520, 1070), thermos=(590, 1360), mirror=(617, 1092, 700, 262, -2))
HAIR = dict(hair=[(652, 842), (676, 786), (728, 772), (760, 806), (812, 822), (866, 880), (850, 936)], hair_floor=[(318, 884), (420, 780), (560, 772), (660, 850), (742, 912), (820, 838)])
INS = dict(tea=tea, plant=plant, finger=finger, cup_broken=cup_broken, shoes=shoes, phone_dark=phone_dark, bangle=bangle, hair=hair, ring=ring, old_phone=old_phone, rail=rail, seat=seat, recorder=recorder, box=box, drawer=drawer, thermos=thermos, mirror=mirror)
