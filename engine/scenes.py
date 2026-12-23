"""16 locations. Each returns Scene(layers=[(image, parallax)], dyn=[fn(c,t)], focus, light)."""
import random, functools
from .gfx import *
from .figures import *

LIGHT = {  # portrait lighting per location: key colour, ambient colour, side of key, shadow hardness
 "bedroom": (AMBER, "#41707c", -1, .62), "living": ("#f0b566", "#3f6a70", 1, .58), "kitchen": ("#ffd9a0", "#8aa3a0", -1, .34), "corridor": ("#cfe3c9", "#3c5c58", -1, .66),
 "study": ("#f2b04c", "#2f5148", 1, .66), "clinic": ("#dff0ea", "#6d9591", -1, .42), "office": ("#a9d4de", "#41606e", 1, .5), "rooftop": ("#ffb65c", "#3c5676", -1, .5),
 "reservoir": ("#a8cede", "#2c4a5c", 1, .68), "police": ("#f3ecd2", "#36505a", -1, .68), "yard": ("#bcd6e2", "#3a5562", 1, .6), "street": ("#ffad55", "#3d5670", -1, .5),
 "car": ("#7fc9bf", "#26434a", 1, .7), "livingday": ("#ffe2b4", "#93a5a0", 1, .40), "dawn": ("#ffc89a", "#8b7f95", -1, .28)}

class Scene:
    def __init__(s, layers, dyn=(), focus=(540, 760), top=(), z=(1.03, 1.10), drift=(0, 0)):
        s.layers, s.dyn, s.focus, s.top, s.z, s.drift = layers, list(dyn), focus, list(top), z, drift
    def draw(s, c, t, dur, cam="in"):
        u = t / max(dur, .1); z0, z1 = s.z if cam == "in" else s.z[::-1]; z = z0 + (z1 - z0) * u
        for i, (im, d) in enumerate(s.layers):
            zz = 1 + (z - 1) * d; c.save(); c.translate(s.focus[0] + s.drift[0] * u * d, s.focus[1] + s.drift[1] * u * d); c.scale(zz, zz); c.translate(-s.focus[0], -s.focus[1])
            c.drawImage(im, 0, 0, SOF)
            for k, fn in s.dyn:
                if k == i: fn(c, t)
            c.restore()
        for fn in s.top: fn(c, t)
SOF = skia.SamplingOptions(skia.FilterMode.kLinear)

# ---- building blocks ----------------------------------------------------
def base(c, a, b, m=None): c.drawPaint(fill("#000", 1, shader=lin(0, 0, 0, H, [(0, a)] + ([(.5, m)] if m else []) + [(1, b)]))) if False else c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, [(0, a)] + ([(.5, m)] if m else []) + [(1, b)])))

def city(c, x, y, w, h, seed=1, far="#1c3640", near="#0e2027", lit=AMBER, dens=.32, sky=None):
    r = random.Random(seed); c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    if sky: rect(c, x, y, w, h, skia.Paint(Shader=lin(0, y, 0, y + h, sky)))
    for lay, (cl, hh, bw) in enumerate([(mix(far, "#ffffff", .08), .62, 74), (far, .5, 96), (near, .36, 124)]):
        px = x - 30
        while px < x + w:
            b = bw * r.uniform(.6, 1.25); top = y + h - h * hh * r.uniform(.55, 1.15); rect(c, px, top, b, y + h - top, fill(cl))
            if r.random() < .25: rect(c, px + b * .45, top - 34, 4, 34, fill(cl))
            s = 9 + lay * 3; gx = s * 1.9; gy = s * 2.2; yy = top + 16
            while yy < y + h - 8:
                xx = px + 9
                while xx < px + b - s:
                    if r.random() < dens: rect(c, xx, yy, s, s * 1.2, fill(r.choice([lit, lit, "#ffe2ae", "#9fd0d6"]), r.uniform(.25, .9)))
                    xx += gx
                yy += gy
            px += b + r.uniform(-4, 10)
    c.restore()

def rain(n=130, seed=3, a=.34, clip=None, slant=60, ln=70, w=2.2, spd=1900, color="#c4e2ea"):
    r = random.Random(seed); D = [(r.uniform(-100, W + 200), r.uniform(0, H), r.uniform(.6, 1.3)) for _ in range(n)]
    p = fill(color, a, stroke=w)
    def f(c, t):
        c.save()
        if clip: c.clipRect(skia.Rect.MakeXYWH(*clip), True)
        path = skia.Path()
        for x, y, k in D:
            yy = (y + t * spd * k) % (H + 200) - 100; xx = x - slant * (yy / H) * 2; path.moveTo(xx, yy); path.lineTo(xx - slant * .09 * k, yy + ln * k)
        c.drawPath(path, p); c.restore()
    return f

def drops(clip, seed=5, n=60):
    r = random.Random(seed); D = [(clip[0] + r.uniform(0, clip[2]), r.uniform(0, clip[3]), r.uniform(2, 6), r.choice([0, 0, 0, 1]) * r.uniform(40, 160)) for _ in range(n)]
    def f(c, t):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(*clip), True)
        for x, y, s, v in D:
            yy = clip[1] + (y + v * t) % clip[3]; circ(c, x, yy, s, fill("#d8f0f4", .4))
            if v: c.drawLine(x, yy - 60, x, yy, fill("#d8f0f4", .14, stroke=s * .9))
        c.restore()
    return f

def pulse(x, y, r, color, a=.3, f=.7, amt=.18):
    def g(c, t): glow(c, x, y, r, color, a * (1 + amt * math.sin(t * f * 6.28)))
    return g

def dust(seed=2, n=26, color="#ffe3b0", area=(0, 200, W, 1100)):
    r = random.Random(seed); D = [(area[0] + r.uniform(0, area[2]), area[1] + r.uniform(0, area[3]), r.uniform(1.5, 3.6), r.uniform(0, 6)) for _ in range(n)]
    def f(c, t):
        for x, y, s, ph in D: circ(c, x + 26 * math.sin(t * .4 + ph), y - (t * 14 + ph * 20) % 90, s, fill(color, .28 + .2 * math.sin(t + ph)))
    return f

def vig(c, a=.75): c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, 800), 1300, [col("#03080a", 0), col("#03080a", a * .35), col("#03080a", a)], [.35, .7, 1.0])))
def floorfade(c, y=1240): rect(c, 0, y, W, H - y, skia.Paint(Shader=lin(0, y, 0, H, [(0, ("#040a0c", 0)), (1, ("#040a0c", .9))])))
def window(c, x, y, w, h, seed, night=True, bars=1, sky=None, dens=.3):
    sky = sky or ([(0, "#0f2631"), (.6, "#23454f"), (1, "#4a5a50")] if night else [(0, "#a9c6c8"), (1, "#f3ddb6")])
    rect(c, x, y, w, h, skia.Paint(Shader=lin(0, y, 0, y + h, sky))); city(c, x, y, w, h, seed, *(("#1a3640", "#0d2129") if night else ("#8fabac", "#6d8b8f")), dens=dens if night else .06)
    fr = "#0a1518" if night else "#e9e4d8"; c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), fill(fr, 1, stroke=18))
    for i in range(1, bars + 1): c.drawLine(x + w * i / (bars + 1), y, x + w * i / (bars + 1), y + h, fill(fr, 1, stroke=11))
def curtain(c, x0, x1, y0, y1, color):
    n = 6; step = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * step; c.drawPath(svg(f"M {a:.0f} {y0} C {a+step*.2:.0f} {(y0+y1)/2:.0f} {a-step*.2:.0f} {(y0+y1)/2:.0f} {a+step*.1:.0f} {y1} L {a+step*1.2:.0f} {y1} C {a+step*.9:.0f} {(y0+y1)/2:.0f} {a+step*1.2:.0f} {(y0+y1)/2:.0f} {a+step*1.06:.0f} {y0} Z"), fill(mix(color, "#000000", .32 if i % 2 else .1)))
def lamp(c, x, y, s=1, on=True):
    rect(c, x - 5 * s, y, 10 * s, 120 * s, fill("#6b5236")); rrect(c, x - 46 * s, y + 116 * s, 92 * s, 14 * s, 6, fill("#6b5236"))
    c.drawPath(svg(f"M {x-44*s} {y-96*s} L {x+44*s} {y-96*s} L {x+78*s} {y+6*s} L {x-78*s} {y+6*s} Z"), fill("#ffd38a" if on else "#4b4a42"))
def door(c, x, y, w, h, color, plate=None, handle=1, keypad=False):
    rect(c, x - 26, y - 26, w + 52, h + 26, fill(mix(color, "#000000", .42))); rect(c, x, y, w, h, fill(color))
    for i in (0, 1): c.drawRect(skia.Rect.MakeXYWH(x + w * .14, y + h * (.07 + i * .47), w * .72, h * .38), fill(mix(color, "#ffffff", .10), 1, stroke=5))
    hx = x + w * (.88 if handle > 0 else .12)
    if keypad: rrect(c, hx - 21, y + h * .42, 42, 120, 10, fill("#11181b")); circ(c, hx, y + h * .42 + 24, 5, fill("#57e0a0")); rrect(c, hx - 50, y + h * .42 + 88, 60, 13, 6, fill("#c4ccd0"))
    else: rrect(c, hx - 14, y + h * .47, 28, 84, 8, fill("#c4ccd0")); rrect(c, hx - 50, y + h * .5, 60, 13, 6, fill("#e4eaec"))
    if plate: rrect(c, x + w / 2 - 74, y + 34, 148, 62, 8, fill("#c9b27a")); text(c, plate, x + w / 2, y + 80, "bold", 42, "#2a2112", align="c")

# ---- locations -----------------------------------------------------------
def _bedroom(fig, t):
    pink = fig == "other"; past = fig == "past"
    wall = ("#2d2430", "#171219") if pink else ("#16292f", "#0b1519") if not past else ("#33291f", "#120e0b")
    if fig == "man_door":
        def bg(c):
            base(c, "#0a1417", "#04090b"); rect(c, 620, 330, 360, 890, skia.Paint(Shader=lin(0, 330, 0, 1220, [(0, "#e7b468"), (1, "#b87d3a")])))
            c.drawPath(poly([(620, 1220), (980, 1220), (900, 1920), (-60, 1920)]), skia.Paint(Shader=lin(0, 1220, 0, 1800, [(0, (AMBER, .5)), (1, (AMBER, .02))])))
            c.drawPath(poly([(620, 330), (520, 260), (520, 1300), (620, 1220)]), fill("#223a3f")); circ(c, 548, 800, 10, fill("#e4eaec")); glow(c, 800, 760, 620, AMBER, .28)
        fg = staged(lambda c: man(c), 800, 1226, .80, "#5b4a3a", None, dark=.82)
        def sh(c): c.drawPath(poly([(760, 1226), (842, 1226), (500, 1920), (160, 1920)]), fill("#030708", .75, blur=8))
        def bed(c): c.drawPath(svg("M -40 1420 C 100 1330 420 1330 660 1400 L 780 1920 L -40 1920 Z"), fill("#0c1a1e")); lay = staged(lambda c: lying(c, blanket="#1a3036"), 470, 1470, 1.0, "#7fa0a6", AMBER, 5, 4, .45); c.drawImage(lay, 0, 0)
        return Scene([(layer(bg), 1), (layer(lambda c: (sh(c), c.drawImage(fg, 0, 0))), 1.5), (layer(bed), 2.4)], [(0, pulse(800, 700, 500, AMBER, .12, .3))], (800, 800), z=(1.02, 1.16))
    win = (470, 250, 520, 700)
    def bg(c):
        base(c, *wall); window(c, *win, seed=8 if not past else 21, sky=[(0, "#0f2631"), (.6, "#23454f"), (1, "#5a5a48")] if not pink else [(0, "#1a1c30"), (1, "#57445c")])
        cc = "#23434a" if not pink else "#5a3a4c"; cc = "#5a4630" if past else cc
        curtain(c, 380, 500, 190, 1090, cc); curtain(c, 960, 1080, 190, 1090, cc); rect(c, 360, 180, 720, 16, fill("#0a1214"))
        rrect(c, 90, 350, 200, 260, 6, fill(mix(wall[0], "#ffffff", .08))); c.drawPath(svg("M 104 590 L 160 480 L 200 540 L 232 500 L 276 590 Z"), fill(mix(wall[0], "#ffffff", .2)))
        glow(c, 170, 930, 620, AMBER if not pink else "#ff9f8f", .55); rect(c, 0, 1080, W, 840, fill(mix(wall[1], "#000000", .25)))
        rrect(c, 60, 1040, 220, 260, 8, fill("#3a2c20")); lamp(c, 170, 920, 1.0)
        if pink:
            for i in range(14): x = 20 + i * 80; y = 250 + 34 * math.sin(i * 1.3); circ(c, x, y, 7, fill("#ffe0a8")); glow(c, x, y, 46, "#ffc27a", .5)
    def bed(c):
        if past:
            rect(c, 0, 1190, W, 26, fill("#5b4128")); rect(c, 0, 1216, W, 704, fill("#1a120b")); rrect(c, 560, 1040, 250, 152, 8, fill("#0e1315")); rrect(c, 572, 1052, 226, 128, 4, fill("#cfe9e6")); 
            for i in range(7): rrect(c, 584, 1064 + i * 16, 60 + (i * 47) % 120, 6, 3, fill("#1c5c58"))
            glow(c, 680, 1110, 420, "#bfe8e2", .35); return
        q = "#2b4a52" if not pink else "#6d4356"
        rrect(c, 250, 1000, 60, 420, 14, fill("#20160f")); rrect(c, 262, 1180, 900, 330, 34, fill(mix(q, "#000000", .35))); rrect(c, 262, 1150, 900, 170, 44, fill(q)); rrect(c, 300, 1110, 200, 86, 34, fill("#cdd6d2"))
        rect(c, 0, 1500, W, 420, skia.Paint(Shader=lin(0, 1500, 0, 1920, [(0, ("#05090a", .4)), (1, "#05090a")])))
    amb = "#7d9fa8" if not past else "#d1b48c"
    if fig == "sleep": figs = [staged(lambda c: lying(c), 740, 1186, .86, amb, AMBER, -5, 4, .3)]
    elif fig == "man_bed": figs = [staged(lambda c: man(c, back=False), 610, 1400, .98, "#5f7a84", "#cfe6ea", 6, 3, .62), staged(lambda c: lying(c), 760, 1206, .8, amb, AMBER, -5, 4, .35)]
    elif fig == "sit": figs = [staged(lambda c: sitting(c), 610, 1156, 1.06, "#93aab0", AMBER, -6, 4, .2)]
    elif fig == "other": figs = [staged(lambda c: sitting(c, "xiaoman"), 610, 1156, 1.06, "#b39aa8", "#ffb48f", -6, 4, .15)]
    elif fig == "past": figs = [staged(lambda c: sitting(c, "wan", False), 420, 1290, 1.25, amb, "#cfeee8", 6, 3, .3)]
    else: figs = []
    L = [(layer(bg), 1)]
    if fig == "man_bed": L += [(figs[0], 1.4), (layer(lambda c: (bed(c), c.drawImage(figs[1], 0, 0), vig(c))), 1.7)]
    elif fig == "past": L += [(figs[0], 1.4), (layer(lambda c: (bed(c), vig(c, .8))), 1.6)]
    else: L += [(layer(lambda c: (bed(c), [c.drawImage(f, 0, 0) for f in figs], vig(c))), 1.5)]
    dyn = [(0, rain(80, clip=win, a=.3)), (0, drops(win)), (0, pulse(170, 900, 420, AMBER, .1, .25))]
    if fig in ("sit", "other"): dyn.append((1, pulse(790, 880, 190, "#d9f4f2", .55, .9, .1)))
    return Scene(L, dyn, (640, 860))

def _kitchen(fig, t):
    def bg(c):
        base(c, "#dcd3bd", "#8f8a78"); window(c, 90, 300, 420, 470, 4, night=False, bars=1); rect(c, 560, 200, 520, 330, fill("#a9b5a6"))
        for i in range(3): c.drawRect(skia.Rect.MakeXYWH(576 + i * 170, 216, 154, 298), fill("#8f9d8e", 1, stroke=5)); rrect(c, 700 + i * 170, 440, 10, 50, 4, fill("#5c665b"))
        for y in range(560, 960, 66):
            for x in range(-40, 1100, 132): c.drawRect(skia.Rect.MakeXYWH(x + (y // 66 % 2) * 66, y, 132, 66), fill("#c4bca6", .55, stroke=3))
        rrect(c, 640, 560, 300, 110, 10, fill("#6d7874")); rect(c, 0, 960, W, 40, fill("#efe7d5")); rect(c, 0, 1000, W, 920, fill("#7f8f86"))
        for i in range(4): c.drawRect(skia.Rect.MakeXYWH(20 + i * 270, 1030, 246, 380), fill("#66766d", 1, stroke=6)); rrect(c, 120 + i * 270, 1060, 60, 12, 6, fill("#e5dcc6"))
        rrect(c, 700, 930, 220, 32, 8, fill("#23292a")); c.drawPath(svg("M 730 900 L 910 900 L 896 934 L 744 934 Z"), fill("#1a1f21")); rrect(c, 900, 902, 130, 14, 6, fill("#1a1f21"))
        for i, k in enumerate(["#d8d2c2", "#c0523c", "#d8d2c2"]): rrect(c, 40 + i * 70, 890, 52, 72, 8, fill(k))
        c.drawPath(poly([(90, 770), (510, 770), (900, 1920), (200, 1920)]), fill("#fff0c4", .20, blur=20)); glow(c, 300, 520, 700, "#ffe3a4", .45)
    m = staged(lambda c: (man(c, back=True), c.drawPath(svg("M -60 -840 L -48 -640 M 60 -840 L 48 -640"), fill("#e9e2d0", 1, stroke=13)), rect(c, -108, -640, 216, 14, fill("#e9e2d0"))), 730, 1500, .98, "#d9cdb4", "#fff0c4", -7, 3, .12)
    def steam(c, t):
        for i in range(4):
            u = (t * .35 + i * .25) % 1; circ(c, 820 + 24 * math.sin(u * 6 + i), 880 - u * 260, 20 + 50 * u, fill("#ffffff", .20 * (1 - u), blur=16))
    return Scene([(layer(bg), 1), (layer(lambda c: (c.drawImage(m, 0, 0) if fig == "man" else None, floorfade(c, 1300), vig(c, .5))), 1.5)], [(0, steam), (1, dust(color="#fff4d0"))], (640, 800))

def _living(fig, t, day=False):
    n = not day; win = (300, 230, 760, 900)
    def bg(c):
        base(c, *(("#1a2c30", "#0c1517") if n else ("#b9b7a8", "#6d726c"))); window(c, *win, seed=13, night=n, bars=2, dens=.34)
        curtain(c, 210, 330, 170, 1160, "#2c4a4e" if n else "#d9cfb9"); rect(c, 0, 1130, W, 790, fill("#121c1e" if n else "#8b8069"))
        for i in range(9): c.drawLine(540 + (i - 4) * 90, 1130, 540 + (i - 4) * 330, 1920, fill("#000000", .18, stroke=4))
        if n: c.drawPath(poly([(300, 1140), (1060, 1140), (1200, 1700), (100, 1700)]), fill("#5d8a90", .10, blur=20)); glow(c, 120, 640, 640, AMBER, .5)
        rrect(c, 60, 560, 130, 190, 12, fill("#0c1214")); rrect(c, 70, 570, 110, 170, 6, fill("#27535a" if n else "#2f6a70")); text(c, "18:02" if day else "21:40", 125, 640, "light", 34, "#dff3f0", align="c")
        if n: rect(c, 116, 860, 8, 330, fill("#5b4630")); rrect(c, 74, 1186, 92, 12, 6, fill("#5b4630")); c.drawPath(svg("M 78 760 L 162 760 L 190 866 L 50 866 Z"), fill("#ffd38a"))
        if fig == "man_leave": door(c, 640, 330, 340, 820, "#4e5b52", None, -1, False)
    def sofa(c, y=1140):
        q = "#40565a" if n else "#7d8a86"
        rrect(c, 90, y - 130, 900, 230, 50, fill(mix(q, "#000000", .25))); rrect(c, 70, y + 10, 940, 180, 44, fill(q)); rrect(c, 40, y - 60, 130, 270, 50, fill(mix(q, "#ffffff", .06))); rrect(c, 910, y - 60, 130, 270, 50, fill(mix(q, "#ffffff", .06)))
    amb = "#84a1a4" if n else "#d3cdbb"
    if fig == "hug": fg = [(staged(hug, 620, 1420, 1.02, "#6f8a8e", AMBER, -7, 3, .5), 1.5)]
    elif fig == "hypno":
        a = staged(lambda c: lying(c, blanket="#7a6a56"), 520, 1160, .92, amb, AMBER, -5, 4, .25); b = staged(lambda c: sitting(c, "xuman", False), 850, 1230, 1.12, amb, "#cfe6ea", 5, 3, .25, flip=True)
        fg = [(layer(lambda c: (sofa(c), c.drawImage(a, 0, 0))), 1.3), (b, 1.7)]
    elif fig == "woman_alone": fg = [(staged(lambda c: woman(c, back=True), 660, 1360, .88, "#7e8c88", "#fff2d0", 6, 3, .55), 1.4), (layer(lambda c: sofa(c, 1500)), 2.2)]
    elif fig == "man_leave": fg = [(staged(lambda c: man(c, back=True), 800, 1260, .92, "#a8a99c", None, dark=.45), 1.4), (layer(lambda c: sofa(c, 1500)), 2.2)]
    else: fg = [(layer(lambda c: sofa(c)), 1.4)]
    fg[-1] = (layer(lambda c: (c.drawImage(fg0, 0, 0), vig(c, .75 if n else .5))) if (fg0 := fg[-1][0]) else None, fg[-1][1])
    return Scene([(layer(bg), 1)] + fg, [(0, pulse(120, 700, 420, AMBER, .10 if n else 0, .22))] + ([(0, dust(color="#fff4d0"))] if day else []), (620, 800))

def _corridor(fig, t):
    def bg(c):
        base(c, "#24352f", "#0c1312"); vx, vy = 540, 720
        c.drawPath(poly([(0, 0), (W, 0), (760, 330), (320, 330)]), fill("#31453d")); c.drawPath(poly([(0, 1920), (W, 1920), (760, 1230), (320, 1230)]), fill("#1a2624")); c.drawPath(poly([(0, 0), (320, 330), (320, 1230), (0, 1920)]), fill("#3c5148")); c.drawPath(poly([(W, 0), (760, 330), (760, 1230), (W, 1920)]), fill("#30433c"))
        c.drawPath(poly([(0, 1230), (320, 960), (320, 976), (0, 1262)]), fill("#22312c")); c.drawPath(poly([(W, 1230), (760, 960), (760, 976), (W, 1262)]), fill("#1d2a26"))
        for a, b, d, e in [(60, 200, 520, 1640), (850, 960, 460, 1500)]:
            s = 1 if a < 500 else -1; y0, y1 = (560, 610) if s > 0 else (560, 520); c.drawPath(poly([(a, y0 - 60 * s), (b, y0 + 40), (b, 1470 if s > 0 else 1590), (a, 1690 if s > 0 else 1440)]), fill("#5b4a38"))
        c.drawPath(poly([(430, 0), (650, 0), (600, 250), (480, 250)]), fill("#e9f3dc")); glow(c, 540, 200, 760, "#dcefc9", .5); c.drawPath(poly([(320, 1230), (760, 1230), (1000, 1920), (80, 1920)]), fill("#cfe3c0", .07, blur=20))
        door(c, 390, 420, 300, 810, "#59483a", "1802" if fig in ("woman_short", "man", "man_lock", None, "none") else None, 1, True)
    amb = "#a3b8a4"
    if fig == "woman_short": f = [(staged(lambda c: woman(c), 540, 1262, .61, amb, "#e9f7d8", 5, 3, .2), 1.3)]
    elif fig == "woman_door": f = [(staged(lambda c: woman(c, back=True), 560, 1330, .86, amb, "#e9f7d8", 5, 3, .35), 1.3)]
    elif fig == "man": f = [(staged(lambda c: man(c), 540, 1330, .98, amb, "#e9f7d8", 6, 3, .72), 1.6)]
    elif fig == "man_lock": f = [(staged(lambda c: man(c, back=True, arm=1), 470, 1300, .9, amb, "#e9f7d8", 6, 3, .5), 1.4)]
    elif fig == "two_women": f = [(staged(lambda c: woman(c), 330, 1400, 1.0, amb, "#e9f7d8", 6, 3, .25), 1.5), (staged(lambda c: woman(c, "xuman"), 730, 1420, 1.03, amb, "#e9f7d8", -6, 3, .15), 1.5)]
    else: f = []
    last = layer(lambda c: ([c.drawImage(i, 0, 0) for i, _ in f], vig(c, .85)))
    def flick(c, t): a = .0 if (math.sin(t * 7.3) + math.sin(t * 17.1)) < 1.55 else .32; c.drawPaint(fill("#04080a", a)) if a else None
    return Scene([(layer(bg), 1), (last, 1.5)], [(1, flick)], (540, 760), z=(1.02, 1.14))

def _study(fig, t):
    def bg(c):
        base(c, "#17261f", "#0a100d"); rect(c, 560, 240, 420, 660, fill("#22342b"))
        for i in range(4): rect(c, 560, 380 + i * 160, 420, 16, fill("#33493c"))
        rrect(c, 90, 330, 330, 420, 4, fill("#0f1a16")); 
        for i in range(12): rect(c, 96, 336 + i * 34, 318, 22, fill("#2d4a45", .8))
        glow(c, 330, 900, 800, AMBER, .5); rect(c, 0, 1290, W, 630, fill("#0c1310")); rrect(c, 60, 1000, 960, 40, 8, fill("#6e4c2e")); rect(c, 90, 1040, 900, 400, fill("#4a321e"))
        for i in range(3): c.drawRect(skia.Rect.MakeXYWH(116 + i * 290, 1070, 268, 150), fill("#36240f", 1, stroke=6)); rrect(c, 220 + i * 290, 1134, 60, 14, 6, fill("#c9a25a"))
        rrect(c, 406, 1050, 288, 190, 6, fill("#5d4028")); rrect(c, 510, 1140, 80, 16, 6, fill("#e9c06d")); c.drawPath(poly([(406, 1050), (694, 1050), (676, 1034), (424, 1034)]), fill("#0a0806")); rrect(c, 440, 1020, 210, 24, 2, fill("#f1e8d9"))
        rect(c, 322, 900, 14, 100, fill("#b58d43")); rrect(c, 270, 988, 120, 16, 8, fill("#b58d43")); c.drawPath(svg("M 220 860 C 230 800 430 800 440 860 L 440 896 L 220 896 Z"), fill("#2f8a5f")); rect(c, 226, 892, 208, 10, fill("#ffe9b0"))
        c.drawPath(poly([(226, 900), (434, 900), (620, 1010), (60, 1010)]), fill("#ffdf98", .25, blur=10)); vig(c)
    return Scene([(layer(bg), 1)], [(0, pulse(330, 900, 420, AMBER, .14, .3)), (0, dust())], (540, 1000), z=(1.0, 1.22))

def _clinic(fig, t, dark=False):
    def bg(c):
        base(c, "#bcd2cb", "#7d9891"); rect(c, 120, 240, 560, 620, fill("#e8f3ea"))
        for i in range(20): rect(c, 120, 246 + i * 31, 560, 21, fill("#a3bfb6"))
        glow(c, 400, 520, 800, "#f3fff0", .5); rrect(c, 770, 300, 230, 320, 6, fill("#f1efe4")); text(c, "睡眠", 885, 400, "serif", 56, "#46655f", align="c"); c.drawPath(svg("M 800 520 C 830 460 850 460 870 520 C 890 580 910 580 970 500"), fill("#46655f", 1, stroke=7))
        rect(c, 0, 1180, W, 740, fill("#6f8a83")); c.drawPath(svg("M 930 1190 L 1030 1190 L 1016 1310 L 944 1310 Z"), fill("#cfc6b2"))
        for a in range(-60, 61, 20): c.save(); c.translate(980, 1190); c.rotate(a); c.drawPath(svg("M 0 0 C -30 -90 -20 -200 0 -260 C 20 -200 30 -90 0 0 Z"), fill(mix("#2f6b52", "#14392c", abs(a) / 60))); c.restore()
    def fg(c):
        if fig == "two":
            c.drawImage(staged(lambda c: sitting(c, "wan", False), 230, 1230, 1.15, "#d5e2dc", "#ffffff", -5, 3, .1), 0, 0); c.drawImage(staged(lambda c: sitting(c, "xuman", False), 850, 1230, 1.2, "#d5e2dc", "#ffffff", 5, 3, .05, flip=True), 0, 0)
            rrect(c, 60, 1230, 340, 40, 16, fill("#4d6a63")); rrect(c, 690, 1230, 340, 40, 16, fill("#4d6a63")); rrect(c, 420, 1260, 240, 22, 8, fill("#e9dfc9")); rect(c, 530, 1280, 20, 200, fill("#cdbf9f")); rrect(c, 500, 1200, 50, 62, 8, fill("#f7f4ea"))
        else: rrect(c, 160, 1080, 760, 180, 30, fill("#e8efe9")); rrect(c, 190, 1010, 200, 100, 30, fill("#ffffff")); rrect(c, 380, 1050, 540, 200, 26, fill("#9cbab1")); rect(c, 960, 700, 10, 600, fill("#d3dcd8")); rrect(c, 930, 700, 70, 120, 14, fill("#dff0ee"))
        if dark: c.drawPaint(fill("#0b2026", .62))
        vig(c, .5)
    L = [(layer(lambda c: (bg(c), c.drawPaint(fill("#0b2026", .62)) if dark else None)), 1), (layer(fg), 1.4)]
    return Scene(L, [(0, dust(color="#ffffff"))], (540, 820))

def _office(fig, t):
    def bg(c):
        base(c, "#17282f", "#0b1317"); window(c, 60, 220, 960, 480, 31, dens=.45, bars=3)
        for i in range(3): c.drawPath(poly([(140 + i * 300, 0), (280 + i * 300, 0), (260 + i * 300, 60), (160 + i * 300, 60)]), fill("#dcecee"))
        for r, (y, s) in enumerate([(820, .7), (1000, 1)]):
            for i in range(4):
                x = -40 + i * 300 * (.9 + .1 * s) + r * 60; rrect(c, x, y, 220 * s, 140 * s, 8, fill("#0a1012")); rrect(c, x + 8, y + 8, 220 * s - 16, 140 * s - 16, 4, fill("#5fa6b0" if (i + r) % 3 else "#2a4a52"))
                for k in range(5): rrect(c, x + 20, y + 22 + k * 20 * s, (40 + (k * 53 + i * 31) % 110) * s, 6, 3, fill("#dff3f0", .65))
                glow(c, x + 110 * s, y + 70 * s, 190 * s, "#8ed0d6", .28)
            rect(c, 0, y + 150 * s, W, 30, fill("#24373d"))
        rect(c, 0, 1180, W, 740, fill("#0d171a"))
    def box(c): rrect(c, -120, -640, 240, 170, 8, fill("#a67c4c")); rect(c, -120, -640, 240, 26, fill("#8a6439")); c.drawPath(svg("M -60 -640 C -80 -720 -40 -760 -20 -640 M 30 -640 L 44 -730 L 70 -730 L 60 -640"), fill("#4c8a66", 1, stroke=12)); circ(c, -112, -540, 17, fill(C["wan"][1])); circ(c, 112, -540, 17, fill(C["wan"][1]))
    w = staged(lambda c: (woman(c), box(c)), 540, 1500, 1.04, "#9fbcc4", "#d3f0f4", 6, 3, .22)
    return Scene([(layer(bg), 1), (layer(lambda c: (c.drawImage(w, 0, 0) if fig else None, floorfade(c), vig(c))), 1.6)], [(0, pulse(540, 900, 600, "#8ed0d6", .08, .6))], (540, 800))

def _rooftop(fig, t):
    r = random.Random(4); bulbs = [(i * 90 - 20, 420 + 60 * math.sin(i * .55) + (i % 2) * 8) for i in range(14)]
    def bg(c):
        base(c, "#141f3a", "#3a3344", "#2c3350"); city(c, 0, 620, W, 640, 17, "#22304a", "#141c2e", dens=.55)
        for _ in range(40): circ(c, r.uniform(0, W), r.uniform(120, 560), r.uniform(1, 2.6), fill("#ffffff", r.uniform(.2, .7)))
        glow(c, 540, 1240, 800, "#ffb65c", .42); rect(c, 0, 1160, W, 24, fill("#0d1220")); [rect(c, x, 1184, 8, 130, fill("#0d1220")) for x in range(20, W, 90)]; rect(c, 0, 1314, W, 606, fill("#1c1a26"))
        c.drawPath(smooth(bulbs, False), fill("#0a0d16", 1, stroke=4))
        for x, y in bulbs: circ(c, x, y + 14, 10, fill("#ffe3ae")); glow(c, x, y + 14, 80, "#ffb65c", .55)
    def fg(c):
        for i, x in enumerate([90, 180, 930, 1010, 300, 800]): y = 1470 + (i % 3) * 40; rrect(c, x - 16, y - 60, 32, 60, 5, fill("#f4e6cc")); glow(c, x, y - 80, 90, "#ffb65c", .7)
        if fig: c.drawImage(staged(kneel, 330, 1440, .98, "#9aa0b4", "#ffcf8a", 6, 4, .28), 0, 0); c.drawImage(staged(lambda c: woman(c, "gown", dress=True), 760, 1440, .96, "#c4b7b8", "#ffcf8a", -6, 4, .15), 0, 0)
        vig(c, .7)
    return Scene([(layer(bg), 1), (layer(fg), 1.5)], [(0, lambda c, t: [glow(c, x, y + 14, 60, "#ffb65c", .18 * (1 + math.sin(t * 3 + i))) for i, (x, y) in enumerate(bulbs)])], (540, 860))

def _reservoir(fig, t, raining=1):
    pol = fig == "police"
    def bg(c):
        base(c, "#0a1922", "#0a161b", "#1c3a47"); circ(c, 790, 360, 66, fill("#dfeef0", .9)); glow(c, 790, 360, 420, "#b8dbe4", .5)
        for y, cl, s in [(640, "#1d3f4b", 1), (690, "#153039", 2)]: c.drawPath(smooth([(-60, y + 60)] + [(x, y + 46 * math.sin(x * .006 * s + s * 2) - 30) for x in range(0, 1140, 90)] + [(1140, y + 200), (-60, y + 200)]), fill(cl))
        rect(c, 0, 760, W, 460, skia.Paint(Shader=lin(0, 760, 0, 1220, [(0, "#24505e"), (1, "#0d2029")])))
        rr = random.Random(2)
        for i in range(70): y = 770 + i * 6.2; w = rr.uniform(20, 60 + i * 2.2); x = 790 + rr.uniform(-1, 1) * (24 + i * 1.6); rrect(c, x - w / 2, y, w, 3.4, 2, fill("#d3ecf0", .5 - i * .005))
        c.drawPath(svg("M -20 1230 C 300 1170 800 1180 1100 1250 L 1100 1920 L -20 1920 Z"), fill("#121c20")); c.drawPath(svg("M 480 1920 C 520 1620 640 1420 1100 1330"), fill("#d9b24c", .45, stroke=12, cap=False))
    def railing(c, gap=False):
        for x in range(-20, 1120, 130):
            if gap and 380 < x < 760: continue
            rect(c, x, 1130, 18, 150, fill("#53666c"))
        for y in (1140, 1184):
            for a, b in ([(-20, 380), (770, 1100)] if gap else [(-20, 1100)]): rrect(c, a, y, b - a, 26, 6, fill("#7d9299")); rect(c, a, y, b - a, 6, fill("#c5dadf"))
        if gap: c.drawPath(svg("M 380 1150 L 450 1250 L 430 1262 L 372 1176 Z M 770 1150 L 716 1230 L 734 1240 L 780 1176 Z"), fill("#7d9299"))
    def carback(c, x, y, s, body="#1b2a31", lights=True):
        c.save(); c.translate(x, y); c.scale(s, s); c.drawPath(svg("M -190 0 L -200 -120 C -196 -160 -160 -170 -150 -180 L -110 -290 C -100 -306 100 -306 110 -290 L 150 -180 C 160 -170 196 -160 200 -120 L 190 0 Z"), fill(body)); c.drawPath(svg("M -122 -186 L -92 -272 L 92 -272 L 122 -186 Z"), fill("#3b5b66")); rrect(c, -180, -20, 70, 50, 12, fill("#07090a")); rrect(c, 110, -20, 70, 50, 12, fill("#07090a")); rrect(c, -60, -96, 120, 38, 4, fill("#d8dee0")); text(c, "A·L2359", 0, -68, "bold", 24, "#1b2a31", align="c")
        for q in (-1, 1): rrect(c, q * 150 - 34, -136, 68, 30, 8, fill("#ff4a30")); glow(c, q * 150, -120, 170, "#ff4a30", .55) if lights else None
        c.restore()
    def fg(c):
        A = "#7fa0ad"; RM = "#cfeaf2"
        if fig == "car": railing(c, True); c.save(); c.translate(570, 1060); c.rotate(-9); carback(c, 0, 0, 1.0); c.restore(); glow(c, 570, 1000, 500, "#ff4a30", .15)
        else: railing(c)
        if fig == "woman": c.drawImage(staged(lambda c: woman(c, back=True), 520, 1400, .82, A, RM, 5, 3, .3), 0, 0)
        if fig == "behind": c.drawImage(staged(lambda c: woman(c, back=True), 610, 1350, .72, A, RM, 5, 3, .3), 0, 0)
        if fig == "car_edge": carback(c, 610, 1400, 1.12); c.drawImage(staged(lambda c: man(c, back=True), 250, 1480, .98, A, "#ff7a5c", 6, 3, .55), 0, 0)
        if pol:
            carback(c, 540, 1390, .95, lights=True); c.drawImage(staged(lambda c: man(c), 300, 1480, .92, A, "#ff6a50", -6, 3, .35), 0, 0); c.drawImage(staged(lambda c: man(c, "chen", arm=1), 830, 1500, .98, A, "#6f9bff", 6, 3, .35, flip=True), 0, 0)
        vig(c, .8)
    L = [(layer(bg), 1), (layer(fg), 1.45)]; dyn = [(0, lambda c, t: [rrect(c, 790 + 40 * math.sin(i * 2.1 + t * 1.4) - 40, 790 + i * 34, 80 + i * 5, 3.4, 2, fill("#e9fbff", .20 + .14 * math.sin(t * 2 + i))) for i in range(12)])]
    if fig == "behind": L.append((staged(lambda c: man(c, "chen", back=True), 250, 2060, 1.75, "#4a6470", "#cfeaf2", 9, 4, .72, blur=7), 2.6))
    top = [rain(170, a=.36)] if raining else []
    if pol:
        def siren(c, t): on = math.sin(t * 9) > 0; glow(c, 140 if on else 940, 1050, 900, RED if on else "#2f6bff", .55)
        top.insert(0, siren)
    return Scene(L, dyn, (560, 900), top, z=(1.02, 1.13))

def _car(fig, t):
    def bg(c):
        base(c, "#0b181e", "#070d10"); rect(c, 60, 260, 960, 620, skia.Paint(Shader=lin(0, 260, 0, 880, [(0, "#0e222b"), (1, "#28505c")])))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(60, 260, 960, 620)); c.drawPath(poly([(300, 880), (780, 880), (560, 560), (520, 560)]), fill("#111c21")); c.drawPath(poly([(536, 880), (550, 880), (542, 580), (538, 580)]), fill("#d9b24c", .7))
        for s in (-1, 1):
            for i in range(5): x = 540 + s * (90 + i * 95); c.drawPath(poly([(x, 880), (x + 26, 880), (x + 12, 560 - i * 60)]), fill("#0a171c")); circ(c, x + 12, 540 - i * 56, 70 + i * 14, fill("#0c1c22"))
        glow(c, 540, 800, 420, "#f6e3ae", .5); c.restore()
    def frame(c):
        p = skia.Path(); p.addRect(skia.Rect.MakeWH(W, H)); p.addRoundRect(skia.Rect.MakeXYWH(80, 280, 920, 590), 70, 70); p.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(p, fill("#0a1114"))
        c.drawPath(svg("M 0 900 C 300 850 780 850 1080 900 L 1080 1400 L 0 1400 Z"), fill("#121c20")); rrect(c, 430, 960, 230, 150, 14, fill("#0a1012")); rrect(c, 442, 972, 206, 126, 8, fill("#1f6d68")); text(c, "23:20", 545, 1054, "mono", 60, "#d8fff6", align="c"); glow(c, 545, 1034, 330, "#5fd3c4", .4)
        rrect(c, 420, 310, 240, 74, 20, fill("#1a252a")); rrect(c, 430, 318, 220, 58, 14, fill("#35525c"))
        c.drawPath(skia.Path().addOval(skia.Rect.MakeXYWH(110, 960, 330, 330)), fill("#1c282d", 1, stroke=34))
        for x, k in ((275, "yuan"), (805, "wan")):
            cl, sk, hr, _ = C[k]; c.drawPath(svg(f"M {x-210} 1920 C {x-230} 1400 {x-190} 1260 {x-120} 1230 L {x+120} 1230 C {x+190} 1260 {x+230} 1400 {x+210} 1920 Z"), fill("#1b262b")); rrect(c, x - 92, 1080, 184, 170, 44, fill("#222f35"))
            c.drawOval(skia.Rect.MakeLTRB(x - 74, 930, x + 74, 1130), fill(mix(hr, "#223038", .35))); c.drawPath(svg(f"M {x-70} 990 C {x-60} 930 {x+60} 930 {x+70} 990"), fill("#8fd9cf", .6, stroke=5))
        vig(c, .9)
    def wip(c, t):
        a = -62 + 58 * (1 + math.sin(t * 4.2)) / 1
        for x in (300, 700): c.save(); c.translate(x, 872); c.rotate(a * .9 + 0); c.drawLine(0, 0, 0, -400, fill("#05090a", 1, stroke=9)); c.restore()
    cl = (80, 280, 920, 590)
    return Scene([(layer(bg), 1), (layer(frame), 1.25)], [(0, rain(70, clip=cl)), (0, drops(cl, n=90)), (0, wip)], (540, 700))

def _police(fig, t):
    def bg(c):
        base(c, "#1b2b31", "#0a1114"); rect(c, 180, 300, 720, 330, fill("#0d181c")); c.drawRect(skia.Rect.MakeXYWH(180, 300, 720, 330), fill("#39515a", 1, stroke=12)); c.drawPath(poly([(240, 300), (380, 300), (240, 630), (180, 630), (180, 440)]), fill("#ffffff", .05))
        rect(c, 0, 1180, W, 740, fill("#0c1518")); rect(c, 536, 0, 8, 330, fill("#05080a")); c.drawPath(svg("M 440 420 C 450 330 630 330 640 420 Z"), fill("#3e5a4c")); c.drawPath(poly([(440, 420), (640, 420), (1000, 1200), (80, 1200)]), skia.Paint(Shader=lin(0, 420, 0, 1200, [(0, ("#f6ecc8", .5)), (1, ("#f6ecc8", .03))]))); glow(c, 540, 430, 300, "#fff2cc", .8)
    def fg(c):
        c.drawImage(staged(lambda c: sitting(c, "wan", False), 230, 1240, 1.2, "#a5b0a4", "#fff0c8", 6, 5, .25), 0, 0); c.drawImage(staged(lambda c: sitting(c, "chen", False), 850, 1240, 1.3, "#a5b0a4", "#fff0c8", 6, 5, .25, flip=True), 0, 0)
        c.drawPath(poly([(250, 1130), (830, 1130), (900, 1190), (180, 1190)]), fill("#7d8a80")); rect(c, 180, 1190, 720, 26, fill("#46534d")); rect(c, 230, 1216, 26, 320, fill("#2c3834")); rect(c, 824, 1216, 26, 320, fill("#2c3834")); c.drawPath(poly([(470, 1142), (600, 1142), (620, 1172), (460, 1172)]), fill("#e9dfc4")); vig(c, .85)
    return Scene([(layer(bg), 1), (layer(fg), 1.4)], [(0, pulse(540, 440, 380, "#fff2cc", .16, 1.3, .12)), (0, dust(area=(300, 450, 480, 650)))], (540, 860))

def _yard(fig, t, warm=False):
    def tree(c, tr, lf, seed=6):
        r = random.Random(seed)
        def br(x, y, a, L, w, d):
            x2, y2 = x + L * math.cos(a), y + L * math.sin(a); c.drawLine(x, y, x2, y2, fill(tr, 1, stroke=w))
            if d == 0: tips.append((x2, y2)); return
            for k in range(2 + (d > 2)): br(x2, y2, a + r.uniform(-.75, .75), L * r.uniform(.66, .84), w * .66, d - 1)
        tips = []; br(330, 1220, -1.45, 230, 62, 5)
        for x, y in tips:
            for _ in range(2): circ(c, x + r.uniform(-26, 26), y + r.uniform(-26, 26), r.uniform(12, 27), fill(mix(lf, "#000000", r.uniform(0, .4)), .92))
            if r.random() < .3: circ(c, x + r.uniform(-20, 20), y + r.uniform(0, 30), 8, fill("#c4492e"))
    def bg(c):
        if warm: base(c, "#e59a55", "#7d5638", "#f3cf94"); circ(c, 800, 620, 90, fill("#fff2cf")); glow(c, 800, 620, 700, "#ffe2a4", .7)
        else: base(c, "#0d1b27", "#0b1417", "#20394a"); circ(c, 820, 330, 58, fill("#e9f3f2")); glow(c, 820, 330, 460, "#b9d8e4", .5)
        w, rf = ("#b98a5c", "#5c3b2a") if warm else ("#2b3d45", "#131f26")
        rect(c, 560, 800, 560, 420, fill(w)); c.drawPath(svg("M 500 810 C 640 760 760 660 830 640 C 900 660 1020 740 1140 780 L 1140 830 L 500 830 Z"), fill(rf))
        for i in range(12): c.drawLine(560 + i * 50, 800, 700 + i * 28, 700, fill(mix(rf, "#ffffff", .12), 1, stroke=5))
        rect(c, 660, 920, 150, 300, fill(mix(rf, "#000000", .3))); rect(c, 880, 930, 130, 130, fill("#ffd890" if warm else "#f0b25a", .9 if warm else .75)); c.drawLine(945, 930, 945, 1060, fill(rf, 1, stroke=7)); c.drawLine(880, 995, 1010, 995, fill(rf, 1, stroke=7)); glow(c, 945, 995, 260, AMBER, .4)
        rect(c, 0, 1210, W, 710, fill("#8a6440" if warm else "#16231f")); tree(c, "#4a2f20" if warm else "#0c1517", "#8a8a3c" if warm else "#1f3a36")
    A, RM = ("#e8c49a", "#fff0c0") if warm else ("#7fa0ad", "#d4ecf2")
    def fg(c):
        if fig == "girl": c.drawImage(staged(lambda c: crouch(c, "girl", False), 560, 1350, .8, A, RM, 6, 4, .1), 0, 0); rrect(c, 730, 1296, 92, 56, 6, fill("#8d6a3f")); c.drawPath(svg("M 660 1352 C 720 1320 860 1326 900 1352 Z"), fill("#5c3f28"))
        if fig in ("dig", "lightbehind"):
            c.drawImage(staged(lambda c: crouch(c), 430, 1390, .98, A, RM if fig == "dig" else "#ffe9b8", 6 if fig == "dig" else -8, 4, .2), 0, 0); c.drawPath(svg("M 560 1390 C 640 1346 800 1350 850 1390 Z"), fill("#0c1412"))
        if fig == "lightbehind":
            c.drawImage(staged(lambda c: woman(c, "suhe"), 860, 1260, .62, A, None, dark=.93), 0, 0); c.drawPath(poly([(842, 960), (842, 984), (-40, 1560), (-40, 1160)]), skia.Paint(Shader=lin(842, 970, 0, 1360, [(0, ("#fff4cf", .75)), (1, ("#fff4cf", .05))]))); glow(c, 842, 972, 240, "#fff4cf", .95)
        if fig == "dig": glow(c, 740, 1330, 300, "#ffe9b8", .5)
        vig(c, .55 if warm else .8)
    def leaves(c, t):
        r = random.Random(9)
        for i in range(12): x0, ph = r.uniform(0, W), r.uniform(0, 1); u = (t * .12 + ph) % 1; c.save(); c.translate(x0 + 60 * math.sin(u * 9 + i), 700 + u * 700); c.rotate(u * 500); c.drawOval(skia.Rect.MakeLTRB(-10, -5, 10, 5), fill("#d9a23c" if warm else "#4c7a6e", .8)); c.restore()
    return Scene([(layer(bg), 1), (layer(fg), 1.4)], [(1, leaves)], (560, 1000))

def _skyline(fig, t):
    def bg(c):
        base(c, "#3f5a78", "#f5c58d", "#d99a86"); circ(c, 620, 880, 110, fill("#fff0cf")); glow(c, 620, 880, 900, "#ffd7a0", .8); city(c, 0, 640, W, 900, 41, "#7b6a7c", "#4a4359", dens=.10); rect(c, 0, 1500, W, 420, fill("#4a4359"))
        for i, (x, y) in enumerate([(200, 420), (720, 330), (420, 540)]):
            for k in range(5): c.drawOval(skia.Rect.MakeXYWH(x + k * 60 - 100, y - 12 * (k % 3), 190, 34), fill("#ffe6cf", .35, blur=8))
    def fg(c): c.drawPath(svg("M -40 1920 L -40 1330 L 220 1330 L 220 1450 L 520 1450 L 520 1370 L 800 1370 L 800 1500 L 1120 1500 L 1120 1920 Z"), fill("#2a2638")); vig(c, .4)
    def birds(c, t):
        for i in range(5): x = (t * 60 + i * 90) % 1300 - 100; y = 520 + 30 * math.sin(i * 2) - t * 6; f = 12 * math.sin(t * 9 + i); c.drawPath(svg(f"M {x-20:.1f} {y+f:.1f} Q {x-8:.1f} {y-6:.1f} {x:.1f} {y:.1f} Q {x+8:.1f} {y-6:.1f} {x+20:.1f} {y+f:.1f}"), fill("#3a3148", 1, stroke=4))
    return Scene([(layer(bg), 1), (layer(fg), 1.6)], [(0, birds)], (600, 860))

def _station(fig, t):
    def bg(c):
        base(c, "#c7d2d2", "#6f7e82", "#a9b6b8"); 
        for i in range(6): c.drawPath(poly([(540 + (i - 3) * 120, 420), (560 + (i - 3) * 120, 420), (540 + (i - 3) * 420, -40), (480 + (i - 3) * 420, -40)]), fill("#8d9b9d"))
        rrect(c, 300, 260, 480, 120, 8, fill("#142a36")); text(c, "G2359  检票中止", 540, 338, "bold", 46, "#ff8a5c", align="c"); rrect(c, -200, 620, 1200, 460, 90, fill("#eef1ee")); rect(c, -200, 900, 1190, 40, fill("#c23b2c"))
        for i in range(6): rrect(c, 20 + i * 160, 720, 110, 110, 18, fill("#25404c"))
        rect(c, 0, 1080, W, 840, fill("#87959a")); rect(c, 0, 1120, W, 24, fill("#f2c84b"))
    def fg(c):
        c.drawImage(staged(lambda c: woman(c, "xuman"), 540, 1500, 1.0, "#c9d2d2", "#ffffff", -5, 3, .1), 0, 0); rrect(c, 690, 1290, 150, 210, 14, fill("#7c1f27")); c.drawLine(765, 1290, 765, 1190, fill("#30383b", 1, stroke=9))
        for x, fl in ((210, False), (930, True)): c.drawImage(staged(lambda c: man(c, "chen", arm=1), x, 1540, 1.02, "#a9b9c4", "#ffffff", 5, 3, .25, flip=fl), 0, 0)
        vig(c, .55)
    return Scene([(layer(bg), 1), (layer(fg), 1.5)], [], (540, 900), [lambda c, t: c.drawPaint(fill(RED if math.sin(t * 8) > 0 else "#2f6bff", .10))])

def _street(fig, t):
    def bg(c):
        base(c, "#16243a", "#141a22", "#3a3a48"); r = random.Random(11)
        for _ in range(60): x, y, s = r.uniform(0, W), r.uniform(300, 1300), r.uniform(20, 70); circ(c, x, y, s, fill(r.choice([AMBER, "#ff7a50", "#7fd0d8", "#ffe0a0"]), r.uniform(.12, .42)))
    return Scene([(layer(bg), 1)], [], (540, 800))

BUILD = dict(bedroom=_bedroom, kitchen=_kitchen, living=_living, corridor=_corridor, study=_study, clinic=_clinic, office=_office, rooftop=_rooftop, reservoir=_reservoir, car=_car, police=_police, yard=_yard, skyline=_skyline, station=_station, street=_street, dawn=_skyline)

@functools.lru_cache(14)
def scene(name, fig=None, day=False, warm=False, dark=False):
    kw = {}
    if name == "living": kw["day"] = bool(day)
    if name == "yard": kw["warm"] = bool(warm)
    if name == "clinic": kw["dark"] = bool(dark)
    return BUILD[name](fig, 0, **kw)

@functools.lru_cache(12)
def backdrop(name):
    """blurred, darkened plate behind portraits"""
    s = scene("living", None, day=True) if name == "livingday" else scene(name, None, day=False); im = layer(lambda c: s.draw(c, 1.0, 4))
    z = layer(lambda c: (c.translate(540, 800), c.scale(1.35, 1.35), c.translate(-600, -740), c.drawImage(im, 0, 0, SO)))
    b = blurred(z, 22); d = .30 if name in ("kitchen", "clinic", "dawn", "skyline", "livingday") else .22
    return layer(lambda c: (c.drawImage(b, 0, 0), c.drawPaint(fill("#061014", d)), vig(c, .8)))
