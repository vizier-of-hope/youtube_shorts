"""Flat-noir bust portraits. Every character is a dict of shapes; expression, blink, lip-sync and light are parameters."""
import functools, math, skia
from .gfx import *

PW, PH, CX, CY = 1080, 1500, 540, 520      # portrait canvas; face centre

FACE_F = "M -136 -70 C -142 0 -138 58 -118 104 C -96 150 -44 200 0 204 C 44 200 96 150 118 104 C 138 58 142 0 136 -70 C 130 -180 70 -226 0 -226 C -70 -226 -130 -180 -136 -70 Z"
FACE_M = "M -146 -80 C -152 0 -150 60 -136 112 C -118 164 -56 214 0 218 C 56 214 118 164 136 112 C 150 60 152 0 146 -80 C 140 -190 74 -236 0 -236 C -74 -236 -140 -190 -146 -80 Z"
FACE_W = "M -148 -70 C -156 10 -152 72 -132 122 C -108 172 -52 206 0 208 C 52 206 108 172 132 122 C 152 72 156 10 148 -70 C 140 -184 74 -230 0 -230 C -74 -230 -140 -184 -148 -70 Z"
NECK_F = "M -58 110 C -58 190 -60 240 -74 268 C -110 300 -170 312 -230 336 L 230 336 C 170 312 110 300 74 268 C 60 240 58 190 58 110 Z"
NECK_M = "M -82 120 C -82 200 -86 236 -104 262 C -140 292 -200 306 -260 330 L 260 330 C 200 306 140 292 104 262 C 86 236 82 200 82 120 Z"
BODY_F = "M -64 236 C -150 300 -262 318 -322 384 C -372 446 -392 640 -400 1000 L 400 1000 C 392 640 372 446 322 384 C 262 318 150 300 64 236 C 50 330 -50 330 -64 236 Z"
BODY_M = "M -84 226 C -190 296 -330 312 -398 388 C -450 452 -470 660 -478 1000 L 478 1000 C 470 660 450 452 398 388 C 330 312 190 296 84 226 C 70 330 -70 330 -84 226 Z"

CH = {
 "wan": dict(face=FACE_F, neck=NECK_F, body=BODY_F, skin="#ecc9b0", hair="#221d26", hairhi="#4a3f4e", cloth="#d8cbb4", cloth2="#b9a98e", lip="#c4645c", iris="#3a2a26", lash=1, sex="f"),
 "yuan": dict(face=FACE_M, neck=NECK_M, body=BODY_M, skin="#e6c2a6", hair="#1b1a1f", hairhi="#3b3a44", cloth="#26323b", cloth2="#cfd8da", lip="#b3746a", iris="#2b2422", lash=0, sex="m", glasses=1),
 "suhe": dict(face=FACE_F, neck=NECK_F, body=BODY_F, skin="#e8bf9f", hair="#5a2e22", hairhi="#94533a", cloth="#c9922e", cloth2="#f0e4cc", lip="#c9594c", iris="#4a2c1e", lash=1, sex="f"),
 "xuman": dict(face=FACE_F, neck=NECK_F, body=BODY_F, skin="#efd3c0", hair="#15161c", hairhi="#393c4b", cloth="#e7ebe8", cloth2="#39545a", lip="#b3222a", iris="#22262a", lash=2, sex="f"),
 "chen": dict(face=FACE_W, neck=NECK_M, body=BODY_M, skin="#cfa283", hair="#24262a", hairhi="#5b5f63", cloth="#1f2a35", cloth2="#7f8b92", lip="#9c6456", iris="#241d1a", lash=0, sex="m", old=1),
 "mom": dict(face=FACE_W, neck=NECK_F, body=BODY_F, skin="#dfb899", hair="#3a3336", hairhi="#8b8286", cloth="#6b3b4d", cloth2="#a86a78", lip="#b0645a", iris="#33241f", lash=0, sex="f", old=1),
 "xiaoma": dict(face=FACE_F, neck=NECK_M, body=BODY_M, skin="#e9c5a6", hair="#2a2320", hairhi="#5d4b3f", cloth="#3f6b5c", cloth2="#dfe6dd", lip="#b87064", iris="#33241d", lash=0, sex="m", headset=1),
 "xiaoman": dict(face=FACE_F, neck=NECK_F, body=BODY_F, skin="#eccbb2", hair="#33232a", hairhi="#6d4b52", cloth="#8a4b5e", cloth2="#f0dfd6", lip="#c86a66", iris="#3b2824", lash=1, sex="f"),
}
#           brow dy, inner tilt, eye open, look(x,y), mouth curve, mouth width
EXPR = dict(calm=(0, 0, .92, 0, 0, 0, 1), smile=(-4, -2, .74, 0, 0, 11, 1.12), fear=(-13, 10, 1.14, 5, 0, -6, .84), shock=(-20, 5, 1.30, 0, 0, -2, .72),
            doubt=(-3, -7, .84, -7, 1, -3, .88), sad=(-5, 11, .72, 0, 5, -8, .92), cry=(-6, 13, .60, 0, 6, -9, .96), cold=(9, -11, .72, 0, 0, -2, .96),
            worry=(-9, 9, .94, 0, 2, -4, .94), sleep=(0, 2, 0, 0, 0, 0, .95))

def _eye(c, s, k, ch, op, lx, ly, glare):
    """s=+1 viewer's right"""
    big = 1.12 if ch["sex"] == "f" else .94
    c.save(); c.translate(s * 61, 4); c.scale(s * big, big)
    skin = ch["skin"]; dark = mix(ch["hair"], "#120d10", .5)
    c.drawOval(skia.Rect.MakeLTRB(-40, -28, 44, 24), fill(mix(skin, "#9c5a50", .55), .22, blur=9))
    if op < .12:
        c.drawPath(svg("M -34 6 C -18 16 14 17 36 3"), fill(dark, 1, stroke=5.5))
        if ch["lash"]: c.drawPath(svg("M 24 10 L 34 17 M 34 4 L 45 9"), fill(dark, 1, stroke=3.4))
        c.restore(); return
    u, d = -19 * op, 13 * min(1.05, .55 + .45 * op)
    shape = svg(f"M -34 5 C -24 {u*.9:.1f} 12 {u*1.25:.1f} 36 -3 C 24 {d:.1f} -14 {d*1.25:.1f} -34 5 Z")
    c.save(); c.clipPath(shape, True)
    c.drawPaint(fill("#efe8e0")); rx = lx * s
    circ(c, rx + 1, ly - 1, 16.5, fill(ch["iris"])); circ(c, rx + 1, ly + 3, 11, fill(mix(ch["iris"], "#c98f5e", .45), .6, blur=3)); circ(c, rx + 1, ly - 1, 8, fill("#0c0809"))
    c.drawRect(skia.Rect.MakeLTRB(-40, -30, 40, u * .42), fill("#2a1a20", .38, blur=4))
    circ(c, rx + (6 if s < 0 else -4), ly - 7, 4.6, fill("#ffffff", .95)); circ(c, rx - 4 * s, ly + 7, 2.2, fill("#ffffff", .5))
    c.restore()
    lw = {0: 4.4, 1: 6.4, 2: 7.2}[ch["lash"]]
    c.drawPath(svg(f"M -35 6 C -24 {u*.92:.1f} 12 {u*1.28:.1f} 37 -4"), fill(dark, 1, stroke=lw))
    if ch["lash"]: c.drawPath(svg(f"M 33 -3 C 40 -7 45 -10 {48 if ch['lash']==1 else 54} {-14 if ch['lash']==1 else -20}"), fill(dark, 1, stroke=4.2))
    c.drawPath(svg(f"M -20 {d*.9:.1f} C 0 {d*1.15:.1f} 20 {d*.8:.1f} 33 2"), fill(dark, .45, stroke=2.2))
    c.drawPath(svg(f"M -28 {u-3:.1f} C -14 {u*1.25-7:.1f} 16 {u*1.3-8:.1f} 36 {u*.6-6:.1f}"), fill(mix(skin, "#6b3b36", .6), .55, stroke=2.4))
    c.restore()

def _hair_back(c, k, ch):
    h = fill(ch["hair"])
    if k == "wan": c.drawPath(svg("M -150 -90 C -190 40 -196 200 -210 330 C -220 430 -196 500 -150 520 L 150 520 C 200 500 222 430 212 330 C 198 200 190 40 150 -90 C 130 -250 -130 -250 -150 -90 Z"), h)
    if k == "xiaoman":
        c.drawPath(svg("M 60 -230 C 170 -330 300 -220 286 -20 C 280 90 236 190 214 250 C 230 120 214 0 160 -80 Z"), h)
        c.drawPath(svg("M -146 -80 C -168 0 -150 60 -138 90 L 138 90 C 150 60 168 0 146 -80 Z"), h)
    if k == "suhe": c.drawPath(svg("M -150 -100 C -204 0 -214 100 -196 178 C -170 214 -110 206 -84 180 L 84 180 C 110 206 170 214 196 178 C 214 100 204 0 150 -100 Z"), h)
    if k == "xuman":
        circ(c, 92, 128, 74, h); c.drawPath(svg("M 60 90 C 100 70 160 110 150 160"), fill(ch["hairhi"], .7, stroke=5))
        c.drawPath(svg("M -146 -80 C -166 20 -150 90 -130 120 L 130 120 C 150 90 166 20 146 -80 Z"), h)
    if k == "mom":
        for x, y, r in [(-150, -60, 62), (-172, 20, 60), (-158, 96, 54), (150, -60, 62), (172, 20, 60), (158, 96, 54), (-110, -160, 74), (110, -160, 74), (0, -200, 90)]: circ(c, x, y, r, h)

def _hair_front(c, k, ch):
    h, hi = fill(ch["hair"]), lambda w=4, a=.75: fill(ch["hairhi"], a, stroke=w)
    if k == "wan":
        c.drawPath(svg("M -6 -214 C -70 -200 -104 -120 -122 -50 C -138 20 -150 90 -158 170 C -190 120 -186 -20 -166 -100 C -140 -220 -70 -262 0 -262 C 74 -262 142 -220 168 -100 C 188 -20 192 120 160 170 C 152 90 142 20 126 -44 C 108 -116 60 -186 -6 -214 Z"), h)
        c.drawPath(svg("M -4 -216 C -50 -176 -84 -112 -96 -58 C -70 -120 -30 -170 -4 -216 Z"), h)
        c.drawPath(svg("M -4 -216 C 34 -184 78 -120 92 -70 C 100 -130 50 -190 -4 -216 Z"), h)
        for d in ("M 30 -236 C 110 -210 146 -130 158 -40", "M 54 -244 C 128 -220 164 -140 174 -40", "M -30 -240 C -108 -214 -146 -130 -160 -40", "M -176 60 C -180 160 -190 250 -196 330", "M 178 60 C 184 160 192 250 198 330"): c.drawPath(svg(d), hi())
    if k == "yuan":
        c.drawPath(svg("M -150 -44 C -172 -130 -160 -214 -96 -254 C -30 -292 70 -286 120 -246 C 168 -206 170 -120 152 -44 C 146 -84 138 -116 124 -138 C 96 -132 60 -140 30 -158 C -10 -128 -70 -112 -116 -116 C -132 -96 -144 -72 -150 -44 Z"), h)
        for d in ("M 22 -170 C -20 -140 -70 -126 -112 -128", "M 30 -182 C 0 -200 -60 -210 -104 -190", "M 44 -176 C 84 -168 116 -164 132 -150", "M 40 -200 C 80 -230 120 -220 140 -180"): c.drawPath(svg(d), hi())
        c.drawPath(svg("M -150 -44 L -148 20 L -138 -40 Z M 152 -44 L 149 20 L 139 -40 Z"), h)
    if k == "suhe":
        c.drawPath(svg("M -148 -40 C -176 -140 -130 -258 0 -262 C 130 -258 178 -140 150 -40 C 162 40 176 110 184 172 C 150 120 134 20 122 -62 C 90 -74 74 -110 66 -146 C 30 -90 -60 -66 -120 -64 C -132 20 -150 120 -184 172 C -176 110 -162 40 -148 -40 Z"), h)
        for d in ("M 60 -160 C 20 -110 -60 -86 -118 -82", "M 44 -200 C -20 -160 -90 -140 -136 -110", "M 80 -190 C 110 -150 130 -110 142 -60", "M -160 20 C -166 80 -176 120 -180 150"): c.drawPath(svg(d), hi(5))
    if k == "xuman":
        c.drawPath(svg("M -144 -40 C -168 -150 -120 -254 0 -256 C 120 -254 168 -150 144 -40 C 136 -100 110 -160 40 -200 C -40 -176 -118 -130 -144 -40 Z"), h)
        for d in ("M 40 -204 C -30 -186 -104 -146 -138 -76", "M 30 -224 C -40 -214 -110 -176 -146 -110", "M 60 -204 C 104 -176 130 -130 142 -80"): c.drawPath(svg(d), hi())
        c.drawPath(svg("M -138 -60 C -148 0 -146 40 -134 84"), fill(ch["hair"], 1, stroke=6))
    if k == "chen":
        c.drawPath(svg("M -152 -60 C -164 -160 -132 -236 -60 -254 C 0 -268 70 -264 110 -236 C 154 -204 162 -130 152 -60 C 146 -100 136 -136 116 -156 C 60 -176 -60 -176 -116 -156 C -136 -136 -146 -100 -152 -60 Z"), h)
        for x in range(-90, 100, 22): c.drawLine(x, -236 + abs(x) * .16, x + 7, -200 + abs(x) * .1, hi(3, .5))
        c.drawPath(svg("M -150 -60 L -146 10 L -138 -50 Z M 150 -60 L 146 10 L 138 -50 Z"), h)
    if k == "mom":
        for x, y, r in [(-118, -120, 48), (-70, -172, 50), (-10, -192, 50), (54, -178, 50), (108, -128, 48), (-138, -60, 34), (140, -60, 34)]:
            circ(c, x, y, r, h); c.drawPath(smooth([(x - r * .5, y), (x - r * .1, y - r * .5), (x + r * .5, y - r * .2)], False), hi(4, .55))
    if k == "xiaoma":
        c.drawPath(svg("M -140 -40 C -176 -110 -170 -206 -110 -250 L -96 -278 L -60 -262 L -20 -292 L 14 -268 L 70 -284 L 96 -246 C 160 -210 172 -110 140 -40 L 128 -96 L 96 -60 L 76 -110 L 34 -66 L 10 -118 L -34 -68 L -58 -116 L -92 -62 L -116 -104 Z"), h)
        for d in ("M -20 -250 C -30 -200 -24 -160 -30 -110", "M 40 -250 C 40 -200 50 -160 44 -110", "M -80 -230 C -100 -190 -96 -150 -100 -110", "M 96 -220 C 110 -190 108 -150 106 -110"): c.drawPath(svg(d), hi())
    if k == "xiaoman":
        c.drawPath(svg("M -142 -30 C -170 -150 -120 -256 0 -258 C 120 -256 170 -150 142 -30 C 136 -70 128 -96 116 -112 L -112 -112 C -128 -96 -136 -70 -142 -30 Z"), h)
        c.drawPath(svg("M -114 -130 L -108 -58 C -80 -66 -20 -70 0 -60 C 20 -70 80 -66 108 -58 L 114 -130 Z"), h)
        for x in range(-84, 100, 28): c.drawLine(x * 1.1, -150, x, -72, hi(3, .6))

def _cloth(c, k, ch):
    b = svg(ch["body"]); c1, c2 = ch["cloth"], ch["cloth2"]
    c.drawPath(b, fill(c1))
    c.save(); c.clipPath(b, True)
    if k == "wan":      # chunky knit, wide collar
        for i in range(-13, 14): c.drawPath(svg(f"M {i*32} 330 C {i*36} 500 {i*37} 760 {i*38} 1000"), fill(c2, .45, stroke=5))
        c.drawPath(svg("M -108 262 C -70 372 70 372 108 262"), fill(c2, 1, stroke=30)); c.drawPath(svg("M -112 256 C -72 366 72 366 112 256"), fill(c1, 1, stroke=16))
    elif k == "yuan":   # cardigan over shirt
        c.drawPath(svg("M -118 240 L 0 470 L 118 240 L 80 200 L -80 200 Z"), fill(c2)); c.drawPath(svg("M 0 460 L -46 1000 L 46 1000 Z"), fill(c2))
        c.drawPath(svg("M -118 236 L -140 330 L -58 402 L 0 330 Z"), fill(mix(c2, "#ffffff", .35))); c.drawPath(svg("M 118 236 L 140 330 L 58 402 L 0 330 Z"), fill(mix(c2, "#ffffff", .15)))
        c.drawPath(svg("M -132 326 L -8 560 L -46 1000 M 132 326 L 8 560 L 46 1000"), fill(mix(c1, "#ffffff", .16), 1, stroke=9))
    elif k == "suhe":
        c.drawPath(svg("M -92 250 C -60 390 60 390 92 250 Z"), fill(c2)); c.drawPath(svg("M -110 256 L -60 420 L -14 520 L -14 1000 M 110 256 L 60 420 L 14 520 L 14 1000"), fill(mix(c1, "#3a2008", .45), 1, stroke=8))
        c.drawPath(svg("M -108 250 L -190 320 L -100 440 L -34 480 Z M 108 250 L 190 320 L 100 440 L 34 480 Z"), fill(mix(c1, "#ffffff", .15)))
    elif k == "xuman":
        c.drawPath(svg("M -96 252 L 0 560 L 96 252 Z"), fill(c2)); c.drawPath(svg("M -100 250 L -196 330 L -128 420 L -168 450 L -4 640 L -4 560 Z M 100 250 L 196 330 L 128 420 L 168 450 L 4 640 L 4 560 Z"), fill(mix(c1, "#ffffff", .5)))
        c.drawPath(svg("M -100 250 L -196 330 L -128 420 L -168 450 L -4 640 M 100 250 L 196 330 L 128 420 L 168 450 L 4 640 L 0 1000"), fill("#8fa3a5", .8, stroke=4)); rrect(c, 170, 590, 120, 8, 4, fill("#8fa3a5"))
    elif k == "chen":
        c.drawPath(svg("M -110 246 L -60 330 L 0 400 L 60 330 L 110 246 L 70 200 L -70 200 Z"), fill(c2)); c.drawPath(svg("M -120 232 L -156 330 L -60 440 L 0 392 Z M 120 232 L 156 330 L 60 440 L 0 392 Z"), fill(mix(c1, "#ffffff", .12)))
        c.drawLine(0, 392, 0, 1000, fill("#0d1318", 1, stroke=6)); c.drawPath(svg("M -330 400 L -210 392 M 330 400 L 210 392"), fill("#6f7d88", 1, stroke=10))
    elif k == "mom":
        c.drawPath(svg("M -96 252 C -60 380 60 380 96 252 Z"), fill("#e9d8c8"))
        import random; r = random.Random(4)
        for _ in range(46):
            x, y = r.uniform(-380, 380), r.uniform(330, 960)
            for a in range(5): circ(c, x + 11 * math.cos(a * 1.257), y + 11 * math.sin(a * 1.257), 7, fill(c2, .8))
            circ(c, x, y, 5, fill("#e8c48a"))
    elif k == "xiaoma":
        c.drawPath(svg("M -150 250 C -120 420 120 420 150 250 C 110 300 -110 300 -150 250 Z"), fill(mix(c1, "#0c1a16", .35))); c.drawPath(svg("M -40 390 L -46 560 M 40 390 L 46 540"), fill(c2, 1, stroke=8))
    elif k == "xiaoman":
        c.drawPath(svg("M -100 250 C -60 350 60 350 100 250"), fill(c2, 1, stroke=26))
    c.restore()

def _draw(c, k, e, blink, mouth, glare):
    ch = CH[k]; dy, tilt, op, lx, ly, curve, mw = EXPR[e]; skin = ch["skin"]; op = 0 if blink else op
    shade = mix(skin, "#7a3f3a", .42)
    _hair_back(c, k, ch); 
    c.drawPath(svg(ch["neck"]), fill(mix(skin, "#8a4f45", .16)))
    c.save(); c.clipPath(svg(ch["neck"]), True); c.drawPath(svg("M -140 90 C -90 210 60 250 150 120 L 150 60 L -140 60 Z"), fill(shade, .75, blur=5)); c.restore()
    _cloth(c, k, ch)
    fp = svg(ch["face"]); ew = 146 if ch["sex"] == "m" or ch.get("old") else 136
    for s in (-1, 1):
        c.save(); c.scale(s, 1); c.drawPath(svg(f"M {ew-10} -16 C {ew+16} -34 {ew+26} -6 {ew+20} 24 C {ew+14} 52 {ew} 62 {ew-14} 56 Z"), fill(mix(skin, "#a3584c", .2))); c.restore()
    c.drawPath(fp, fill(skin))
    c.save(); c.clipPath(fp, True)
    for s in (-1, 1): circ(c, s * 84, 66, 42, fill("#d6705e", .20 if ch["sex"] == "f" else .10, blur=20))
    c.drawPath(svg("M -150 -230 L 150 -230 L 150 -96 C 80 -130 -80 -130 -150 -96 Z"), fill(shade, .5, blur=16))
    c.drawPath(svg("M 4 -30 C 12 10 25 38 23 58 C 14 70 2 70 -6 64 C 6 40 4 0 4 -30 Z"), fill(shade, .42, blur=3))
    if ch.get("old"):
        for s in (-1, 1): c.drawPath(svg(f"M {s*32} 74 C {s*48} 88 {s*54} 104 {s*52} 122"), fill(shade, .75, stroke=3.4)); c.drawPath(svg(f"M {s*36} 32 C {s*56} 42 {s*78} 38 {s*92} 28"), fill(shade, .55, stroke=3))
    if k == "chen": c.drawPath(svg("M -132 90 C -110 160 -50 214 0 216 C 50 214 110 160 132 90 C 100 130 60 118 40 98 C 14 88 -14 88 -40 98 C -60 118 -100 130 -132 90 Z"), fill("#2c2e33", .24, blur=6))
    c.restore()
    c.drawPath(svg("M -13 62 C -7 71 -2 66 1 70 C 5 66 10 71 15 61"), fill(mix(shade, "#5a2a28", .4), .9, stroke=3.2))
    for s in (-1, 1): _eye(c, s, k, ch, op, lx, ly, glare)
    th = 1.0 if ch["sex"] == "f" else 1.6
    for s in (-1, 1):
        c.save(); c.translate(s * 62, -46 + dy); c.scale(s, 1); i = -tilt
        c.drawPath(svg(f"M -36 {4+i:.1f} C -14 {-10+i*.5:.1f} 16 {-13:.1f} 42 {1} C 18 {-7+3*th:.1f} -10 {-2+4*th+i*.4:.1f} -36 {4+5*th+i:.1f} Z"), fill(mix(ch["hair"], "#000000", .1), .95)); c.restore()
    # mouth
    c.save(); c.translate(0, 124 if ch["sex"] == "f" else 130); w = 31 * mw * (1 if ch["sex"] == "f" else 1.14); q = curve; lip = ch["lip"]
    if mouth == 0:
        c.drawPath(svg(f"M {-w} {-q*.7:.1f} C {-w*.5} {-9+q*.3:.1f} {-6} {-10+q*.4:.1f} 0 {-6+q*.4:.1f} C 6 {-10+q*.4:.1f} {w*.5} {-9+q*.3:.1f} {w} {-q*.7:.1f} C {w*.5} {5+q*.7:.1f} {-w*.5} {5+q*.7:.1f} {-w} {-q*.7:.1f} Z"), fill(lip))
        c.drawPath(svg(f"M {-w*.8} {1-q*.3:.1f} C {-w*.4} {15+q*.7:.1f} {w*.4} {15+q*.7:.1f} {w*.8} {1-q*.3:.1f} C {w*.4} {4+q*.7:.1f} {-w*.4} {4+q*.7:.1f} {-w*.8} {1-q*.3:.1f} Z"), fill(mix(lip, "#ffffff", .16)))
        c.drawPath(svg(f"M {-w-2} {-q*.8:.1f} C {-w*.4} {3+q*.8:.1f} {w*.4} {3+q*.8:.1f} {w+2} {-q*.8:.1f}"), fill(mix(lip, "#30080c", .7), 1, stroke=3.2))
    else:
        o = 9 if mouth == 1 else 19; w *= .92 if mouth == 1 else .84
        m = svg(f"M {-w} 0 C {-w*.6} {-o*.9} {w*.6} {-o*.9} {w} 0 C {w*.7} {o*1.6} {-w*.7} {o*1.6} {-w} 0 Z")
        c.drawPath(m, fill("#3d0f14")); c.save(); c.clipPath(m, True); rrect(c, -w * .7, -o * .9, w * 1.4, o * .62, 4, fill("#f4ece4")); c.drawOval(skia.Rect.MakeLTRB(-w * .5, o * .6, w * .5, o * 1.8), fill("#a8474a")); c.restore()
        c.drawPath(m, fill(lip, 1, stroke=6.5))
    c.restore()
    _hair_front(c, k, ch)
    if ch.get("glasses"):
        for s in (-1, 1):
            r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(s * 64 - 50, -34, 100, 74), 26, 26)
            if glare:
                c.save(); c.clipRRect(r, True); c.drawPaint(fill("#dfeef0", .93)); c.drawPaint(fill("#ffffff", 1, shader=lin(s * 64 - 40, -34, s * 64 + 40, 40, [(0, ("#ffffff", .95)), (.5, ("#a9c9cf", .5)), (1, ("#f7ffff", .9))]))); c.restore()
            else:
                c.save(); c.clipRRect(r, True); c.drawPath(svg(f"M {s*64+6} -40 L {s*64+34} -40 L {s*64-10} 50 L {s*64-36} 50 Z"), fill("#ffffff", .13)); c.restore()
            c.drawRRect(r, fill("#14171b", 1, stroke=5.5))
        c.drawPath(svg("M -14 -8 C -6 -16 6 -16 14 -8"), fill("#14171b", 1, stroke=5.5)); c.drawPath(svg("M -114 -12 L -150 -18 M 114 -12 L 150 -18"), fill("#14171b", 1, stroke=6))
    if ch.get("headset"):
        c.drawPath(svg("M -158 0 C -190 -340 190 -340 158 0"), fill("#1c2126", 1, stroke=16)); rrect(c, -186, -30, 46, 92, 20, fill("#2c343b")); rrect(c, 140, -30, 46, 92, 20, fill("#2c343b")); c.drawPath(svg("M -160 56 C -150 130 -110 150 -66 146"), fill("#1c2126", 1, stroke=7)); circ(c, -62, 146, 10, fill("#1c2126"))
    if k == "xuman": circ(c, -146, 72, 7, fill("#e9edf0")); circ(c, 146, 72, 7, fill("#e9edf0"))
    if k == "suhe": c.drawPath(svg("M -150 60 L -150 96 M 150 60 L 150 96"), fill("#e9b84a", 1, stroke=6))
    if e == "cry":
        for s in (-1, 1): c.drawPath(svg(f"M {s*70} 24 C {s*80} 60 {s*78} 90 {s*70} 128"), fill("#ffffff", .5, stroke=7)); circ(c, s * 70, 130, 8, fill("#ffffff", .75))

@functools.lru_cache(40)
def portrait(k, e="calm", blink=0, mouth=0, glare=0, key=AMBER, amb="#4b7480", side=-1, hard=.62, police=0):
    """lit portrait image. side=-1: key light from viewer's left"""
    raw = layer(lambda c: (c.translate(CX, CY), c.scale(1.16, 1.16), _draw(c, k, e, blink, mouth, glare)), PW, PH)
    s = surf(PW, PH); c = s.getCanvas(); c.drawImage(raw, 0, 0)
    c.drawPaint(fill(amb, .62, blend="atop") if 0 else skia.Paint(Shader=lin(0, 0, PW, 0, [(0, (mix(amb, "#ffffff", .38), 1)), (1, (mix(amb, "#0a1016", .12), 1))]), BlendMode=skia.BlendMode.kModulate) if 0 else fill("#000000", 0))
    # ambient multiply, masked to the figure
    m = surf(PW, PH); mc = m.getCanvas(); mc.drawImage(raw, 0, 0)
    mc.drawPaint(skia.Paint(Color=col(mix(amb, "#ffffff", .30)), BlendMode=skia.BlendMode.kModulate))
    # terminator: hard-edged noir shadow running down the face
    sh = surf(PW, PH); sc = sh.getCanvas(); sc.translate(CX, CY); sc.scale(1.16, 1.16); sc.scale(-side, 1)
    sc.drawPath(svg("M 14 -330 C 30 -200 34 -90 16 -40 C 40 0 50 40 40 66 C 24 74 30 96 22 118 C 40 136 34 160 26 206 C 40 260 96 300 130 420 C 160 600 170 800 170 1100 L 700 1100 L 700 -330 Z"), fill("#000000", hard, blur=5))
    lit = m.makeImageSnapshot()
    out = surf(PW, PH); oc = out.getCanvas(); oc.drawImage(lit, 0, 0)
    # key light: brighten lit side
    k2 = surf(PW, PH); kc = k2.getCanvas(); kc.drawImage(raw, 0, 0)
    kc.drawPaint(skia.Paint(Color=col(mix(key, "#ffffff", .50)), BlendMode=skia.BlendMode.kModulate))
    ks = surf(PW, PH); kk = ks.getCanvas(); kk.drawImage(k2.makeImageSnapshot(), 0, 0)
    kk.drawImage(sh.makeImageSnapshot(), 0, 0, SO, skia.Paint(BlendMode=skia.BlendMode.kDstOut, Alphaf=1.0 / max(hard, .01) * hard))
    oc.drawImage(ks.makeImageSnapshot(), 0, 0, SO, skia.Paint(Alphaf=.92, BlendMode=skia.BlendMode.kSrcATop))
    tint = "#06141a"; oc.drawImage(sh.makeImageSnapshot(), 0, 0, SO, skia.Paint(Alphaf=.72, BlendMode=skia.BlendMode.kSrcATop, ColorFilter=skia.ColorFilters.Blend(col(tint), skia.BlendMode.kSrcIn)))
    if police:
        oc.drawPaint(skia.Paint(Shader=lin(0, 0, PW, 0, [(0, (RED, .55)), (.42, (RED, 0)), (.62, ("#2f6bff", 0)), (1, ("#2f6bff", .6))]), BlendMode=skia.BlendMode.kSrcATop))
    # rim light on the shadow side
    def rim(color, dx, dy, a):
        r = surf(PW, PH); rc = r.getCanvas(); rc.drawImage(raw, 0, 0, SO, skia.Paint(ColorFilter=skia.ColorFilters.Blend(col(color), skia.BlendMode.kSrcIn)))
        rc.drawImage(raw, dx, dy, SO, skia.Paint(BlendMode=skia.BlendMode.kDstOut)); oc.drawImage(r.makeImageSnapshot(), 0, 0, SO, skia.Paint(Alphaf=a, BlendMode=skia.BlendMode.kSrcATop, ImageFilter=skia.ImageFilters.Blur(1.2, 1.2)))
    rim(mix(amb, "#d8f4ff", .55), 9 * side, 5, .8); rim(mix(key, "#ffffff", .5), -6 * side, 4, .75)
    # body falls into dark
    oc.drawPaint(skia.Paint(Shader=lin(0, 820, 0, 1460, [(0, ("#050b0d", 0)), (1, ("#050b0d", .82))]), BlendMode=skia.BlendMode.kSrcATop))
    return out.makeImageSnapshot()
