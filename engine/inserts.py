"""Close-ups. fn(c, t, o) draws a full frame; static plates are cached."""
import random, functools
from .gfx import *
from .scenes import vig, rain, city, LIGHT, drops, backdrop
from .portrait import portrait

@functools.lru_cache(16)
def plate(key, fn): return layer(fn)
def stage(c, a, b, spot=None, sy=760, r=760, sa=.45):
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, [(0, a), (1, b)])))
    if spot: glow(c, 540, sy, r, spot, sa)
def table(c, y, a, b): rect(c, 0, y, W, H - y, skia.Paint(Shader=lin(0, y, 0, H, [(0, a), (1, b)]))); rect(c, 0, y, W, 5, fill("#ffffff", .12))
def push(c, t, k=.022, x=540, y=780): z = 1.02 + k * t; c.translate(x, y); c.scale(z, z); c.translate(-x, -y)
def steam(c, t, x, y, a=.24, s=1):
    for i in range(6):
        u = (t * .28 + i / 6) % 1; circ(c, x + 46 * s * math.sin(u * 5 + i * 1.7), y - u * 420 * s, (22 + 62 * u) * s, fill("#ffffff", a * (1 - u) * min(1, u * 6), blur=20))
def hand(c, sk="#d9b196", sleeve="#26323b", flip=False):
    """hand from the right, index finger pointing to (0,0)"""
    c.save(); 
    if flip: c.scale(-1, 1)
    c.drawPath(svg("M 420 -40 L 900 40 L 900 330 L 400 210 Z"), fill(sleeve)); c.drawPath(svg("M 392 -46 L 440 -40 L 424 220 L 372 206 Z"), fill(mix(sleeve, "#ffffff", .45)))
    c.drawPath(svg("M 0 -20 C -20 -14 -20 18 0 26 L 150 46 C 130 70 140 96 164 98 C 150 120 164 144 186 142 C 180 166 200 184 226 178 C 280 214 350 212 390 190 L 400 -20 C 340 -50 280 -70 220 -58 L 170 -34 Z"), fill(sk))
    c.drawPath(svg("M 150 46 C 190 52 220 50 244 44 M 164 98 C 200 102 226 100 250 92 M 186 142 C 214 146 236 142 256 134"), fill(mix(sk, "#5a2f28", .5), .8, stroke=5)); c.drawPath(svg("M 2 -12 C -10 -8 -10 12 2 18 L 30 20 L 32 -10 Z"), fill(mix(sk, "#ffffff", .4), .8)); c.restore()

def tea(c, t, o):
    def bg(c):
        stage(c, "#13211f", "#070c0b", AMBER, 700, 900, .4); table(c, 1080, "#4c321d", "#1a0f08"); c.drawOval(skia.Rect.MakeLTRB(230, 1060, 850, 1180), fill("#000000", .45, blur=22))
        c.drawPath(svg("M 300 720 L 780 720 C 780 940 720 1100 640 1110 L 440 1110 C 360 1100 300 940 300 720 Z"), fill("#e9e2d2")); c.drawPath(svg("M 560 720 L 780 720 C 780 940 720 1100 640 1110 L 560 1110 Z"), fill("#8f8a7c", .5, blur=24)); c.drawPath(svg("M 776 780 C 920 770 910 970 730 980"), fill("#d6cebc", 1, stroke=34))
        c.drawOval(skia.Rect.MakeLTRB(300, 664, 780, 776), fill("#f6f0e2")); c.drawOval(skia.Rect.MakeLTRB(322, 680, 758, 764), fill("#8a4b1c")); c.drawOval(skia.Rect.MakeLTRB(322, 690, 758, 764), fill("#b46a2a")); c.drawPath(svg("M 400 720 C 440 700 500 704 540 716"), fill("#ffd9a0", .7, stroke=7))
        for x, y, a in [(600, 724, 20), (650, 712, -30), (470, 738, 60)]: c.save(); c.translate(x, y); c.rotate(a); c.drawOval(skia.Rect.MakeLTRB(-22, -7, 22, 7), fill("#4a5a28")); c.restore()
        c.drawPath(svg("M 380 860 C 400 960 440 1040 480 1070"), fill("#ffffff", .5, stroke=14)); vig(c)
    push(c, t); c.drawImage(plate("tea", bg), 0, 0); steam(c, t, 540, 690); 
    for i in range(3): u = (t * .4 + i / 3) % 1; c.drawOval(skia.Rect.MakeLTRB(540 - 190 * u, 722 - 32 * u, 540 + 190 * u, 722 + 32 * u), fill("#ffd9a0", .35 * (1 - u), stroke=3))

def plant(c, t, o):
    dead = o.get("dead")
    def bg(c):
        stage(c, "#172823", "#080e0c", AMBER if not dead else "#8d8a6a", 640, 800, .35); table(c, 1160, "#33413a", "#0c1210"); c.drawPath(svg("M 370 880 L 710 880 L 670 1180 L 410 1180 Z"), fill("#a4553a")); c.drawPath(svg("M 560 880 L 710 880 L 670 1180 L 560 1180 Z"), fill("#000000", .22)); rrect(c, 346, 850, 388, 56, 10, fill("#bd6a4a")); c.drawOval(skia.Rect.MakeLTRB(362, 846, 718, 884), fill("#2a1a12")); vig(c)
    push(c, t); c.drawImage(plate(("plant", dead), bg), 0, 0)
    r = random.Random(3)
    for i in range(15):
        a = -100 + i * 14.3 + r.uniform(-6, 6); L = r.uniform(230, 380); sw = 2.5 * math.sin(t * 1.2 + i); cl = mix("#7a6a3a", "#3a2f1c", r.random()) if dead else mix("#2f8059", "#184a37", r.random()); c.save(); c.translate(540 + (i - 7) * 11, 866); c.rotate(a * (1.25 if dead else .8) + sw)
        b = 130 if dead else 30; c.drawPath(svg(f"M 0 0 C {b*.3} {-L*.4:.0f} {b*.6} {-L*.6:.0f} {b} {-L*.72:.0f}"), fill(mix(cl, "#000000", .3), 1, stroke=7)); c.translate(b, -L * .72); c.rotate(120 if dead else 0); c.drawPath(svg("M 0 0 C -58 -40 -54 -120 0 -168 C 54 -120 58 -40 0 0 Z"), fill(cl)); c.drawLine(0, 0, 0, -140, fill("#ffffff", .15, stroke=3)); c.restore()
    if not dead:
        u = min(1, t / .5); c.save(); c.translate(800, 470); c.rotate(-58 * ease(u)); c.drawPath(svg("M -110 -80 L 110 -80 C 110 40 70 100 40 104 L -40 104 C -70 100 -110 40 -110 -80 Z"), fill("#e9e2d2")); c.drawPath(svg("M 106 -40 C 190 -40 180 60 84 60"), fill("#d6cebc", 1, stroke=20)); c.restore()
        if t > .4:
            h = min(1, (t - .4) * 3) * 420; c.drawPath(svg(f"M 690 470 C 640 480 600 560 596 {470+h:.0f} L 612 {470+h:.0f} C 620 580 660 500 716 490 Z"), fill("#b46a2a", .92))

def finger(c, t, o):
    def bg(c):
        stage(c, "#0a1417", "#04080a", "#7fc4cc", 820, 800, .32); c.save(); c.translate(480, 780); c.rotate(-9); rrect(c, -250, -480, 500, 1010, 62, fill("#0b0f11")); rrect(c, -250, -480, 500, 1010, 62, fill("#46565c", 1, stroke=6)); rrect(c, -232, -462, 464, 974, 48, fill("#10262c"))
        text(c, "03:07", 0, -250, "light", 130, "#dff3f0", align="c"); text(c, "触摸指纹以解锁", 0, 170, "reg", 36, "#9dbfc2", align="c"); c.restore()
    c.save(); push(c, t); c.drawImage(plate("finger", bg), 0, 0); c.save(); c.translate(480, 780); c.rotate(-9); on = t > 1.15; cl = "#6fe0b0" if on else "#8fc8cf"
    for i in range(6): c.drawArc(skia.Rect.MakeLTRB(-16 - i * 13, 280 - 18 - i * 15, 16 + i * 13, 280 + 18 + i * 15), 150 - i * 9, 240 + i * 14, False, fill(cl, .95, stroke=5))
    if on: glow(c, 0, 280, 330, "#6fe0b0", .5 * max(0, 1 - (t - 1.15)))
    c.restore(); d = 1 - ease(t / 1.1); c.save(); c.translate(560 + 330 * d, 1048 + 190 * d); c.rotate(4); hand(c, "#ecc9b0", "#cdbfa6"); c.restore()
    c.save(); c.translate(760 + 330 * d, 1010 + 190 * d); c.rotate(17); c.scale(1.12, 1.12); c.drawPath(svg("M 40 -40 C -20 -40 -20 20 40 26 L 420 90 L 440 -40 C 330 -110 150 -110 40 -40 Z"), fill("#b98f76")); c.drawPath(svg("M 60 26 C 0 40 6 90 66 92 L 400 150 L 420 70 Z M 90 92 C 40 104 46 150 100 152 L 390 200 L 410 130 Z"), fill("#a98068")); c.drawPath(svg("M 392 -80 L 900 -20 L 900 330 L 372 210 Z"), fill("#1c262d")); c.restore(); vig(c, .7); c.restore()

def cup_broken(c, t, o):
    r = random.Random(12)
    def bg(c):
        stage(c, "#8f8d7e", "#3c4442", "#ffe7b4", 700, 900, .5)
        for x in range(0, W, 180):
            for y in range(0, H, 180): c.drawRect(skia.Rect.MakeXYWH(x, y, 180, 180), fill("#5c625c", .5, stroke=4))
        c.drawOval(skia.Rect.MakeLTRB(200, 900, 880, 1130), fill("#fbf6ea", .92)); c.drawOval(skia.Rect.MakeLTRB(700, 820, 860, 900), fill("#fbf6ea", .9)); vig(c, .7)
    push(c, t); c.drawImage(plate("cup", bg), 0, 0); u = ease(t / .45); e = 1 - u
    for i in range(17):
        a = i * 2.4; R = (60 + r.uniform(60, 370)) * u; x, y = 540 + R * math.cos(a), 900 + R * .62 * math.sin(a) - 420 * u * e * 2; s = r.uniform(26, 92); n = r.choice([3, 4, 5]); pts = [(s * r.uniform(.6, 1) * math.cos(k * 6.28 / n), s * r.uniform(.6, 1) * math.sin(k * 6.28 / n)) for k in range(n)]
        c.save(); c.translate(x, y); c.rotate(r.uniform(0, 360) + 240 * e); c.translate(0, 9); c.drawPath(poly(pts), fill("#22302f", .4, blur=6)); c.translate(0, -9); c.drawPath(poly(pts), fill(r.choice(["#ffffff", "#f4efe2", "#dcd6c6"]))); c.drawPath(poly(pts), fill("#b9b29f", 1, stroke=3)); c.restore()
    if t < .12: c.drawPaint(fill("#ffffff", .8 * (1 - t / .12)))

def shoes(c, t, o):
    def one(c):
        c.drawPath(svg("M -210 40 C -220 -60 -150 -90 -90 -84 C -20 -78 20 -30 110 -14 C 190 0 236 24 230 70 L -206 74 Z"), fill("#e9e4d6")); c.drawPath(svg("M -212 66 L 234 62 C 240 96 226 108 200 108 L -190 110 C -214 108 -216 90 -212 66 Z"), fill("#cfc7b4"))
        c.drawPath(svg("M -30 -62 L 20 -20 M 10 -46 L 50 -8 M -70 -76 L -14 -36"), fill("#8a8577", 1, stroke=8)); c.drawPath(svg("M -214 60 C -160 20 -120 74 -60 44 C 0 14 60 70 120 36 C 170 16 210 40 234 58 L 226 108 L -204 110 Z"), fill("#4a3322")); r = random.Random(4); [circ(c, r.uniform(-190, 210), r.uniform(-50, 60), r.uniform(3, 12), fill("#4a3322")) for _ in range(26)]
    def bg(c):
        stage(c, "#a7a08c", "#4d4b40", "#ffe7b4", 760, 800, .5); rect(c, 0, 0, W, 560, fill("#7d8a7f")); rect(c, 0, 545, W, 26, fill("#ece4d0")); rrect(c, 130, 700, 820, 470, 18, fill("#6b3b32")); c.drawRect(skia.Rect.MakeXYWH(160, 730, 760, 410), fill("#a86a50", 1, stroke=6)); text(c, "出入平安", 540, 1118, "serifm", 64, "#d9a65a", align="c", track=20)
        for x, y, a in ((440, 850, -7), (620, 960, 5)): c.save(); c.translate(x, y); c.rotate(a); c.translate(0, 30); c.drawOval(skia.Rect.MakeLTRB(-220, 40, 240, 110), fill("#000000", .4, blur=16)); c.translate(0, -30); one(c); c.restore()
        for x, y in ((300, 1240), (420, 1300), (690, 1230), (800, 1310)): c.drawOval(skia.Rect.MakeLTRB(x - 46, y - 18, x + 46, y + 18), fill("#4a3322", .6))
        vig(c, .65)
    push(c, t); c.drawImage(plate("shoes", bg), 0, 0)

def phone_dark(c, t, o):
    def bg(c):
        stage(c, "#0a1417", "#04080a", AMBER, 300, 900, .20); c.save(); c.translate(540, 820); c.rotate(-4); rrect(c, -330, -640, 660, 1280, 80, fill("#1b2529")); rrect(c, -312, -622, 624, 1244, 64, fill("#030607")); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-312, -622, 624, 1244), 64, 64), True)
        glow(c, 120, -330, 420, AMBER, .22); w = portrait("wan", "fear", key="#8fb0b6"); c.saveLayerAlpha(None, 105); c.translate(-250, -90); c.scale(.62, .62); c.translate(-240, 0); c.drawImage(w, 0, 0, SO); c.restore(); c.restore(); c.restore()
    c.save(); push(c, t); c.drawImage(plate("pdark", bg), 0, 0); a = ease((t - .35) / .8)
    if a > 0:
        c.save(); c.translate(540, 820); c.rotate(-4); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-312, -622, 624, 1244), 64, 64), True); m = portrait("yuan", "calm", glare=1, key=AMBER); c.saveLayerAlpha(None, int(215 * a)); c.translate(20 + 30 * (1 - a), -560); c.scale(.72, .72); c.translate(-460, 0); c.drawImage(m, 0, 0, SO); c.restore(); c.drawPath(svg("M -312 -622 L 60 -622 L -200 622 L -312 622 Z"), fill("#ffffff", .045)); c.restore()
    vig(c, .7); c.restore()

def bangle(c, t, o):
    def bg(c):
        stage(c, "#a9c4bc", "#50706a", "#ffffff", 700, 800, .4); c.save(); c.translate(540, 800); c.rotate(-18); c.drawPath(svg("M -900 -150 L 40 -120 C 120 -118 200 -110 300 -120 C 420 -130 520 -90 560 -60 C 520 -40 440 -54 400 -50 C 470 -20 560 0 600 30 C 560 50 470 30 420 20 C 470 50 540 80 560 110 C 520 124 440 96 390 84 C 420 110 460 140 460 160 C 420 170 340 140 270 118 C 180 120 100 120 40 116 L -900 160 Z"), fill("#efd3c0")); c.drawPath(svg("M -900 30 L 40 40 C 160 60 260 90 270 118 C 180 120 100 120 40 116 L -900 160 Z"), fill("#b98f7e", .4, blur=12))
        c.drawPath(svg("M -900 -230 L -190 -190 C -170 -80 -170 100 -190 210 L -900 260 Z"), fill("#eef2ef")); c.drawPath(svg("M -190 -190 C -170 -80 -170 100 -190 210 L -230 212 C -210 100 -210 -80 -230 -192 Z"), fill("#c3cfcb"))
        c.drawOval(skia.Rect.MakeLTRB(-92, -146, 0, 146), fill("#5c686c", 1, stroke=34)); c.drawOval(skia.Rect.MakeLTRB(-96, -148, -4, 144), fill("#d9e2e6", 1, stroke=24)); c.drawArc(skia.Rect.MakeLTRB(-98, -148, -6, 144), 150, 90, False, fill("#ffffff", 1, stroke=9)); [c.drawLine(-9 + 4 * math.sin(i), -90 + i * 26, 5, -86 + i * 26, fill("#77868c", 1, stroke=4)) for i in range(8)]; c.restore(); vig(c, .6)
    push(c, t, .03); c.drawImage(plate("bangle", bg), 0, 0); u = (t * .8) % 1.6; 
    if u < 1: x, y = 470 + 20 * u, 700 + 200 * u; s = 46 * math.sin(u * 3.14); c.drawPath(poly([(x, y - s), (x + 7, y - 7), (x + s, y), (x + 7, y + 7), (x, y + s), (x - 7, y + 7), (x - s, y), (x - 7, y - 7)]), fill("#ffffff", .95))

def hair(c, t, o):
    fl = o.get("fallen")
    def bg(c):
        if fl: stage(c, "#2a3a34", "#0a100e", "#dcefc9", 760, 700, .3); [c.drawLine(x, 0, 540 + (x - 540) * 1.6, H, fill("#000000", .3, stroke=6)) for x in range(-200, 1300, 170)]
        else:
            stage(c, "#59483a", "#2c221a"); rect(c, 0, 0, 500, H, fill("#6b5644")); rect(c, 500, 0, 40, H, fill("#080605")); rect(c, 540, 0, 30, H, fill("#3a2e24")); rrect(c, 640, 1010, 90, 260, 20, fill("#b8c2c6")); rrect(c, 600, 1100, 300, 44, 22, fill("#e4eaec")); glow(c, 520, 760, 620, "#ffe3ae", .32)
        vig(c)
    push(c, t, .05); c.drawImage(plate(("hair", fl), bg), 0, 0); s = 8 * math.sin(t * 2.1)
    p = svg("M 300 800 C 420 700 520 880 640 780 C 720 720 780 790 800 760") if fl else svg(f"M 520 700 C 470 720 {430+s:.1f} 780 {400+s*2:.1f} 900 C {390+s*2:.1f} 960 {410+s*2:.1f} 1000 {396+s*3:.1f} 1050")
    c.translate(0, 10 if fl else 0); c.drawPath(p, fill("#000000", .5, stroke=6, blur=5)); c.translate(0, -10 if fl else 0); c.drawPath(p, fill("#120e10", 1, stroke=5)); c.drawPath(p, fill("#e9c48a", .75, stroke=1.6))
    if fl: c.drawOval(skia.Rect.MakeLTRB(250, 660, 850, 910), fill(RED, .45 + .3 * math.sin(t * 3), stroke=6))
    if not fl: a = .5 + .5 * math.sin(t * 3); c.drawOval(skia.Rect.MakeLTRB(330, 640, 590, 1100), fill(RED, .35 + .4 * a, stroke=6))

def ring(c, t, o):
    n = o.get("inner", 0)
    def bg(c): stage(c, "#241a26", "#0a070c", AMBER, 740, 800, .42); vig(c)
    push(c, t, .03); c.drawImage(plate("ring", bg), 0, 0)
    if n == 0:
        c.drawPath(svg("M 250 1010 L 830 1010 L 800 1200 L 280 1200 Z"), fill("#6d1722")); c.drawPath(svg("M 250 1010 L 830 1010 L 790 900 L 290 900 Z"), fill("#24070c")); c.drawOval(skia.Rect.MakeLTRB(380, 610, 700, 990), fill("#6f5220", 1, stroke=44)); c.drawOval(skia.Rect.MakeLTRB(376, 604, 696, 984), fill("#e9bf62", 1, stroke=30)); c.drawArc(skia.Rect.MakeLTRB(374, 602, 694, 982), 160, 80, False, fill("#fff2c8", 1, stroke=10)); rect(c, 290, 930, 500, 90, fill("#3b0c14"))
        c.drawPath(poly([(470, 520), (610, 520), (660, 570), (540, 690), (420, 570)]), fill("#cfeef2")); c.drawPath(poly([(470, 520), (540, 570), (610, 520)]), fill("#ffffff")); c.drawPath(poly([(420, 570), (540, 570), (540, 690)]), fill("#9fd0da")); c.drawPath(poly([(540, 570), (660, 570), (540, 690)]), fill("#7bb6c4")); s = 70 * abs(math.sin(t * 2)); [c.drawLine(600 - s * a, 530 - s * b, 600 + s * a, 530 + s * b, fill("#ffffff", .9, stroke=5)) for a, b in ((1, 0), (0, 1))]
    else:
        c.drawOval(skia.Rect.MakeLTRB(-160, 480, 1240, 1160), fill("#8a672a")); c.drawOval(skia.Rect.MakeLTRB(-160, 440, 1240, 1080), fill("#efc86c")); c.save(); c.clipPath(skia.Path().addOval(skia.Rect.MakeLTRB(-120, 500, 1200, 1060)), True); c.drawPaint(skia.Paint(Shader=lin(0, 500, 0, 1060, [(0, "#7d5a1e"), (.5, "#d9ab4c"), (1, "#a37a2c")]))); c.drawOval(skia.Rect.MakeLTRB(-60, 860, 1140, 1400), fill("#120b10"))
        a = min(1, .3 + t * .5) if n == 1 else 1; text(c, "屿 ♥ 晚", 540, 720, "serifm", 118, "#4d3408", a * (.55 if n == 1 else 1), align="c", track=16); text(c, "06 . 18", 540, 810, "serifm", 58, "#4d3408", a * (.45 if n == 1 else 1), align="c", track=10); x = -300 + (t * 420) % 1900; c.drawPath(poly([(x, 480), (x + 120, 480), (x - 20, 1080), (x - 140, 1080)]), fill("#ffffff", .28, blur=22)); c.restore()

def old_phone(c, t, o):
    def bg(c): stage(c, "#152328", "#060b0d", "#7fc4cc", 780, 700, .3); vig(c)
    c.drawImage(plate("oldp", bg), 0, 0); sh = 9 * math.sin(t * 90) * (1 if (t % 1.3) < .7 else 0); push(c, t); c.translate(540 + sh, 800); c.rotate(-12); glow(c, 0, 0, 760, "#9fe0e4", .30); rrect(c, -250, -470, 500, 960, 46, fill("#2c3639")); rrect(c, -232, -400, 464, 800, 12, fill("#12333a"))
    text(c, "23:59", 0, -170, "light", 150, "#effffc", align="c"); rrect(c, -206, -60, 412, 150, 26, fill("#f1e8d9", .95)); text(c, "我", -176, -4, "bold", 34, "#5a4630"); text(c, "1条新消息", -176, 54, "med", 42, "#15110c"); circ(c, 0, 446, 27, fill("#5b686c", 1, stroke=5)); c.drawPath(svg("M 90 -400 L 130 -250 L 84 -130 L 160 40 M 130 -250 L 232 -210 M 84 -130 L -40 -80"), fill("#dffaf8", .5, stroke=3))

def rail(c, t, o):
    def bg(c): stage(c, "#0c1d25", "#050b0e", "#9cc4cc", 600, 900, .25); [rrect(c, 100 + (i * 337) % 760, 1010 + i * 24, 70 + (i * 71) % 190, 4, 2, fill("#9cc4cc", .3)) for i in range(26)]; vig(c)
    c.drawImage(plate("rail", bg), 0, 0); u = max(0, t - .8) * .62; y = 640 + 900 * u * u; c.save(); c.translate(540, y); c.rotate(-14 - 60 * u); rrect(c, -520, -60, 1040, 60, 12, fill("#8fa5ac")); rrect(c, -520, 60, 1040, 60, 12, fill("#7d9299")); rect(c, -520, -60, 1040, 12, fill("#d8e9ed")); [rect(c, x, -100, 34, 300, fill("#53666c")) for x in (-380, 0, 350)]; c.restore()
    for i in range(4): a = i * 1.7; k = max(0, t - .3 * i) * .6; c.save(); c.translate(250 + i * 190 + 40 * math.sin(a), 520 + 700 * k * k); c.rotate(400 * k + 60 * i); rrect(c, -15, -46, 30, 80, 5, fill("#b7c3c7")); rrect(c, -30, -60, 60, 30, 8, fill("#dfe8ea")); c.restore()
    if t > 2.2: u = min(1, (t - 2.2) * 1.1); [c.drawOval(skia.Rect.MakeLTRB(540 - 420 * u * k, 1240 - 60 * u * k, 540 + 420 * u * k, 1240 + 60 * u * k), fill("#dff4f8", .7 * (1 - u), stroke=7)) for k in (1, .6)]
    rain(110, a=.35)(c, t)

def seat(c, t, o):
    def bg(c): stage(c, "#16252b", "#070d10", "#cfe3e8", 700, 800, .28); [c.drawLine(0, y, W, y, fill("#9cc4cc", .07, stroke=2)) for y in range(0, H, 60)]; [c.drawLine(x, 0, x, H, fill("#9cc4cc", .07, stroke=2)) for x in range(0, W, 60)]; vig(c)
    c.drawImage(plate("seat", bg), 0, 0); u = eio((t - .4) / 1.1); x = 620 + 130 * u
    c.drawPath(svg("M 90 1150 L 150 1150 L 210 930 L 180 920 Z"), fill("#7d9299")); rrect(c, 150, 900, 110, 34, 10, fill("#c5dadf")); text(c, "刹车", 176, 1210, "med", 40, FOG, align="c"); c.drawArc(skia.Rect.MakeLTRB(250, 560, 420, 760), 70, 220, False, fill("#7d9299", 1, stroke=20))
    c.save(); c.translate(x, 0); c.drawPath(svg("M -170 990 C -190 930 -150 900 -90 900 L 110 900 L 180 520 C 190 470 270 470 276 520 L 240 980 C 236 1040 200 1060 160 1060 L -110 1060 C -150 1060 -164 1030 -170 990 Z"), fill("#b9853a")); rrect(c, 190, 400, 100, 96, 26, fill("#b9853a")); rect(c, -150, 1070, 340, 20, fill("#53666c")); c.restore(); rect(c, 380, 1096, 640, 14, fill("#39505a"))
    c.drawLine(262, 1000, x - 190, 1000, fill(RED, 1, stroke=6)); [c.drawLine(a, 975, a, 1025, fill(RED, 1, stroke=6)) for a in (262, x - 190)]; text(c, f"{int(162 + 18 * u)} cm", (262 + x - 190) / 2, 960, "bold", 58, RED if u > .9 else BONE, align="c"); text(c, "驾驶座位置", 540, 360, "bold", 60, BONE, align="c")

def recorder(c, t, o):
    def bg(c): stage(c, "#1c2420", "#080c0a", AMBER, 760, 760, .35); table(c, 1240, "#3b2a1c", "#140d08"); vig(c)
    push(c, t); c.drawImage(plate("rec", bg), 0, 0); c.save(); c.translate(540, 790); c.rotate(-7); rrect(c, -170, -470, 340, 940, 60, fill("#1b2225")); rrect(c, -170, -470, 340, 940, 60, fill("#59686d", 1, stroke=6)); rrect(c, -136, -330, 272, 330, 16, fill("#cfe3b8")); text(c, "REC 01", -116, -276, "mono", 34, "#26331c"); text(c, f"00:{int(t)+7:02d}", 0, -190, "mono", 72, "#26331c", align="c")
    for i in range(17): h = 12 + 58 * abs(math.sin(t * 11 + i * 1.3) * math.sin(t * 5 + i * .7)); rrect(c, -116 + i * 14, -90 - h / 2, 8, h, 3, fill("#26331c"))
    circ(c, 0, 130, 76, fill("#2c373b")); c.drawPath(poly([(-22, 92), (-22, 168), (42, 130)]), fill("#f3a63b")); circ(c, 110, -400, 12, fill(RED, .5 + .5 * math.sin(t * 6))); [c.drawLine(-70, 300 + i * 26, 70, 300 + i * 26, fill("#0b0f11", 1, stroke=9)) for i in range(5)]; text(c, "去年 7月2日", 0, -24, "med", 26, "#26331c", align="c"); c.restore()

def box(c, t, o):
    def bg(c):
        stage(c, "#0f1a18", "#060a09", "#ffe9b8", 820, 700, .5); c.drawPath(svg("M 0 1100 C 200 1020 860 1010 1080 1090 L 1080 1920 L 0 1920 Z"), fill("#2a1d13")); r = random.Random(4); [circ(c, r.uniform(0, W), r.uniform(1060, 1400), r.uniform(5, 26), fill(r.choice(["#3b2a1c", "#1c130c"]))) for _ in range(90)]
        c.drawPath(svg("M 230 830 L 850 830 L 820 1170 L 260 1170 Z"), fill("#6f7f78")); c.drawPath(svg("M 230 830 L 850 830 L 846 876 L 234 876 Z"), fill("#a7b8ae")); [circ(c, r.uniform(260, 820), r.uniform(880, 1160), r.uniform(8, 34), fill("#8a4a26", .7)) for _ in range(26)]; c.drawPath(svg("M 270 830 L 810 830 L 770 760 L 310 760 Z"), fill("#15100c"))
        c.drawPath(svg("M 380 818 L 396 690 C 400 660 470 660 474 690 L 490 818 Z"), fill("#e0b55c")); [circ(c, 410 + (i % 4) * 18, 706 + (i // 4) * 24, 5, fill("#8a6420")) for i in range(16)]; c.save(); c.translate(660, 740); c.rotate(12); rrect(c, -44, -130, 88, 240, 20, fill("#1b2225")); rrect(c, -32, -104, 64, 80, 6, fill("#cfe3b8")); circ(c, 0, 20, 18, fill("#f3a63b")); c.restore(); rect(c, 240, 826, 600, 10, fill("#c9d8cf")); vig(c)
    push(c, t, .03); c.drawImage(plate("box", bg), 0, 0); glow(c, 430, 730, 200 + 20 * math.sin(t * 3), "#ffe2a0", .5)

def drawer(c, t, o):
    def bg(c): stage(c, "#17261f", "#070b09", AMBER, 500, 900, .35); rect(c, 0, 380, W, 60, fill("#6e4c2e")); rect(c, 0, 440, W, 1480, fill("#3a2716")); c.drawPath(poly([(90, 620), (990, 620), (1060, 1260), (20, 1260)]), fill("#0d0805")); rrect(c, 0, 1250, W, 230, 10, fill("#5d4028")); rrect(c, 440, 1340, 200, 36, 16, fill("#e9c06d")); vig(c, .7)
    push(c, t); c.drawImage(plate("drawer", bg), 0, 0)
    def paper(x, y, a, title, name, hl):
        c.save(); c.translate(x, y); c.rotate(a); c.drawRect(skia.Rect.MakeXYWH(-230, -290, 460, 580), fill("#000000", .5, blur=14)); rect(c, -230, -290, 460, 580, fill("#efe6d2")); rect(c, -230, -290, 460, 90, fill("#7a1f26")); text(c, title, 0, -228, "serif", 48, "#f4e3bf", align="c"); text(c, "被保险人", -190, -130, "med", 32, "#6b6150"); text(c, name, 0, -20, "serif", 92, RED if hl else "#221c14", align="c"); [rect(c, -190, 60 + i * 40, 380 - (i * 53) % 130, 12, fill("#b9ae97")) for i in range(5)]; c.restore()
    u = ease(t / .9); paper(660 + 130 * u, 940 + 20 * u, 7 + 5 * u, "人身保险单", "许　曼" if o.get("reveal") else "？", o.get("reveal")); paper(430 - 110 * u, 930 + 10 * u, -5 - 5 * u, "人身保险单", "林　晚", False)

def thermos(c, t, o):
    def bg(c): stage(c, "#0e1e24", "#050a0c", "#7fc9bf", 700, 800, .3); c.drawPath(svg("M 0 1180 C 300 1120 780 1120 1080 1180 L 1080 1920 L 0 1920 Z"), fill("#121c20")); vig(c)
    push(c, t); c.drawImage(plate("thermos", bg), 0, 0); c.save(); c.translate(330, 540); c.rotate(38); rrect(c, -110, -330, 220, 640, 34, fill("#35505a")); rrect(c, 40, -330, 60, 640, 26, fill("#ffffff", .10)); rect(c, -110, -330, 220, 26, fill("#c5dadf")); rrect(c, -90, -400, 180, 80, 14, fill("#c5dadf")); c.restore()
    h = ease(t / .5); c.drawPath(svg(f"M 566 250 C 640 300 676 500 676 {520+460*h:.0f} L 700 {520+460*h:.0f} C 704 480 660 270 580 226 Z"), fill("#b46a2a", .9)); c.drawPath(svg("M 540 960 L 850 960 L 816 1200 L 574 1200 Z"), fill("#c5dadf")); lv = min(1, t / 2.5); c.drawOval(skia.Rect.MakeLTRB(540, 926, 850, 996), fill("#e9f3f5")); c.drawOval(skia.Rect.MakeLTRB(556 + 14 * (1 - lv), 940 + 14 * (1 - lv), 834 - 14 * (1 - lv), 990), fill("#a9662a")); steam(c, t, 690, 930, .26)

def mirror(c, t, o):
    cl = (70, 560, 940, 380)
    def bg(c):
        stage(c, "#060c0f", "#04080a"); c.save(); c.clipRect(skia.Rect.MakeWH(W, 470)); rect(c, 0, 0, W, 470, fill("#10262e")); c.restore(); rect(c, 520, 420, 40, 150, fill("#0b1012")); rrect(c, 40, 530, 1000, 440, 120, fill("#12191c")); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(*cl), 96, 96), True); c.drawImage(backdrop("car"), 0, -200); c.restore(); rect(c, 0, 1180, W, 740, fill("#0a1013"))
    c.save(); push(c, t, .05, 540, 750); c.drawImage(plate("mirror", bg), 0, 0); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(*cl), 96, 96), True); op = t > .75; im = portrait("wan", "cold" if op else "sleep", key="#9cd8d0", amb="#2c4a50"); c.save(); c.translate(540, 760); c.scale(1.5, 1.5); c.translate(-540, -540); c.drawImage(im, 0, 0, SO); c.restore(); c.drawPath(svg("M 70 560 L 420 560 L 240 940 L 70 940 Z"), fill("#ffffff", .06)); c.restore(); rrect(c, 70, 560, 940, 380, 96, fill("#2c3a40", 1, stroke=8)); rain(60, a=.3, clip=(0, 0, W, 460))(c, t); vig(c, .7); c.restore()

INS = dict(tea=tea, plant=plant, finger=finger, cup_broken=cup_broken, shoes=shoes, phone_dark=phone_dark, bangle=bangle, hair=hair, ring=ring, old_phone=old_phone, rail=rail, seat=seat, recorder=recorder, box=box, drawer=drawer, thermos=thermos, mirror=mirror)
