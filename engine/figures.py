"""Small staged figures. Local units: feet at (0,0), up is negative, standing height ~1000."""
import skia
from .gfx import *

def limb(c, pts, ws, p):
    for (a, b), (w1, w2) in zip(zip(pts, pts[1:]), zip(ws, ws[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        c.drawPath(poly([(a[0] + nx * w1, a[1] + ny * w1), (b[0] + nx * w2, b[1] + ny * w2), (b[0] - nx * w2, b[1] - ny * w2), (a[0] - nx * w1, a[1] - ny * w1)]), p)
        circ(c, *a, w1, p); circ(c, *b, w2, p)

C = {"wan": ("#cdbfa6", "#dcb59a", "#1d1922", "#3a4650"), "gown": ("#dfe3df", "#dcb59a", "#1a161e", "#dfe3df"), "yuan": ("#2a3740", "#d9b196", "#17161b", "#1c2329"),
     "xuman": ("#dfe5e2", "#e3c4b0", "#121319", "#39454c"), "chen": ("#253341", "#c29477", "#1d1f23", "#1a222b"), "suhe": ("#c08a2c", "#dcb08e", "#4f281e", "#2f3b4a"),
     "girl": ("#c0503c", "#dcb59a", "#1d1922", "#3d3a46"), "xiaoman": ("#8a4b5e", "#dcb59a", "#2e2027", "#40343f")}

def man(c, k="yuan", back=False, arm=0):
    cl, sk, hr, leg = C[k]; f = fill
    c.save(); c.scale(.86, 1)
    c.drawPath(svg("M -96 -470 L -84 -20 L -14 -20 L -2 -400 L 2 -400 L 14 -20 L 84 -20 L 96 -470 Z"), f(leg))
    c.drawPath(svg("M -88 -24 L -96 0 L -8 0 L -14 -24 Z M 88 -24 L 96 0 L 8 0 L 14 -24 Z"), f("#0d1013"))
    c.drawPath(svg("M -44 -856 C -120 -842 -152 -812 -154 -750 C -158 -640 -132 -520 -112 -420 L 112 -420 C 132 -520 158 -640 154 -750 C 152 -812 120 -842 44 -856 Z"), f(cl))
    limb(c, [(-126, -775), (-150, -620), (-140, -480)], [34, 28, 21], f(mix(cl, "#000000", .12))); circ(c, -139, -462, 21, f(sk))
    if arm: limb(c, [(126, -775), (190, -660), (250, -720)], [34, 28, 20], f(mix(cl, "#000000", .12))); circ(c, 262, -730, 21, f(sk))
    else: limb(c, [(126, -775), (150, -620), (140, -480)], [34, 28, 21], f(mix(cl, "#000000", .12))); circ(c, 139, -462, 21, f(sk))
    c.restore(); c.drawPath(svg("M -26 -900 L -30 -846 L 30 -846 L 26 -900 Z"), f(mix(sk, "#5a2f28", .3)))
    c.drawOval(skia.Rect.MakeLTRB(-50, -1000, 50, -872), f(hr if back else sk))
    c.drawPath(svg("M -53 -925 C -60 -1010 -20 -1024 6 -1020 C 48 -1018 62 -980 53 -925 C 46 -955 20 -965 -6 -962 C -30 -960 -48 -950 -53 -925 Z"), f(hr))
    if not back and k == "yuan":
        for s in (-1, 1): rrect(c, s * 22 - 17, -944, 34, 22, 7, f("#0e1114", 1, stroke=4))

def woman(c, k="wan", back=False, dress=False, arms=0):
    cl, sk, hr, leg = C[k]; f = fill
    if dress:
        limb(c, [(-34, -330), (-32, -160), (-30, -16)], [26, 20, 13], f(sk)); limb(c, [(34, -330), (32, -160), (30, -16)], [26, 20, 13], f(sk))
        c.drawPath(svg("M -48 -12 L -14 -12 L -14 0 L -52 0 Z M 48 -12 L 14 -12 L 14 0 L 52 0 Z"), f(sk))
        c.drawPath(svg("M -34 -838 C -80 -828 -100 -800 -98 -750 L -78 -600 C -90 -480 -120 -340 -132 -240 C -60 -222 60 -222 132 -240 C 120 -340 90 -480 78 -600 L 98 -750 C 100 -800 80 -828 34 -838 Z"), f(cl))
    else:
        c.drawPath(svg("M -80 -470 L -66 -20 L -12 -20 L -2 -400 L 2 -400 L 12 -20 L 66 -20 L 80 -470 Z"), f(leg)); c.drawPath(svg("M -70 -24 L -76 0 L -8 0 L -12 -24 Z M 70 -24 L 76 0 L 8 0 L 12 -24 Z"), f("#d8d2c6"))
        c.drawPath(svg("M -36 -838 C -96 -826 -118 -796 -120 -740 C -122 -620 -106 -500 -100 -420 L 100 -420 C 106 -500 122 -620 120 -740 C 118 -796 96 -826 36 -838 Z"), f(cl))
    sleeve = f(mix(cl, "#000000", .1)); w = [24, 19, 14] if dress else [30, 26, 20]
    if arms == 1:   # phone held up
        limb(c, [(-92, -780), (-96, -650), (-20, -640)], w, sleeve); limb(c, [(92, -780), (100, -650), (24, -650)], w, sleeve); rrect(c, -22, -716, 44, 76, 7, f("#0d1114"))
    else:
        for s in (-1, 1): limb(c, [(s * 90, -780), (s * 116, -630), (s * 112, -500)], w, f(sk) if dress else sleeve); circ(c, s * 112, -482, 16, f(sk))
    c.drawPath(svg("M -20 -890 L -24 -832 L 24 -832 L 20 -890 Z"), f(mix(sk, "#5a2f28", .3)))
    if not back: c.drawOval(skia.Rect.MakeLTRB(-44, -986, 44, -868), f(sk))
    if k in ("wan", "gown", "girl"):
        if back: c.drawPath(svg("M -52 -930 C -56 -1010 56 -1010 52 -930 C 62 -840 76 -740 66 -664 C 30 -646 -30 -646 -66 -664 C -76 -740 -62 -840 -52 -930 Z"), f(hr))
        else: c.drawPath(svg("M 0 -976 C -30 -950 -40 -920 -44 -890 C -50 -800 -60 -740 -76 -690 C -92 -760 -66 -860 -56 -930 C -50 -1010 50 -1010 56 -930 C 66 -860 92 -760 76 -690 C 60 -740 50 -800 44 -890 C 40 -920 30 -950 0 -976 Z"), f(hr))
    elif k == "suhe": c.drawPath(svg("M -54 -930 C -60 -1012 60 -1012 54 -930 C 66 -880 70 -850 62 -826 C 40 -816 46 -870 40 -920 C 10 -930 -20 -940 -30 -960 C -44 -930 -46 -816 -62 -826 C -70 -850 -66 -880 -54 -930 Z") if not back else svg("M -54 -930 C -60 -1012 60 -1012 54 -930 C 68 -870 70 -850 60 -820 L -60 -820 C -70 -850 -68 -870 -54 -930 Z"), f(hr))
    else:
        c.drawPath(svg("M -50 -920 C -58 -1008 58 -1008 50 -920 C 40 -960 10 -968 0 -970 C -10 -968 -40 -960 -50 -920 Z") if not back else svg("M -50 -920 C -58 -1008 58 -1008 50 -920 C 46 -880 -46 -880 -50 -920 Z"), f(hr)); circ(c, 34 if not back else 0, -900 if back else -884, 30, f(hr))

def sitting(c, k="wan", phone=True):
    """side view facing right, seat at y=0"""
    cl, sk, hr, leg = C[k]; f = fill
    limb(c, [(0, -60), (190, -66), (204, 150), (214, 176)], [58, 42, 26, 20], f(leg)); c.drawPath(svg("M 186 160 L 186 196 L 270 196 C 266 176 240 172 226 158 Z"), f(sk))
    c.drawPath(svg("M -60 10 C -92 -90 -90 -260 -40 -330 C -10 -356 40 -350 54 -310 C 76 -240 70 -100 66 0 Z"), f(cl))
    c.drawPath(svg("M -6 -400 L -14 -330 L 40 -330 L 36 -390 Z"), f(mix(sk, "#5a2f28", .3)))
    c.save(); c.translate(26, -426); c.rotate(14); c.drawOval(skia.Rect.MakeLTRB(-44, -58, 46, 58), f(sk)); c.drawPath(svg("M 40 -10 L 54 10 L 40 18 Z"), f(sk))
    if k == "chen": c.drawPath(svg("M 48 -30 C 46 -84 -52 -88 -58 -14 C -56 24 -44 34 -34 30 C -34 0 -20 -28 48 -30 Z"), f(hr))
    elif k == "xuman": c.drawPath(svg("M 44 -30 C 36 -82 -50 -86 -58 -16 C -58 20 -44 40 -30 36 C -24 0 -4 -26 44 -30 Z"), f(hr)); circ(c, -58, 26, 27, f(hr))
    else: c.drawPath(svg("M 40 -34 C 30 -80 -50 -84 -62 -20 C -74 60 -80 140 -96 210 C -60 230 -14 200 -10 140 C -16 80 -10 20 4 -14 C 16 -30 30 -32 40 -34 Z"), f(hr))
    c.restore()
    if phone:
        limb(c, [(10, -280), (66, -170), (146, -230)], [32, 27, 18], f(mix(cl, "#000000", .12))); circ(c, 156, -240, 17, f(sk)); c.save(); c.translate(168, -262); c.rotate(-18); rrect(c, -10, -46, 14, 84, 5, f("#e9f3f2")); c.restore()
    else: limb(c, [(10, -280), (50, -160), (130, -110)], [32, 27, 18], f(mix(cl, "#000000", .12)))

def crouch(c, k="suhe", shovel=True):
    cl, sk, hr, leg = C[k]; f = fill
    limb(c, [(-60, -130), (90, -210), (60, -20)], [56, 40, 24], f(leg)); c.drawPath(svg("M 36 -30 L 36 0 L 130 0 C 124 -22 96 -26 84 -34 Z"), f("#d8d2c6"))
    c.drawPath(svg("M -110 -110 C -120 -240 -40 -370 40 -390 C 90 -390 110 -340 90 -290 C 60 -220 10 -150 -20 -80 Z"), f(cl))
    c.save(); c.translate(104, -440); c.rotate(24); c.drawOval(skia.Rect.MakeLTRB(-42, -54, 44, 54), f(sk)); c.drawPath(svg("M 40 -30 C 28 -78 -52 -78 -60 -16 C -66 40 -62 70 -56 90 C -30 96 -14 80 -10 40 C -8 10 0 -14 14 -26 Z") if k == "suhe" else svg("M 40 -30 C 28 -78 -52 -78 -60 -16 C -72 60 -84 130 -96 180 C -50 190 -14 120 -10 40 C -8 10 0 -14 14 -26 Z"), f(hr)); c.restore()
    limb(c, [(64, -340), (120, -230), (200, -170)], [30, 25, 17], f(mix(cl, "#000000", .12))); circ(c, 210, -164, 17, f(sk))
    if shovel: c.drawLine(180, -250, 262, -40, f("#6b5138", 1, stroke=12)); c.drawPath(svg("M 244 -60 L 286 -74 L 306 -10 C 300 10 276 14 264 0 Z"), f("#8b979b"))

def lying(c, k="wan", blanket="#2b4a52"):
    """head left; bed surface at y=0"""
    cl, sk, hr, _ = C[k]; f = fill
    c.drawPath(svg("M -390 10 C -400 -70 -200 -80 -170 10 Z"), f("#c9d3d0")); 
    c.drawPath(svg("M -340 -20 C -350 -90 -270 -110 -230 -80 C -200 -60 -190 0 -210 10 L -350 10 Z"), f(hr)); c.drawOval(skia.Rect.MakeLTRB(-296, -84, -206, -18), f(sk)); c.drawPath(svg("M -300 -40 C -300 -96 -240 -104 -210 -80 C -250 -80 -276 -60 -284 -30 Z"), f(hr))
    c.drawPath(svg("M -210 20 C -200 -80 -120 -120 -20 -110 C 80 -116 180 -80 290 -84 C 380 -92 440 -70 450 20 Z"), f(blanket)); c.drawPath(svg("M -160 -50 C -60 -86 60 -60 160 -50 M -60 -20 C 60 -50 200 -30 330 -46"), f(mix(blanket, "#ffffff", .15), .8, stroke=5))

def kneel(c, k="yuan"):
    """side view facing right, on one knee, hand forward"""
    cl, sk, hr, leg = C[k]; f = fill
    limb(c, [(-20, -330), (-10, -40), (-170, -26)], [56, 38, 24], f(leg)); limb(c, [(0, -330), (170, -300), (168, -30)], [54, 40, 24], f(leg)); c.drawPath(svg("M 144 -34 L 140 0 L 250 0 C 244 -22 214 -28 196 -40 Z"), f("#0d1013"))
    c.drawPath(svg("M -70 -300 C -96 -440 -90 -580 -40 -640 C 0 -664 60 -650 72 -600 C 86 -500 70 -380 60 -300 Z"), f(cl)); c.drawPath(svg("M -8 -700 L -14 -636 L 44 -636 L 38 -690 Z"), f(mix(sk, "#5a2f28", .3)))
    c.save(); c.translate(26, -738); c.rotate(-10); c.drawOval(skia.Rect.MakeLTRB(-48, -62, 50, 62), f(sk)); c.drawPath(svg("M 46 -8 L 60 12 L 44 20 Z"), f(sk)); c.drawPath(svg("M 52 -30 C 50 -90 -56 -92 -60 -14 C -58 24 -44 34 -34 30 C -34 0 -20 -26 52 -30 Z"), f(hr)); c.restore()
    limb(c, [(20, -590), (110, -500), (214, -560)], [36, 29, 19], f(mix(cl, "#ffffff", .06))); circ(c, 226, -566, 20, f(sk)); rrect(c, 222, -606, 40, 28, 5, f("#8c1f2a")); circ(c, 242, -612, 8, f("#fff2c8"))

def hug(c):
    c.save(); c.translate(34, 0); man(c, "yuan"); c.restore()
    c.save(); c.translate(-40, 0); c.scale(.9, .9); woman(c, "wan", back=True); c.restore()
    cl = C["yuan"][0]; limb(c, [(150, -770), (90, -610), (-90, -600)], [34, 29, 20], fill(mix(cl, "#ffffff", .08))); circ(c, -102, -600, 20, fill(C["yuan"][1]))

def staged(fn, x, y, s, amb="#6f8f98", rim=None, rdx=-5, rdy=3, dark=.35, flip=False, blur=0):
    """draw a figure graded into its scene, with a rim of light"""
    def f(c): c.translate(x, y); c.scale(-s if flip else s, s); fn(c)
    raw = layer(f); m = surf(); mc = m.getCanvas(); mc.drawImage(raw, 0, 0)
    mc.drawPaint(skia.Paint(Color=col(mix(amb, "#000000", dark)), BlendMode=skia.BlendMode.kModulate))
    if rim:
        r = surf(); rc = r.getCanvas(); rc.drawImage(raw, 0, 0, SO, skia.Paint(ColorFilter=skia.ColorFilters.Blend(col(rim), skia.BlendMode.kSrcIn))); rc.drawImage(raw, -rdx, rdy, SO, skia.Paint(BlendMode=skia.BlendMode.kDstOut))
        mc.drawImage(r.makeImageSnapshot(), 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kSrcATop))
    im = m.makeImageSnapshot()
    if blur: im = layer(lambda c: c.drawImage(im, 0, 0, SO, skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur))))
    return im
