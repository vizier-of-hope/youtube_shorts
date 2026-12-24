"""Places and staged shots of 末班车守则: photos with a camera move, the sway of a moving train, tunnel lamps sweeping past, failing tubes."""
import functools, math, os, random
from engine import photo
from engine.gfx import *
from engine.scenes import Scene, vig, floorfade, dust, rain, SOF
HERE = os.path.dirname(os.path.abspath(__file__)); photo.P = f"{HERE}/assets"          # this series has its own cast, places and props
from engine.photo import plate, load

LIGHT = {  # portrait lighting per location: key colour, ambient colour, side of key, shadow hardness
 "train": ("#d6ecec", "#3f6470", -1, .52), "traindark": ("#e0563c", "#1c2c36", 1, .78), "car4": ("#a9cfd6", "#1f3640", 1, .76), "cab": ("#8fd0dc", "#20333f", -1, .72),
 "platform": ("#ffd9a0", "#4c6a72", 1, .45), "platformday": ("#ffd2ad", "#7d8aa0", -1, .32), "hospital": ("#ffe3b8", "#8fa7a0", 1, .34)}
BACK = dict(traindark="traindark", platformday="platformday")
MOVING = {"train", "traindark", "car4", "cab", "seven", "group", "empty", "surround", "yu_stand", "run", "handle", "qin_walk", "tao_live", "gu_smash", "whisper", "bei_tied", "untie", "yu_enter", "yu_dark", "yu_knock", "door4", "door4_open", "door4_shut",
          "qing_cake", "gu_drunk", "group_past", "gu_shove", "red_fall", "shen_kneel", "red_eyes", "qin_floor", "shen_cab", "handle_line", "light_gap", "dark"}
ALIAS = dict(tunnel="places/headlight", tunnel_go="places/tunnel_go", door4="places/door4", door4_open="places/door4_open", door4_shut="places/door4", dark="places/traindark", car4="places/car4", cab="places/cab", ghost="places/ghost", depot="places/depot", police_room="places/police_room",
             headlight="places/headlight", stopped="places/stopped", clinic_road="places/clinic_road", hospital_window="places/hospital_window", **{"pass": "places/pass"})
FOCUS = {}          # where the camera pushes in, and how far: name -> (x, y, zoom from, zoom to). Filled in at the end
PASTGRADE = skia.ColorFilters.Matrix([.86, .16, .05, 0, .030, .10, .80, .06, 0, .012, .06, .16, .62, 0, -.004, 0, 0, 0, 1, 0])          # three years ago: warm, a little faded

DIM = dict(dark="#23282e", traindark="#4a4f58", car4="#99a3a8", door4="#a9b2b6", door4_open="#a9b2b6", door4_shut="#8d979c")          # how much light is left in the photo

def sway(t, a=1.0):
    """(dx, dy, degrees) of a car on rails, with a kick at each joint"""
    k = (t % 1.45); j = math.exp(-k * 9) * math.sin(k * 46) + .7 * math.exp(-max(0, k - .15) * 9) * math.sin(max(0, k - .15) * 46)
    return a * (3.2 * math.sin(t * 1.7) + 1.6 * math.sin(t * 3.1 + 1)), a * (1.4 * math.sin(t * 2.3) + 4.2 * j), a * .10 * math.sin(t * 1.1)
def lamps(c, t, a=.13, period=1.9, color="#cfe9ea"):
    """a tunnel lamp slides past the windows"""
    u = (t % period) / period
    if u < .42: x = -500 + 2100 * u / .42; c.drawPaint(skia.Paint(Shader=lin(x - 330, 0, x + 330, 160, [(0, (color, 0)), (.5, (color, a)), (1, (color, 0))]), BlendMode=skia.BlendMode.kScreen))
def flicker(t, seed=0): return .55 * (math.sin(t * 31 + seed) > .93) + .35 * (math.sin(t * 7.3 + 1 + seed) > .965)

@functools.lru_cache(24)
def scene(name, go=0, past=0):
    key = "tunnel_go" if name == "tunnel" and go else name; im = plate(f"{ALIAS.get(key, 'scenes/' + key)}.jpg"); fx, fy, z0, z1 = FOCUS.get(key, (540, 800, 1.05, 1.15)); black = name == "dark"
    def f(c):
        c.drawImage(im, 0, 0, SOF, skia.Paint(ColorFilter=PASTGRADE) if past else None)
        if name in DIM: c.drawPaint(skia.Paint(Color=col(DIM[name]), BlendMode=skia.BlendMode.kModulate))
        floorfade(c, 1240); vig(c, .55)
    top = []
    if name in MOVING and not black: top.append(lambda c, t: lamps(c, t, .10 if past else .13, color="#ffe2b4" if past else "#cfe9ea"))
    if name in ("car4", "door4", "door4_open", "door4_shut", "ghost", "yu_enter", "red_platform", "shen_ghost"): top.append(lambda c, t: c.drawPaint(fill("#000000", flicker(t))) if flicker(t) else None)
    if black: top.append(lambda c, t: glow(c, 540, 520, 620, RED, .10 + .05 * math.sin(t * 5)))
    if name == "tunnel" and go or name == "pass": top.append(lambda c, t: lamps(c, t, .30, .55, "#fff0cf"))
    if name in ("bei_carry", "bei_deliver"): top.append(rain(130, a=.28))
    if name in ("sisters", "booth", "hospital_window", "hospital_bed", "clinic_road"): top.append(dust())
    if name == "headlight": top.append(lambda c, t: [glow(c, 548 + d, 950, 60 + 95 * t, "#fff4d8", min(.95, .55 + .12 * t)) for d in (-34 - 9 * t, 34 + 9 * t)] + [glow(c, 548, 950, 420 + 260 * t, "#ffe9c0", min(.55, .16 + .10 * t))])          # the works train coming closer
    if name == "stopped": top.append(lambda c, t: glow(c, 540, 820, 620 + 24 * math.sin(t * 2), "#fff0d0", .22))
    if name == "police_shen": top.append(lambda c, t: c.drawPaint(fill(RED if math.sin(t * 8) > 0 else "#2f6bff", .10)))
    return Scene([(layer(f), 1)], (), (fx, fy), top, z=(z0, z1))

@functools.lru_cache(16)
def backdrop(name, past=0):
    """the location far out of focus, behind an actor"""
    im = plate(f"places/{name}.jpg"); z = layer(lambda c: (c.translate(540, 800), c.scale(1.14, 1.14), c.translate(-540, -800), c.drawImage(im, 0, 0, SO, skia.Paint(ColorFilter=PASTGRADE) if past else skia.Paint())))
    b = blurred(z, 14); d = .22 if name in ("hospital", "platformday") else .12
    return layer(lambda c: (c.drawImage(b, 0, 0), c.drawPaint(skia.Paint(Color=col(DIM.get(name, "#ffffff")), BlendMode=skia.BlendMode.kModulate)), c.drawPaint(fill("#061014", d)), vig(c, .7)))
