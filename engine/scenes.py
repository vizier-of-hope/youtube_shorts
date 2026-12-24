"""Locations. Every staged shot is a generated photo (assets/photo) with a slow camera move, weather and light on top."""
import random, functools
from .gfx import *
from .photo import plate, load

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

# ---- weather and light over the photos ------------------------------------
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

def dust(seed=2, n=26, color="#ffe3b0", area=(0, 200, W, 1100)):
    r = random.Random(seed); D = [(area[0] + r.uniform(0, area[2]), area[1] + r.uniform(0, area[3]), r.uniform(1.5, 3.6), r.uniform(0, 6)) for _ in range(n)]
    def f(c, t):
        for x, y, s, ph in D: circ(c, x + 26 * math.sin(t * .4 + ph), y - (t * 14 + ph * 20) % 90, s, fill(color, .28 + .2 * math.sin(t + ph)))
    return f

def vig(c, a=.75): c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, 800), 1300, [col("#03080a", 0), col("#03080a", a * .35), col("#03080a", a)], [.35, .7, 1.0])))
def floorfade(c, y=1240): rect(c, 0, y, W, H - y, skia.Paint(Shader=lin(0, y, 0, H, [(0, ("#040a0c", 0)), (1, ("#040a0c", .9))])))

# ---- the door of 1802 ----------------------------------------------------
# One door photo, one scale: the height clue has to be true on screen. Feet at FLOOR, 795 px = 175 cm.
FLOOR, CM = 1262, 795 / 175
WRIST = (457, 946)                 # where her bracelet is, for the zoom
GRAY = skia.ColorFilters.Matrix([.24, .55, .12, 0, -.02, .28, .62, .14, 0, .01, .25, .56, .13, 0, .0, 0, 0, 0, 1, 0])

def standing(c, who, cm, x=540, color=True):
    """full-length cut-out figure at true height, with a contact shadow"""
    im = load(f"figures/{who}.webp"); k = cm * CM / im.height(); w = im.width() * k; c.drawOval(skia.Rect.MakeLTRB(x - w * .62, FLOOR - 26, x + w * .62, FLOOR + 22), fill("#000000", .6, blur=16)); c.drawOval(skia.Rect.MakeLTRB(x - w * .26, FLOOR - 16, x + w * .26, FLOOR + 8), fill("#000000", .75, blur=6)); p = skia.Paint(ColorFilter=GRAY if not color else skia.ColorFilters.Matrix([.70, 0, 0, 0, 0, 0, .78, 0, 0, 0, 0, 0, .70, 0, 0, 0, 0, 0, 1, 0]))
    c.save(); c.translate(x - w / 2, FLOOR - cm * CM); c.scale(k, k); c.drawImage(im, 0, 0, SO, p); c.restore()
    if who == "gown":          # Xu Man's silver bangle, half under the cuff: a dark edge, the metal, one hot glint
        bx, by = WRIST; c.save(); c.translate(bx, by); c.rotate(-24); R = skia.Rect.MakeLTRB(-14.5, -5, 14.5, 5.5)
        for col, wd, a0, sw in (("#1d2622", 4.6, -8, 196), ("#aebbb4", 2.8, -6, 192), ("#ffffff", 1.6, 95, 60)): c.drawArc(R, a0, sw, False, fill(col, 1, stroke=wd))
        glow(c, -6, 5, 16, "#ffffff", .55); c.restore()

def doorway(c, who, color=True):
    """flat 1802's front door. The threshold sits a step behind FLOOR; the floor below it is stretched to reach the bottom of the frame"""
    im = plate("places/door.jpg", 1080, 1890); sill, top = 1365, FLOOR - 52 - 1365; p = skia.Paint(ColorFilter=skia.ColorFilters.Matrix([.60, 0, 0, 0, 0, 0, .67, 0, 0, 0, 0, 0, .64, 0, 0, 0, 0, 0, 1, 0]) if color else GRAY)
    c.drawPaint(fill("#0a1210")); [c.drawImageRect(im, skia.Rect.MakeLTRB(0, a, 1080, b), skia.Rect.MakeLTRB(-36, y0, 1080, y1), SO, p) for a, b, y0, y1 in ((-top, sill, 0, sill + top), (sill, 1890, sill + top, 1920))]          # the door is off-centre in the photo; -36 centres it
    c.save(); c.translate(540, 480); rrect(c, -78, -36, 156, 74, 8, fill("#000000", .55, blur=7)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-78, -38, 156, 74), 8, 8), skia.Paint(Shader=lin(-78, -38, 78, 36, [(0, "#d9bd7c" if color else "#c9d2cb"), (.5, "#9a7c3f" if color else "#8f9a93"), (1, "#c7a55f" if color else "#b4beb7")]), AntiAlias=True)); text(c, "1802", 0, 19, "bold", 52, "#20180a", align="c"); c.restore()
    if color: c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(540, 760), 1150, [skia.Color4f(0, 0, 0, 0), skia.Color4f(.01, .03, .03, .30), skia.Color4f(.01, .03, .03, .88)], [.25, .55, 1.0])))
    if who: standing(c, who, 163 if who == "olive" else 175, color=color)

# ---- shots ---------------------------------------------------------------
# where the camera pushes in, and how far: (x, y, zoom from, zoom to)
FOCUS = dict(clinic_two=(960, 1000, 1.03, 1.16), police_two=(720, 1880, 1.16, 1.27), bedroom_past=(860, 700, 1.03, 1.12), living_hypno=(420, 900, 1.03, 1.12), reservoir_police=(480, 620, 1.03, 1.14), corridor_man=(540, 560, 1.03, 1.18), yard_girl=(600, 1150, 1.03, 1.14))
WARM = ("kitchen", "livingday", "rooftop")

@functools.lru_cache(20)
def scene(name, fig=None, day=False, warm=False, dark=False):
    fig = None if fig in (None, "none") else fig; key = f"{name}_{fig}" if fig else {"skyline": "dawn"}.get(name, name) + ("day" if name == "living" and day else "")
    im = layer(lambda c: doorway(c, "olive")) if fig == "woman_short" else plate(f"scenes/{key}.jpg" if fig else f"places/{key}.jpg"); fx, fy, z0, z1 = FOCUS.get(key, (540, 800, 1.03, 1.13))
    def f(c):
        c.drawImage(im, 0, 0)
        if dark: c.drawPaint(skia.Paint(Color=col("#5b7484"), BlendMode=skia.BlendMode.kModulate))
        floorfade(c, 1240); vig(c, .55)
    top = []
    if name == "reservoir": top.append(rain(150, a=.32))
    if name == "car": top.append(drops((0, 0, W, 1000), n=70))
    if name in ("study", "kitchen", "yard") or (name == "living" and day): top.append(dust())
    if fig == "police": top.append(lambda c, t: c.drawPaint(fill(RED if math.sin(t * 8) > 0 else "#2f6bff", .11)))
    if name == "corridor": top.append(lambda c, t: c.drawPaint(fill("#000000", .22 * (math.sin(t * 31) > .93 or math.sin(t * 7.3 + 1) > .985))))          # a failing tube light
    return Scene([(layer(f), 1)], (), (fx, fy), top, z=(z0, z1))

@functools.lru_cache(16)
def backdrop(name):
    """the location far out of focus, behind an actor"""
    im = plate(f"places/{name}.jpg"); z = layer(lambda c: (c.translate(540, 800), c.scale(1.12, 1.12), c.translate(-540, -800), c.drawImage(im, 0, 0, SO)))
    b = blurred(z, 15); d = .20 if name in ("kitchen", "clinic", "dawn", "livingday") else .10
    return layer(lambda c: (c.drawImage(b, 0, 0), c.drawPaint(fill("#061014", d)), vig(c, .7)))
