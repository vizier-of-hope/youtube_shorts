"""Skia helpers: colours, SVG paths, text, light."""
import os, math, functools, re
import numpy as np, skia
W, H = 1080, 1920
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")

# palette ---------------------------------------------------------------
INK, DEEP, TEAL, FOG = "#0a1214", "#102024", "#1d3a40", "#7f9a9b"
AMBER, BONE, RED, MOON = "#f3a63b", "#f1e8d9", "#e0452c", "#9cc4cc"

def col(h, a=1.0):
    if isinstance(h, int): return h
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return skia.ColorSetARGB(int(max(0, min(1, a)) * 255), r, g, b)

def mix(a, b, t):
    A, B = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{int(round(int(A[i:i+2],16)*(1-t)+int(B[i:i+2],16)*t)):02x}" for i in (0, 2, 4))

BL = dict(screen=skia.BlendMode.kScreen, mul=skia.BlendMode.kMultiply, plus=skia.BlendMode.kPlus, over=skia.BlendMode.kSrcOver,
          atop=skia.BlendMode.kSrcATop, out=skia.BlendMode.kDstOut, inn=skia.BlendMode.kDstIn, soft=skia.BlendMode.kSoftLight, overlay=skia.BlendMode.kOverlay)

def fill(c, a=1.0, blur=0, blend="over", shader=None, stroke=0, cap=True):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend != "over": p.setBlendMode(BL[blend])
    if shader: p.setShader(shader)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def lin(x0, y0, x1, y1, stops):
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], [col(*(s[1] if isinstance(s[1], tuple) else (s[1],))) for s in stops], [s[0] for s in stops])

def rad(x, y, r, stops):
    return skia.GradientShader.MakeRadial(skia.Point(x, y), r, [col(*(s[1] if isinstance(s[1], tuple) else (s[1],))) for s in stops], [s[0] for s in stops])

@functools.lru_cache(4096)
def svg(d):
    p = skia.Path(); cx = cy = sx = sy = 0; cmd = None
    tk = re.findall(r"[MLCQZz]|-?\d*\.?\d+", d); i = 0
    def n(k):
        nonlocal i
        v = [float(t) for t in tk[i:i + k]]; i += k; return v
    while i < len(tk):
        if tk[i].isalpha(): cmd = tk[i]; i += 1
        if cmd in "Zz": p.close(); continue
        if cmd == "M": p.moveTo(*n(2)); cmd = "L"
        elif cmd == "L": p.lineTo(*n(2))
        elif cmd == "C": p.cubicTo(*n(6))
        elif cmd == "Q": p.quadTo(*n(4))
    return p

def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p

def smooth(pts, close=True, t=0.5):
    """Catmull-Rom through points"""
    p = skia.Path(); n = len(pts); p.moveTo(*pts[0])
    for i in range(n if close else n - 1):
        g = lambda k: pts[k % n] if close else pts[max(0, min(n - 1, k))]
        a, b, c_, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(b[0] + (c_[0] - a[0]) * t / 3 * 1.0, b[1] + (c_[1] - a[1]) * t / 3, c_[0] - (d[0] - b[0]) * t / 3, c_[1] - (d[1] - b[1]) * t / 3, *c_)
    if close: p.close()
    return p

def rect(c, x, y, w, h, p): c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
def rrect(c, x, y, w, h, r, p): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)
def circ(c, x, y, r, p): c.drawCircle(x, y, r, p)
def glow(c, x, y, r, color, a=.6, blend="screen"):
    c.drawCircle(x, y, r, fill(color, 1, blend=blend, shader=rad(x, y, r, [(0, (color, a)), (.35, (color, a * .42)), (1, (color, 0))])))

# text --------------------------------------------------------------------
FF = dict(light="NotoSansSC_300Light", reg="NotoSansSC_400Regular", med="NotoSansSC_500Medium", bold="NotoSansSC_700Bold", black="NotoSansSC_900Black",
          serif="NotoSerifSC_900Black", serifm="NotoSerifSC_600SemiBold", brush="MaShanZheng_400Regular", mono="JetBrainsMono_500Medium")
@functools.lru_cache(None)
def _tf(f): return skia.Typeface.MakeFromFile(f"{FONTS}/{FF[f]}.ttf")
@functools.lru_cache(None)
def font(f, s):
    ft = skia.Font(_tf(f), s); ft.setSubpixel(True); ft.setEdging(skia.Font.Edging.kAntiAlias); return ft

def tw(s, f, size, track=0): return font(f, size).measureText(s) + track * max(0, len(s) - 1)

def text(c, s, x, y, f="med", size=48, color=BONE, a=1.0, align="l", track=0, paint=None):
    ft = font(f, size); p = paint or fill(color, a)
    if align != "l":
        w = tw(s, f, size, track); x -= w / 2 if align == "c" else w
    if not track: c.drawString(s, x, y, ft, p); return
    for ch in s: c.drawString(ch, x, y, ft, p); x += ft.measureText(ch) + track

def wrap(s, f, size, maxw):
    out = []
    for para in s.split("\n"):
        cur = ""
        for tok in re.findall(r"[A-Za-z0-9:.%'@_-]+|.", para):
            if tw(cur + tok, f, size) > maxw and cur and tok not in "，。！？、：；…”》）":
                out.append(cur); cur = tok
            else: cur += tok
        out.append(cur)
    return out

# offscreen ----------------------------------------------------------------
def surf(w=W, h=H): return skia.Surface(int(w), int(h))
def layer(fn, w=W, h=H):
    s = surf(w, h); fn(s.getCanvas()); return s.makeImageSnapshot()
def blurred(img, sigma, scale=.25):
    """cheap wide blur via downsample"""
    w, h = img.width(), img.height(); s = surf(w * scale, h * scale); cc = s.getCanvas()
    cc.scale(scale, scale); cc.drawImage(img, 0, 0, SO, skia.Paint(ImageFilter=skia.ImageFilters.Blur(sigma, sigma, skia.TileMode.kClamp)))
    im = s.makeImageSnapshot(); s2 = surf(w, h); c2 = s2.getCanvas()
    c2.drawImageRect(im, skia.Rect.MakeWH(w, h), SO, skia.Paint()); return s2.makeImageSnapshot()
SO = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def png(img, path, scale=1):
    if scale != 1:
        s = surf(img.width() * scale, img.height() * scale); s.getCanvas().drawImageRect(img, skia.Rect.MakeWH(s.width(), s.height()), SO, skia.Paint()); img = s.makeImageSnapshot()
    img.save(path, skia.kPNG)

ease = lambda t: 0 if t <= 0 else 1 if t >= 1 else 1 - (1 - t) ** 3
eio = lambda t: 0 if t <= 0 else 1 if t >= 1 else (4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2)
def back(t):
    if t <= 0: return 0
    if t >= 1: return 1
    s = 1.4; t -= 1; return t * t * ((s + 1) * t + s) + 1
