"""Sound of 末班车守则: effects, voice treatments and score. Everything is built from tones and very short clicks; there is no bed of noise anywhere.
The score is built on three repeated notes, the knock, over the two-beat thump of wheels on rail joints."""
import numpy as np
from engine import audio
from engine.audio import SR, t_, bp, nz, rng, add, verb, st, wetst, piano, pad, box, bass, drytick, mid

# ---------------------------------------------------------------- effects
def echo(x, taps=((.09, .22), (.17, .12))):
    y = np.concatenate([x, np.zeros(int(.4 * SR))]); o = y.copy(); d = bp(y, None, 1800)
    for s, g in taps: k = int(s * SR); o[k:] += d[:-k] * g
    return o
def one_knock(g=1.0, f=1.0, s=0):
    """knuckles on a hollow metal door"""
    t = t_(.34); x = sum(a * np.sin(2 * np.pi * fr * f * t + p) * np.exp(-t / d) for fr, a, d, p in ((168, 1, .050, 0), (247, .7, .040, 1), (415, .5, .026, 2), (690, .25, .014, .5), (1240, .12, .007, 1.5)))
    x += bp(nz(.34, 70 + s), 500, 2600) * np.exp(-t / .004) * .35; return x * np.minimum(1, t / .0006) * g
def _knock():
    x = np.zeros(int(1.3 * SR)); [add(x, one_knock(g, f, i), i * .40) for i, (g, f) in enumerate(((.95, 1), (.85, 1.02), (1, .99)))]; return echo(x) * .50
def _knock_soft():
    """a fingertip on a bed rail: the same three beats, small and bright"""
    x = np.zeros(int(1.9 * SR)); t = t_(.5)
    for i, g in enumerate((.8, .7, 1)): add(x, sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((910, 1, .07), (1490, .5, .05), (2380, .22, .03))) * np.minimum(1, t / .0012), i * .55, g)
    return echo(x, ((.13, .15),)) * .26
def _bang():
    x = np.zeros(int(1.4 * SR)); [add(x, one_knock(1.25, .72, 9 + i) + one_knock(.5, 1.3, 19 + i), a) for i, a in enumerate((0, .23, .46, .83))]; return echo(x) * .50
def tone(fs, at, d=.5, dk=.28, harm=.18):
    x = np.zeros(int((max(at) + d + .1) * SR)); t = t_(d)
    for f, a in zip(fs, at): add(x, (np.sin(2 * np.pi * f * t) + harm * np.sin(4 * np.pi * f * t)) * np.exp(-t / dk) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03), a)
    return x
def _chime(): return echo(tone((659.3, 784, 1046.5), (0, .22, .44), .9, .34)) * .16          # before every announcement
def _doors():
    x = np.zeros(int(2.0 * SR)); b = tone((1175, 988, 1175, 988), (0, .16, .32, .48), .14, .10); add(x, b, 0, .5); t = t_(.5); add(x, np.sin(2 * np.pi * (150 - 60 * t / .5) * t) * np.sin(np.pi * t / .5) ** 2, .72, .35); add(x, one_knock(1.3, .6, 3), 1.2); return echo(x) * .30
def _rush():
    """a train at speed heard as rhythm: rail joints coming closer and going away"""
    x = np.zeros(int(2.8 * SR)); p, k = 0, 0
    while p < 2.4: g = np.sin(np.pi * min(1, p / 2.4)) ** 1.2; [add(x, one_knock(g, .62 + .10 * g, 30 + k), p + o) for o in (0, .085)]; p += .40 - .16 * g; k += 1
    t = t_(2.4); f = 118 - 22 * np.tanh((t - 1.2) * 3); add(x, (np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / 2.4) ** 2, 0, .30); return x * .42
def _powerdown(): t = t_(1.5); f = 60 + 360 * np.exp(-t / .35); s = np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR); return s * np.exp(-t / .5) * np.minimum(1, t / .01) * .26 + np.pad(one_knock(1.1, .55, 50), (0, len(t) - int(.34 * SR))) * .4
def _powerup():
    x = np.zeros(int(1.2 * SR)); [add(x, tone((f,), (0,), .10, .03, .4), a, g) for f, a, g in ((420, 0, .5), (420, .11, .35), (420, .30, .8))]; t = t_(.7); add(x, np.sin(2 * np.pi * (110 + 150 * np.minimum(1, t / .3)) * t) * np.sin(np.pi * t / .7) ** 2, .28, .35); return x * .30
def _brake():
    t = t_(2.0); g = np.exp(-t / 1.1) * np.minimum(1, t / .12) * np.minimum(1, (2.0 - t) / .3); f = 1150 - 420 * (t / 2.0) ** 1.5; s = sum(a * np.sin(2 * np.pi * np.cumsum(f * m) / SR) for m, a in ((1, 1), (1.013, .8), (.5, .5))) * (.8 + .2 * np.sin(2 * np.pi * 7 * t)) * g * .10
    x = np.concatenate([s, np.zeros(int(.5 * SR))]); add(x, one_knock(1.5, .45, 60), 1.72, .7); add(x, one_knock(1.0, .5, 61), 1.84, .6); return x * .8
def _clock():
    x = np.zeros(int(2.2 * SR)); [add(x, drytick(), i * .5, 1.0 if i % 2 == 0 else .7) for i in range(4)]; return echo(x, ((.05, .2),)) * .55
def _lockclose(): x = np.zeros(int(1.0 * SR)); add(x, one_knock(.8, 1.9, 80), 0); add(x, one_knock(1.2, 1.25, 81), .13); return echo(x) * .52
def _scratch():
    x = np.zeros(int(1.0 * SR)); t = t_(.13)
    for i in range(4): add(x, bp(nz(.13, 90 + i), 900, 2600) * np.sin(np.pi * t / .13) ** 2, i * .19, .9)
    return x * .10
audio.FXF.update(knock=_knock, knock_soft=_knock_soft, bang=_bang, chime=_chime, doors=_doors, rush=_rush, powerdown=_powerdown, powerup=_powerup, brake=_brake, clock=_clock, lockclose=_lockclose, scratch=_scratch)

# ---------------------------------------------------------------- voices
def treat(a, kind):
    """the train speaker, a phone, an old video, or a voice through a metal door"""
    if kind == "pa": return echo(bp(bp(a, 260), None, 4200) * 1.25, ((.075, .26), (.16, .14)))
    if kind == "phone": return bp(bp(a, 280), None, 3800) * 1.3
    if kind == "old": return bp(bp(a, 420), None, 2600) * 1.5
    if kind == "muffled": return bp(a, None, 700, 3) * 1.9
    return a

# ---------------------------------------------------------------- score
def wheels(b, bt, every, g=.5, off=0.0):
    """da-dum: two axles over one rail joint"""
    t = t_(.22); d = np.sin(2 * np.pi * (112 + 40 * np.exp(-t / .012)) * t) * np.exp(-t / .055) * np.minimum(1, t / .002); n = len(b) / SR / bt; p = off
    while p < n - .01: st(b, d, p * bt, g); st(b, d, p * bt + .15, g * .72); p += every
def three(b, m, at, bt, g=.5, v=.42, gap=.5, inst=piano, pan=.1):
    for k in range(3): st(b, inst(m, 2.4, v * (.85, .8, 1)[k]), (at + k * gap) * bt, g, pan)
def _mystery():
    bt = 60 / 63; b = np.zeros((int(32 * bt * SR), 2)); wheels(b, bt, 2, .42)
    for i, ch in enumerate([(50, 57, 62, 65), (46, 58, 62, 65), (43, 58, 62, 67), (45, 57, 61, 64)]): st(b, pad(ch, 9 * bt, 700, 2), i * 8 * bt, .5); st(b, piano(ch[0] - 0, 4, .45), i * 8 * bt, .5)
    for m, at in ((74, 1), (74, 9), (77, 17), (73, 25)): three(b, m, at, bt)
    for m, at in ((69, 4), (70, 5), (69, 12), (65, 13.5), (70, 20), (69, 21), (67, 22.5), (64, 29), (69, 30.5)): st(b, piano(m, 3.2, .36), at * bt, .5, -.2)
    return wetst(b, .36, dk=.9)
def _tense():
    bt = 60 / 96; b = np.zeros((int(48 * bt * SR), 2)); wheels(b, bt, 1, .40)
    for i in range(96): st(b, bass((38, 38, 39, 37)[(i // 24) % 4], .28, .5 if i % 8 in (0, 3, 6) else .22), i * bt / 2, .55)
    for i, ch in enumerate([(50, 57, 62), (50, 57, 63), (51, 58, 63), (49, 56, 64)]): st(b, pad(ch, 13 * bt, 620, 3), i * 12 * bt, .55)
    for m, at in ((74, 3), (75, 15), (74, 21), (75, 27), (76, 39), (73, 45)): three(b, m, at, bt, .42, .36)
    b = wetst(b, .24, dk=.7)
    for i in range(48): st(b, drytick(), (i + .5) * bt, .035, .4 * (-1) ** i)
    return b
def _chase():
    bt = 60 / 132; b = np.zeros((int(64 * bt * SR), 2)); wheels(b, bt, 1, .55); root = (38, 38, 34, 36)
    for i in range(256): st(b, bass(root[(i // 64) % 4] + (12 if i % 8 in (2, 5) else 0), .15, .48 if i % 4 == 0 else .26), i * bt / 4, .55)
    for i, ch in enumerate([(62, 65, 69), (62, 67, 70), (58, 65, 70), (60, 64, 67)]): st(b, pad(ch, 17 * bt, 1200, 2), i * 16 * bt, .42)
    for m, at in ((74, 7), (74, 15), (77, 23), (75, 31), (77, 39), (79, 47), (76, 55), (76, 60)): three(b, m, at, bt, .42, .38, .25)
    b = wetst(b, .2, dk=.6)
    for i in range(64): st(b, drytick(), (i + .5) * bt, .05, .4)
    return b
def _warm():
    bt = 60 / 96; b = np.zeros((int(48 * bt * SR), 2)); mel = [(79, 0), (83, 1), (86, 2), (84, 3), (83, 5), (81, 6), (79, 7), (78, 8), (79, 9), (76, 11), (79, 12), (84, 13), (88, 14), (86, 15), (84, 17), (83, 18), (81, 19), (83, 20), (81, 21), (78, 23), (79, 24), (83, 25), (86, 26), (91, 27), (90, 29), (86, 30), (88, 31), (84, 32), (86, 33), (83, 35), (84, 36), (83, 37), (81, 38), (79, 39), (78, 41), (81, 42), (79, 43), (74, 45)]
    for i, (m, at) in enumerate(mel): st(b, box(m, 2, .34), at * bt, .5, .25 * (-1) ** i)
    for i, ch in enumerate([(55, 62, 67), (54, 62, 69), (52, 60, 67), (50, 60, 66), (55, 62, 67), (59, 62, 67), (48, 60, 64), (50, 60, 66)]): st(b, piano(ch[0], 3, .36), i * 6 * bt, .5); [st(b, piano(m, 2.2, .22), (i * 6 + k) * bt, .45) for k in (1, 2, 4, 5) for m in ch[1:]]
    return wetst(b, .32, dk=.8)
def _sad():
    bt = 60 / 58; b = np.zeros((int(32 * bt * SR), 2))
    for i, (r, ch) in enumerate([(38, (57, 62, 65)), (46, (58, 62, 65)), (41, (57, 60, 65)), (48, (55, 60, 64)), (43, (58, 62, 67)), (38, (57, 62, 65)), (45, (57, 61, 64)), (45, (55, 61, 64))]):
        st(b, piano(r, 4.5, .44), i * 4 * bt, .55); [st(b, piano(m, 3.4, .26), (i * 4 + 1 + k * .5) * bt, .5, .2 * (k - 1)) for k, m in enumerate(ch)]; st(b, pad((r + 12,) + ch, 4.8 * bt, 850, 1.4), i * 4 * bt, .34)
    for m, at in ((74, 2.5), (77, 10.5), (74, 18.5), (73, 26.5)): three(b, m, at, bt, .5, .38, .5)
    for m, at in ((72, 5), (70, 7), (76, 13), (72, 15), (70, 21), (69, 23), (64, 30)): st(b, piano(m, 3.8, .4), at * bt, .5, .15)
    return wetst(b, .36, dk=1.0)
def _reveal():
    bt = 60 / 76; b = np.zeros((int(32 * bt * SR), 2)); C = [(50, 57, 62, 65), (46, 58, 62, 65), (53, 57, 60, 65), (48, 55, 64, 67)]; wheels(b, bt, 2, .30)
    for i, ch in enumerate(C): st(b, pad(ch, 9 * bt, 900, 2.2), i * 8 * bt, .75); st(b, piano(ch[0], 4, .45), i * 8 * bt, .5); [st(b, piano(ch[1 + (k % 3)] + (12 if k % 6 > 2 else 0), 2.4, .30), (i * 8 + k) * bt, .42, .3 * (-1) ** k) for k in range(8)]
    for m, at in ((77, 2), (77, 10), (81, 18), (79, 26)): three(b, m, at, bt, .5, .44)
    return wetst(b, .36, dk=1.0)
MOODS = dict(mystery=_mystery, tense=_tense, chase=_chase, warm=_warm, sad=_sad, reveal=_reveal)
audio.EXTRA.update({f"lt_{k}": f for k, f in MOODS.items()})
