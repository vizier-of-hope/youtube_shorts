"""Original score and sound effects, synthesized from scratch, plus the mixer. 48 kHz stereo."""
import os, functools
import numpy as np
from scipy.ndimage import minimum_filter1d
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t_ = lambda d: np.arange(int(d * SR)) / SR
rng = lambda s=0: np.random.default_rng(s)
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, x)
def env(n, a=.005, d=.3): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def nz(d, s=0): return rng(s).standard_normal(int(d * SR))
def add(buf, x, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf) or i < 0: return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x * g
@functools.lru_cache(8)
def ir(d=2.4, dk=.6, seed=1, lo=200, hi=5200): n = nz(d, seed) * np.exp(-t_(d) / dk); n = bp(bp(n, lo), None, hi); return n / np.sqrt(np.sum(n ** 2))
def verb(x, wet=.3, **k): y = fftconvolve(x, ir(**k))[: len(x)]; return x * (1 - wet) + y * wet * 1.6

def limit(x, top, ms=36):
    """Turn loud moments down smoothly. Clipping the waveform instead would add a buzz to everything playing at that moment."""
    pk = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); n = int(ms * SR / 1000) // 2 * 2 + 1; w = np.hanning(n + 2)[1:-1]; g = minimum_filter1d(np.minimum(1, top / np.maximum(pk, 1e-9)), n)
    g = np.clip(fftconvolve(np.pad(g, n // 2, mode="edge"), w / w.sum(), "valid"), 0, 1); return x * (g[:, None] if x.ndim == 2 else g)

# ------------------------------------------------------------- effects
def _ding():
    x = np.zeros(int(1.5 * SR))
    for f, at, g in ((1318.5, 0, 1), (1975.5, .085, .85)):
        t = t_(1.4); n = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for k, a, d in ((1, 1, .32), (2.01, .35, .16), (3.9, .14, .07))); add(x, n * np.minimum(1, t / .002), at, g)
    return verb(x, .25) * .30
def _hit():
    t = t_(2.2); f = 34 + 70 * np.exp(-t / .07); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .55); n = bp(nz(2.2, 3), None, 900) * np.exp(-t / .06) * .8
    m = sum(np.sin(2 * np.pi * f0 * t + i) * np.exp(-t / .9) for i, f0 in enumerate((97, 131.4, 183.7, 247.1))) * .10; return np.tanh(verb(s * 1.2 + n + m, .28, dk=.9) * 1.5) * .62
def _boom():
    t = t_(3.0); f = 40 + 26 * np.exp(-t / .2); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .9) * np.minimum(1, t / .006); return np.tanh(verb(s * 1.3 + bp(nz(3.0, 5), None, 260) * np.exp(-t / .35) * .7, .35, dk=1.1) * 1.3) * .52
def _tick():
    x = np.zeros(int(.35 * SR)); t = t_(.06); add(x, (np.sin(2 * np.pi * 2300 * t) * .6 + bp(nz(.06, 2), 1800) * .5) * np.exp(-t / .008), 0); add(x, np.sin(2 * np.pi * 900 * t) * np.exp(-t / .014) * .4, .001); return verb(x, .22) * .55
def _glass():
    r = rng(8); x = np.zeros(int(1.8 * SR)); add(x, bp(nz(.12, 1), 1500) * np.exp(-t_(.12) / .02), 0, 1.3)
    for _ in range(46): f = r.uniform(2200, 9500); d = r.uniform(.03, .22); t = t_(.5); add(x, np.sin(2 * np.pi * f * t) * np.exp(-t / d), abs(r.normal(0, .16)), r.uniform(.05, .3))
    for _ in range(14): f = r.uniform(3000, 8000); t = t_(.2); add(x, np.sin(2 * np.pi * f * t) * np.exp(-t / .03), r.uniform(.3, 1.2), r.uniform(.03, .14))
    return verb(x, .18) * .42
def _pour(): t = t_(1.8); n = bp(nz(1.8, 4), 500, 2600); m = .6 + .4 * np.sin(2 * np.pi * (9 + 3 * np.sin(t * 5)) * t); return n * m * np.minimum(1, t / .15) * np.minimum(1, (1.8 - t) / .4) * .20
def _door():
    x = np.zeros(int(1.6 * SR)); t = t_(.8); f = 210 + 60 * np.sin(t * 7) + 90 * t; ph = 2 * np.pi * np.cumsum(f) / SR; s = (np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * (.6 + .4 * np.sin(2 * np.pi * 11 * t)); add(x, s * np.sin(np.pi * t / .8) ** 2, .12, .05); add(x, bp(nz(.05, 1), 900) * np.exp(-t_(.05) / .008), 0, .8); t = t_(.4); add(x, np.sin(2 * np.pi * 85 * t) * np.exp(-t / .07), .92, .9); add(x, bp(nz(.1, 6), 300, 2500) * np.exp(-t_(.1) / .02), .92, .7); return verb(x, .3) * .5
def _heart():
    x = np.zeros(int(3.4 * SR))
    for i in range(4):
        for o, g in ((0, 1), (.17, .7)): t = t_(.3); add(x, np.sin(2 * np.pi * (52 + 24 * np.exp(-t / .03)) * t) * np.exp(-t / .075) * np.minimum(1, t / .008), i * .82 + o, g)
    return bp(x, None, 260) * 1.0
def _steps():
    x = np.zeros(int(2.8 * SR))
    for i in range(5): t = t_(.22); add(x, np.sin(2 * np.pi * 95 * t) * np.exp(-t / .035) + bp(nz(.22, i), 250, 1900) * np.exp(-t / .03) * .5, i * .52, .55 + .11 * i)
    return verb(x, .32, dk=.8) * .55
def _beep(fs, d=.09, gap=.12, g=.18):
    x = np.zeros(int((len(fs) * gap + d + .3) * SR)); 
    for i, f in enumerate(fs): t = t_(d); add(x, np.sin(2 * np.pi * f * t) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .01), i * gap)
    return verb(x, .15) * g
def _static(): t = t_(.16); return bp(nz(.16, 9), 500, 2600) * np.sin(np.pi * t / .16) ** 2 * .07
def _paper(): t = t_(.7); return bp(nz(.7, 11), 1500, 9000) * (np.abs(np.sin(t * 21)) ** 3 * .8 + .2) * np.sin(np.pi * t / .7) * .22
def _ring():
    x = np.zeros(int(1.5 * SR))
    for i, f in enumerate([1046, 1318, 1568, 1318, 1046, 1318, 1568]): t = t_(.35); add(x, (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .03)) * np.exp(-t / .1), i * .13)
    return verb(x, .2) * .22
def _metal():
    t = t_(1.4); r = rng(4); return verb(sum(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / d) * a for f, d, a in ((412, .5, .5), (987, .4, .5), (1630, .3, .5), (2711, .2, .4), (4120, .1, .3))) * np.minimum(1, t / .001) + bp(nz(1.4, 2), 1200) * np.exp(-t / .012), .3) * .26
def _splash(): t = t_(2.0); return verb((bp(nz(2.0, 5), 200, 1400) * np.exp(-t / .35) + bp(nz(2.0, 6), 1500, 4500) * np.exp(-t / .22) * .25) * np.minimum(1, t / .02), .3) * .5
def _siren():
    """a distant wail; discrete echoes keep it a tone, a dense reverb turns the sweep into noise"""
    t = t_(4.5); ph = 2 * np.pi * np.cumsum(820 + 260 * np.sin(2 * np.pi * .42 * t - 1.2)) / SR; y = (np.sin(ph) + .12 * np.sin(2 * ph)) * np.minimum(1, t / .8) * np.minimum(1, (4.5 - t) / 1.8); o = y.copy(); k = int(.21 * SR); o[k:] += y[:-k] * .22; return o * .05
def _typing(d=1.2, s=5):
    r = rng(s); x = np.zeros(int((d + .2) * SR)); p = 0
    while p < d: t = t_(.05); add(x, (bp(nz(.05, int(p * 1e4)), 900, 5500) * .8 + np.sin(2 * np.pi * r.uniform(180, 260) * t) * .4) * np.exp(-t / .007), p, r.uniform(.5, 1)); p += r.uniform(.055, .13)
    return verb(x, .1) * .34
def _send(): t = t_(.35); f = 500 + 1500 * (t / .35) ** 2; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .35) ** 1.5 * .15
def _lock():
    x = np.zeros(int(.9 * SR))
    for at, g in ((0, .7), (.16, 1)): t = t_(.25); add(x, np.sin(2 * np.pi * 130 * t) * np.exp(-t / .03) + bp(nz(.25, int(at * 100)), 800, 4200) * np.exp(-t / .012), at, g)
    return verb(x, .28) * .6
def _dig():
    x = np.zeros(int(1.5 * SR))
    for i in range(2): t = t_(.45); add(x, bp(nz(.45, i + 20), 350, 3200) * np.sin(np.pi * t / .45) ** .6 * np.exp(-t / .2), i * .7)
    return x * .36
def _buzz():
    x = np.zeros(int(1.3 * SR))
    for i in range(2): t = t_(.30); add(x, (np.sin(2 * np.pi * 118 * t) + .25 * np.sin(2 * np.pi * 236 * t)) * np.sin(np.pi * t / .30) ** 1.5, i * .5)
    return x * .16
def _whoosh(): t = t_(.6); return bp(nz(.6, 7), 250, 1500) * np.sin(np.pi * t / .6) ** 3 * .11
FXF = dict(ding=_ding, hit=_hit, boom=_boom, tick=_tick, glass=_glass, pour=_pour, door=_door, heart=_heart, steps=_steps, unlock=lambda: _beep([880, 1320]), keys=lambda: _beep([660, 990, 740, 550], .08, .24), static=_static, paper=_paper, ring=_ring,
           hangup=lambda: _beep([450] * 3, .16, .3, .16), metal=_metal, splash=_splash, siren=_siren, typing=_typing, send=_send, lock=_lock, dig=_dig, click=lambda: _tick() * 1.2, buzz=_buzz, whoosh=_whoosh)
@functools.lru_cache(None)
def fx(n): return FXF[n]().astype(np.float32)
@functools.lru_cache(2)
def rainloop():
    """Soft patter: single drops with silence between them. A bed of filtered noise reads as static on phone speakers."""
    d = 12; x = np.zeros(d * SR); r = rng(3)
    for _ in range(d * 34):
        t = t_(.06); f = r.uniform(420, 1700); y = np.sin(2 * np.pi * (f + 260 * np.exp(-t / .004)) * t) * np.exp(-t / r.uniform(.004, .012)) * np.minimum(1, t / .0008); i = int(r.uniform(0, d) * SR); k = min(len(y), len(x) - i); g = r.uniform(.15, 1) ** 2; x[i:i + k] += y[:k] * g; x[:len(y) - k] += y[k:] * g
    x = bp(x, None, 2600); return (x / np.abs(x).max()).astype(np.float32)

# ------------------------------------------------------------- score
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def piano(m, d=3.0, v=.5):
    f = mid(m); t = t_(d); x = np.zeros(len(t)); B = 4e-4
    for k in range(1, 11):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000: break
        x += np.sin(2 * np.pi * fk * t + k) * np.exp(-t * (.55 + .30 * k) * (f / 262) ** .45) * (v ** (k * .22)) / k ** 1.25
    x += bp(nz(d, m), 200, 1500) * np.exp(-t / .012) * .12; return x * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .1) * v
def pad(ms, d, bright=900, a=1.6):
    """a soft chord that swells and dies away, so nothing hums under the voices"""
    t = t_(d); x = np.zeros((len(t), 2)); r = rng(sum(ms))
    for m in ms:
        for c in (0, 1):
            for dt in (-.03, .02): f = mid(m + dt * (1 if c else -1)); p = r.uniform(0, 6); x[:, c] += sum(np.sin(2 * np.pi * f * k * t + p * k) / k ** 2.4 for k in (1, 2, 3))
    e = np.minimum(1, t / a) ** 1.5 * np.exp(-np.maximum(0, t - a) / (.24 * d)) * np.minimum(1, (d - t) / a); y = np.stack([bp(x[:, c], None, min(bright, 900)) for c in (0, 1)], 1) * e[:, None]; return y / (len(ms) * 5)
def box(m, d=1.8, v=.4): f = mid(m); t = t_(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t / .55) + .4 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / .16) + .2 * np.sin(2 * np.pi * f * 6.2 * t) * np.exp(-t / .05)) * np.minimum(1, t / .002) * v
def bass(m, d=.32, v=.5): f = mid(m); t = t_(d); return (np.sin(2 * np.pi * f * t) + .30 * np.sin(4 * np.pi * f * t) + .10 * np.sin(6 * np.pi * f * t)) * .85 * np.minimum(1, t / .008) * np.exp(-t / (d * .5)) * v
def drytick(): t = t_(.05); return (np.sin(2 * np.pi * 2300 * t) * .6 + np.sin(2 * np.pi * 900 * t) * .4) * np.exp(-t / .006) * np.minimum(1, t / .0006)
def st(buf, x, at, g=1, pan=0.0):
    i = int(at * SR) % len(buf); x = x if x.ndim == 2 else np.stack([x * (1 - pan) ** .5, x * (1 + pan) ** .5], 1); n = min(len(x), len(buf) - i); buf[i:i + n] += x[:n] * g
    if n < len(x): buf[: len(x) - n] += x[n:][: len(buf)] * g          # wrap so the loop is seamless
def wetst(b, wet, **k):
    n = len(b); y = np.concatenate([b, b]); return np.stack([verb(y[:, c], wet, seed=11 + c, **k) for c in (0, 1)], 1)[n:]
EXTRA = {}          # moods of other series: name -> function returning a seamless stereo loop
@functools.lru_cache(None)
def score(mood):
    """~30 s seamless loops; the two-note 23:59 motif (E–B) is hidden in most of them"""
    p = os.path.join(ROOT, "build", "score", mood + ".npy")
    if os.path.exists(p): return np.load(p)
    if mood in EXTRA: b = EXTRA[mood]()
    elif mood == "mystery":
        bt = 60 / 66; b = np.zeros((int(32 * bt * SR), 2))
        for i, ch in enumerate([(45, 57, 60, 64), (41, 53, 60, 65), (38, 53, 57, 62), (40, 52, 56, 64)]): st(b, pad(ch, 9 * bt, 700, 2), i * 8 * bt, .50)
        for i, (m, at) in enumerate([(76, 0), (71, 1), (69, 2.5), (64, 4), (72, 8), (76, 9.5), (77, 10.5), (69, 12), (74, 16), (69, 17), (65, 18.5), (76, 20), (76, 24), (71, 25), (68, 26.5), (64, 28), (71, 30)]): st(b, piano(m, 3.4, .42), at * bt, .5, .25 * (-1) ** i)
        for i, m in enumerate([45, 41, 38, 40]): st(b, piano(m - 0, 4, .5), i * 8 * bt, .5)
        b = wetst(b, .42, dk=1.0)
    elif mood == "tense":
        bt = 60 / 92; b = np.zeros((int(48 * bt * SR), 2)); seq = [33] * 16 + [33] * 8 + [34] * 8 + [29] * 8 + [32] * 8
        for i in range(96): st(b, bass(seq[(i // 2) % 48], .3, .55 if i % 4 == 0 else .34), i * bt / 2, .62)
        for i, ch in enumerate([(45, 52, 57), (45, 52, 58), (41, 53, 56), (44, 52, 59)]): st(b, pad(ch, 13 * bt, 620, 3), i * 12 * bt, .62)
        for m, at in [(76, 4), (71, 5), (77, 16), (76, 17), (70, 28), (71, 29), (76, 40), (71, 41), (68, 43)]: st(b, piano(m, 3, .36), at * bt, .42, .2)
        b = wetst(b, .28, dk=.8)
        for i in range(48): st(b, drytick(), i * bt, .030 if i % 2 else .050, .5 * (-1) ** i)          # after the echo, which would smear the ticks into a steady haze
    elif mood == "chase":
        bt = 60 / 124; b = np.zeros((int(64 * bt * SR), 2)); root = [33, 33, 36, 32]
        for i in range(256): st(b, bass(root[(i // 64) % 4] + (12 if i % 8 in (3, 6) else 0), .16, .5 if i % 4 == 0 else .28), i * bt / 4, .6)
        for i in range(64): t = t_(.3); st(b, np.sin(2 * np.pi * (46 + 70 * np.exp(-t / .025)) * t) * np.exp(-t / .1), i * bt, .42 if i % 2 == 0 else .15)
        for i, ch in enumerate([(57, 60, 64), (57, 62, 65), (60, 64, 67), (56, 59, 64)]): st(b, pad(ch, 17 * bt, 1300, 2), i * 16 * bt, .46)
        b = wetst(b, .22, dk=.6)
        for i in range(64): st(b, drytick(), (i + .5) * bt, .045, .4)
    elif mood == "warm":
        bt = 60 / 84; b = np.zeros((int(32 * bt * SR), 2)); mel = [76, 79, 84, 83, 79, 76, 77, 81, 84, 86, 84, 81, 79, 74, 77, 76, 72, 76, 79, 81, 79, 76, 74, 77, 81, 79, 74, 71, 72, 76, 79, 71]
        for i, m in enumerate(mel): st(b, box(m - .12 * (i % 7 == 6), 2, .36), i * bt, .5, .3 * (-1) ** i)
        for i, ch in enumerate([(48, 55, 64), (53, 57, 65), (55, 59, 65), (48, 55, 63)]): st(b, pad(ch, 9 * bt, 800, 2), i * 8 * bt, .5)          # last chord sours to minor
        b = wetst(b, .36, dk=.9)
    elif mood == "sad":
        bt = 60 / 60; b = np.zeros((int(32 * bt * SR), 2))
        for i, (r, ch) in enumerate([(45, (57, 60, 64, 71)), (41, (57, 60, 65, 69)), (48, (55, 60, 64, 67)), (43, (55, 59, 62, 67)), (45, (57, 60, 64, 71)), (38, (57, 62, 65, 69)), (40, (56, 59, 64, 68)), (40, (56, 62, 64, 71))]):
            st(b, piano(r, 4.5, .46), i * 4 * bt, .55); [st(b, piano(m, 3.6, .30), i * 4 * bt + (k + 1) * .5 * bt, .5, .2 * (k - 1.5)) for k, m in enumerate(ch)]; st(b, pad((r + 12,) + ch[:3], 4.8 * bt, 900, 1.4), i * 4 * bt, .36)
        for m, at in [(76, 2), (71, 3), (72, 6), (69, 7), (79, 10), (76, 11), (74, 14), (71, 15), (76, 18), (71, 19), (77, 22), (74, 23), (76, 26), (71, 27), (68, 30)]: st(b, piano(m, 4, .46), at * bt, .5)
        b = wetst(b, .40, dk=1.1)
    else:   # reveal
        bt = 60 / 72; b = np.zeros((int(32 * bt * SR), 2))
        for i, ch in enumerate([(45, 52, 60, 64), (41, 53, 60, 69), (48, 55, 64, 67), (43, 55, 62, 71)]): st(b, pad(ch, 9 * bt, 1500, 2.4), i * 8 * bt, .85); st(b, pad((ch[0] - 12,), 9 * bt, 300, 1.2), i * 8 * bt, .7)
        for i in range(32): st(b, piano([76, 71, 72, 69][(i // 8) % 4] if i % 4 == 0 else [64, 65, 67, 62][(i // 8) % 4] + (0 if i % 2 else -5), 2.6, .40), i * bt, .42, .3 * (-1) ** i)
        for i in range(4): t = t_(.6); st(b, np.sin(2 * np.pi * (40 + 40 * np.exp(-t / .04)) * t) * np.exp(-t / .2), i * 8 * bt, .6)
        b = wetst(b, .42, dk=1.2)
    k = int(2 * SR); c = np.concatenate([b[-k:], b]); b = np.stack([bp(c[:, i], 95) for i in (0, 1)], 1)[k:]          # phone speakers rattle on deep bass
    b = b / np.sqrt(np.mean(b ** 2)) * .075; b = limit(b, .34); os.makedirs(os.path.dirname(p), exist_ok=True); np.save(p + f".{os.getpid()}.npy", b.astype(np.float32)); os.replace(p + f".{os.getpid()}.npy", p); return b.astype(np.float32)

# ------------------------------------------------------------- mix
def voicefx(a, kind):
    """Voices stay dry. Phone and recorder voices are only narrowed; the voice from a year ago gets two soft echoes."""
    if kind == "past":
        y = np.concatenate([bp(bp(a, 200), None, 5600), np.zeros(int(.35 * SR))]); e = bp(y, None, 2200); o = y.copy()
        for ms, g in ((95, .20), (190, .10)): k = int(ms * SR / 1000); o[k:] += e[:-k] * g
        return o * 1.12
    if kind == "radio": return bp(bp(a, 340), None, 3200) * 1.5
    if kind == "call": return bp(bp(a, 300), None, 3600) * 1.4
    return a

def mix(T, voices, fxs, music, rains, pk=.82):
    """voices [(t, wave, kind, gain)], fxs [(t, name, gain)], music [(t, mood)], rains [(t0, t1, gain)]"""
    import pyloudnorm
    n = int(T * SR); V = np.zeros(n); F = np.zeros(n); duck = np.zeros(n)
    for t, a, k, g in voices: y = voicefx(a, k); add(V, y, t, g); i = int(t * SR); duck[max(0, i - 4000): i + len(a)] = 1
    for t, name, g in fxs: add(F, fx(name), t, g)
    e = np.exp(-1 / (.16 * SR)); d2 = duck[::64]; s = np.zeros(len(d2)); v = 0; al = 1 - np.exp(-64 / (.14 * SR))
    for i, x in enumerate(d2): v += (x - v) * al; s[i] = v
    dk = np.interp(np.arange(n), np.arange(len(s)) * 64, s); M = np.zeros((n, 2)); music = music + [(T, None)]
    for (t0, m), (t1, _) in zip(music, music[1:]):
        if m is None or t1 <= t0: continue
        L = score(m); i0, i1 = int(t0 * SR), min(n, int((t1 + .8) * SR)); k = i1 - i0; idx = np.arange(k) % len(L); g = np.minimum(1, np.arange(k) / (.5 * SR)) * np.minimum(1, (k - np.arange(k)) / (.8 * SR)); M[i0:i1] += L[idx] * g[:, None]
    R = np.zeros(n)
    for t0, t1, g in rains: i0, i1 = int(t0 * SR), min(n, int(t1 * SR)); k = i1 - i0; L = rainloop(); R[i0:i1] += L[(np.arange(k) + i0) % len(L)] * g * np.minimum(1, np.arange(k) / (.9 * SR)) * np.minimum(1, (k - np.arange(k)) / (.9 * SR))
    out = V[:, None] * 1.0 + F[:, None] * .8 + M * (.80 - .46 * dk)[:, None] + np.stack([R, np.roll(R, 900)], 1); out = np.stack([bp(out[:, i], 55) for i in (0, 1)], 1); f = int(.25 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None]
    meter = pyloudnorm.Meter(SR)
    raw, g = out, 1.0
    for _ in range(4): out = limit(raw * g, pk); g *= 10 ** ((-14.0 - meter.integrated_loudness(out)) / 20)          # -14 LUFS after limiting, about -1 dBTP after AAC
    out = limit(raw * g, pk); return out.astype(np.float32)
