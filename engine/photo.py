"""Photographic actors, locations and props (all generated, see studio/). Actors are cut-out photos with separate mouth and eyelid
layers per expression; they are lit per location here and moved with a small depth warp so a head turns instead of sliding."""
import functools, json, math, os
import numpy as np
from .gfx import *

P = f"{ROOT}/assets/photo"
LIN = skia.SamplingOptions(skia.FilterMode.kLinear)
FACE = 432            # chin-to-forehead height in frame pixels at zoom 1

@functools.lru_cache(None)
def meta(): return json.load(open(f"{P}/cast/cast.json"))
@functools.lru_cache(96)
def load(path): return skia.Image.open(f"{P}/{path}").makeRasterImage()
def has(path): return os.path.exists(f"{P}/{path}")
def expr(who, e): return e if e in meta()[who]["expr"] else "calm" if "calm" in meta()[who]["expr"] else meta()[who]["expr"][0]

GAIN = 1.30; LIFT = -.035          # studio photos are flat: open them up and deepen the blacks before the location light goes on
EXPO = skia.ColorFilters.Matrix([GAIN, 0, 0, 0, LIFT, 0, GAIN, 0, 0, LIFT, 0, 0, GAIN, 0, LIFT, 0, 0, 0, 1, 0])
def _light(c, M, key, amb, side, hard, police):
    """grade everything already drawn on c (atop only). side=-1: key light from the viewer's left"""
    w, h = M["size"]; fx, fy = M["face"]; r = M["fh"]; A = skia.BlendMode.kSrcATop
    ks, ss = mix(key, "#ffffff", .66), mix(amb, "#05090c", .05 + .30 * hard); mid = mix(ks, ss, .38)
    x0, x1 = (fx - 1.0 * r, fx + .95 * r) if side < 0 else (fx + 1.0 * r, fx - .95 * r)
    c.drawPaint(skia.Paint(Shader=lin(x0, fy - .1 * r, x1, fy + .1 * r, [(0, (ks, 1)), (.40, (ks, 1)), (.62, (mid, 1)), (1, (ss, 1))]), BlendMode=skia.BlendMode.kModulate))
    c.drawPaint(skia.Paint(Shader=lin(0, fy + .55 * r, 0, fy + 2.3 * r, [(0, ("#04090b", 0)), (1, ("#04090b", .62))]), BlendMode=A))          # fall off towards the chest
    c.drawPaint(skia.Paint(Shader=rad(fx + side * .55 * r, fy - .1 * r, 1.0 * r, [(0, (key, .16)), (1, (key, 0))]), BlendMode=A))
    if police: c.drawPaint(skia.Paint(Shader=lin(fx - r, 0, fx + r, 0, [(0, (RED, .42)), (.42, (RED, 0)), (.62, ("#2f6bff", 0)), (1, ("#2f6bff", .48))]), BlendMode=A))

@functools.lru_cache(48)
def rim(who, e, color, side):
    """soft edge light on the shadow side, taken from the cut-out itself"""
    M = meta()[who]; im = load(f"cast/{who}/{e}.webp"); w, h = M["size"]; k = .5
    def f(c):
        c.scale(k, k); c.drawImage(im, 0, 0, LIN, skia.Paint(ColorFilter=skia.ColorFilters.Blend(col(color), skia.BlendMode.kSrcIn)))
        c.drawImage(im, 7 * side, 5, LIN, skia.Paint(BlendMode=skia.BlendMode.kDstOut, ImageFilter=skia.ImageFilters.Blur(2.5, 2.5)))
    return layer(f, int(w * k), int(h * k))

@functools.lru_cache(12)
def lit(who, e, key, amb, side, hard, police):
    """(base, {mouth and lid layers}) graded for the location"""
    M = meta()[who]; w, h = M["size"]; out = {}
    def f(c): c.drawImage(load(f"cast/{who}/{e}.webp"), 0, 0, LIN, skia.Paint(ColorFilter=EXPO)); _light(c, M, key, amb, side, hard, police); c.save(); c.scale(2, 2); c.drawImage(rim(who, e, mix(amb, "#e2f6ff", .6), side), 0, 0, LIN, skia.Paint(Alphaf=.17, BlendMode=skia.BlendMode.kScreen)); c.restore()
    base = layer(f, w, h)
    for k, (x, y, pw, ph) in M["patch"].get(e, {}).items():
        def g(c, k=k, x=x, y=y): c.translate(-x, -y); c.drawImage(load(f"cast/{who}/{e}_{k}.webp"), x, y, LIN, skia.Paint(ColorFilter=EXPO)); _light(c, M, key, amb, side, hard, police)
        out[k] = (layer(g, pw, ph), x, y)
    return base, out

GX, GY = 14, 20
@functools.lru_cache(16)
def _edges(who):
    """does the body run out of the photo on the left / right, and how far is that from the face, in figure units"""
    M = meta()[who]; w, h = M["size"]; al = load(f"cast/{who}/{M['expr'][0]}.webp").toarray()[..., 3][int(h * .75):]; k = FACE / M["fh"]
    return (al[:, :3].mean() > 40, M["face"][0] * k), (al[:, -3:].mean() > 40, (w - M["face"][0]) * k)
def closer(who):
    """how much tighter to frame someone's widest shot when their photo ends at the shoulders"""
    m = min([e for lo, e in _edges(who) if lo] or [999]); return min(1.17, max(1., 600 / m))

@functools.lru_cache(16)
def _mesh(who):
    M = meta()[who]; w, h = M["size"]; fx, fy = M["face"]; r = M["fh"]; X, Y = np.meshgrid(np.linspace(0, w, GX + 1), np.linspace(0, h, GY + 1)); dx, dy = (X - fx) / (.62 * r), (Y - fy) / (.80 * r); q = dx * dx + dy * dy
    head = np.exp(-(q ** 1.6) * .42); nose = np.exp(-(((X - fx) / (.20 * r)) ** 2 + ((Y - fy - .06 * r) / (.30 * r)) ** 2)); above = 1 / (1 + np.exp((Y - (fy + .62 * r)) / (.13 * r)))          # above = 1 on the head, 0 on the torso
    # the photo has to reach the bottom of the frame, and the sides if the shoulders run out of the picture: ease the torso outwards
    k = FACE / r; Z = closer(who); yc = fy + 1.15 * r; need = 1260 / (k * Z); have = h - fy
    if have < need: g = (need - (yc - fy)) / (h - yc) - 1; v = np.clip((Y - yc) / (h - yc), 0, 1); PY = Y + (h - yc) * g * v ** 1.35
    else: PY = Y.copy()
    PX = X.copy(); side = 625 / (k * Z); body = np.clip((Y - (fy + .62 * r)) / (.45 * r), 0, 1)
    for (lo, _), sg, ext in zip(_edges(who), (-1, 1), (fx, w - fx)):
        if lo and ext < side: q_ = np.clip((sg * (X - fx) - .45 * r) / (ext - .45 * r), 0, 1); PX = PX + sg * (side - ext) * q_ ** 1.3 * body
    I = []
    for j in range(GY):
        for i in range(GX): a = j * (GX + 1) + i; b = a + GX + 1; I += [a, a + 1, b, a + 1, b + 1, b]
    return X, Y, PX, PY, head, nose, above, I

def figure(c, who, e, mouth=0.0, blink=0.0, glare=0.0, t=0.0, yaw=0.0, nod=0.0, tilt=0.0, breath=0.0, key=AMBER, amb="#4b7480", side=-1, hard=.62, police=0, tears=None):
    """draw with the face centre at the origin. mouth 0..4 (3 = wide open, 4 = rounded), blink 0..1, yaw/nod/tilt about -1..1"""
    e = expr(who, e); M = meta()[who]; w, h = M["size"]; fx, fy = M["face"]; r = M["fh"]; base, L = lit(who, e, key, amb, side, round(hard, 2), police)
    s = surf(w, h); q = s.getCanvas(); q.drawImage(base, 0, 0)
    def put(k, a):
        if k in L and a > .01: im, x, y = L[k]; q.drawImage(im, x, y, LIN, skia.Paint(Alphaf=min(1, a)))
    if mouth > .02:
        lo, hi = int(math.floor(mouth)), int(math.ceil(mouth)); f = mouth - lo
        if lo > 0: put(f"m{lo}", 1)
        if hi > lo: put(f"m{hi}", f)
    if blink > .02: put("b1", min(1, blink * 2)); put("b2", max(0, blink * 2 - 1))
    if e == "cry" or tears: _tears(q, M, t)
    if glare > .01 and "lens" in M: _glare(q, M, glare, key)
    k = FACE / r; X, Y, PX, PY, head, nose, above, I = _mesh(who); a = math.radians(1.3 * tilt); px, py = fx, fy + .75 * r
    x = PX + r * (.020 * yaw * head + .016 * yaw * nose); y = PY + r * (.013 * nod * head + .010 * nod * nose) - r * .006 * breath * (1 - above)
    rx, ry = x - px, y - py; x, y = x + above * (rx * (math.cos(a) - 1) - ry * math.sin(a)), y + above * (rx * math.sin(a) + ry * (math.cos(a) - 1))
    pos = [skia.Point(float((u - fx) * k), float((v - fy) * k)) for u, v in zip(x.ravel(), y.ravel())]; tex = [skia.Point(float(u), float(v)) for u, v in zip(X.ravel(), Y.ravel())]
    v = skia.Vertices(skia.Vertices.VertexMode.kTriangles_VertexMode, pos, tex, None, I)
    c.drawVertices(v, skia.Paint(Shader=s.makeImageSnapshot().makeShader(skia.TileMode.kDecal, skia.TileMode.kDecal, LIN), AntiAlias=True))

def _tears(c, M, t):
    """wet lower lids and one slow tear at a time"""
    r = M["fh"]
    for i, (x, y) in enumerate(M["under"]):
        s = -1 if i == 0 else 1; c.drawPath(svg(f"M {x-.055*r} {y-.006*r} Q {x} {y+.012*r} {x+.055*r} {y-.006*r}"), fill("#ffffff", .30, stroke=.007 * r, blur=1.8))
        u = (t * .30 + .52 * i) % 1.6; n = 9; L = .27 * r * min(1, u); pts = [(x + s * r * (.030 * math.sin(k / n * 2.4) + .004 * math.sin(k * 1.9)), y + .012 * r + L * k / n) for k in range(n + 1)]
        if L > 4: c.drawPath(smooth(pts, close=False), fill("#ffffff", .10, stroke=.020 * r, blur=3.5)); c.drawPath(smooth(pts, close=False), fill("#ffffff", .15, stroke=.006 * r, blur=1.6))
        if u < 1: xx, yy = pts[-1]; c.drawOval(skia.Rect.MakeLTRB(xx - .008 * r, yy - .013 * r, xx + .008 * r, yy + .010 * r), fill("#ffffff", .22, blur=1.5)); circ(c, xx - .002 * r, yy - .003 * r, .0028 * r, fill("#ffffff", .85, blur=.6))

def _glare(c, M, a, key):
    """light flashing off his glasses, hiding the eyes: a bright pane with a window-shaped streak, inside the real frames"""
    for (x, y, w, h, rot) in M["lens"]:
        c.save(); c.translate(x, y); c.rotate(rot); R = skia.RRect(); R.setRectRadii(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), [skia.Point(h * .16, h * .14)] * 2 + [skia.Point(w * .40, h * .62)] * 2); c.clipRRect(R, True)
        c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(1.6, 1.6), Alphaf=a))
        c.drawPaint(skia.Paint(Shader=lin(-w * .4, -h / 2, w * .4, h / 2, [(0, ("#dfecef", .74)), (.38, ("#b4ccd3", .52)), (.72, ("#7f9fa9", .24)), (1, ("#6c8c96", .08))])))
        for u, v, k in ((-.56, -.20, .34), (-.04, .04, .18)): c.drawPath(poly([(w * (u + .18), -h / 2), (w * (v + .18), -h / 2), (w * (v - .12), h / 2), (w * (u - .12), h / 2)]), fill("#ffffff", k, blur=9))
        c.restore(); c.restore()

@functools.lru_cache(64)
def headshot(who, px, bg):
    """square head crop for avatars and contact photos"""
    def f(c): c.drawPaint(fill(bg)); c.translate(px / 2, px * .50); k = px / 640; c.scale(k, k); figure(c, who, "calm", key="#fff0dc", amb="#b8c4c4", hard=.2)
    return layer(f, px, px)

# ------------------------------------------------------------------ plates
@functools.lru_cache(24)
def plate(path, w=W, h=H, fx=.5, fy=.5):
    """a photo scaled to fill w x h"""
    im = load(path); k = max(w / im.width(), h / im.height()); return layer(lambda c: (c.translate((w - im.width() * k) * fx, (h - im.height() * k) * fy), c.scale(k, k), c.drawImage(im, 0, 0, skia.SamplingOptions(skia.CubicResampler.CatmullRom()))), w, h)

@functools.lru_cache(8)
def _grain(i):
    r = np.random.default_rng(40 + i); g = r.normal(0, 1, (960, 540)).astype(np.float32); g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1)) / 1.73; v = np.clip(128 + 17 * g, 0, 255).astype(np.uint8); a = np.dstack([v, v, v, np.full_like(v, 255)]).copy(); return skia.Image.fromarray(a).makeRasterImage()
def grain(c, fr, a=.17):
    """film grain ties the actor, the plate and the overlays together"""
    c.save(); c.scale(2, 2); c.drawImage(_grain((fr // 2) % 8), 0, 0, LIN, skia.Paint(Alphaf=a, BlendMode=skia.BlendMode.kOverlay)); c.restore()
