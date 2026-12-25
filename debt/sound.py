"""Sound of 第三十笔账: a plucked string and a warm piano for the shop, a ticking pulse for the ledger. Tones and short clicks only; no bed of noise anywhere."""
import numpy as np
from engine import audio
from engine.audio import SR, t_, add, st, wetst, piano, pad, bass, drytick, mid
from lasttrain.sound import echo, one_knock, tone, treat

def pluck(m, d=2.2, v=.5, bend=0.0):
    """a guzheng-like string: bright at the touch, then round; bend slides up to the note"""
    t = t_(d); f = mid(m) * 2 ** (-bend * np.exp(-t / .05) / 12); ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(np.sin(k * ph) * np.exp(-t * k ** .8 / (.62 * d / 2.2)) / k ** 1.25 * abs(np.sin(k * np.pi * .19)) for k in range(1, 9)) * np.minimum(1, t / .0015) * np.minimum(1, (d - t) / .05) * v * 1.5

def _thump(): x = np.zeros(int(.9 * SR)); add(x, one_knock(1.3, .55, 5), 0); add(x, one_knock(.4, .9, 6), .055); return echo(x) * .55          # a book dropped on a wooden table
def _dial(): return tone((941, 1209, 1336, 1477, 1209), (0, .13, .26, .39, .52), .09, .06, .1) * .10
def _chair(): x = np.zeros(int(1.0 * SR)); add(x, one_knock(1.2, .8, 21), .02); add(x, one_knock(.9, .65, 22), .20); add(x, one_knock(.5, .95, 23), .31); return echo(x) * .5          # a chair tips over
def _signoff():
    """a neon sign stutters and dies"""
    x = np.zeros(int(1.4 * SR)); t = t_(.09)
    for a, g in ((0, 1), (.13, .6), (.21, .9), (.50, .7)): add(x, (np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 300 * t)) * np.sin(np.pi * t / .09) ** .5, a, .30 * g)
    add(x, one_knock(.5, 1.9, 31), .62); return x * .6
def _signon(): x = np.zeros(int(1.3 * SR)); [add(x, one_knock(.6, 1.7 + .1 * i, 40 + i), i * .16) for i in range(3)]; add(x, tone((196, 294), (0, .03), .8, .5, .3), .34, .30); return echo(x) * .5          # the billboard lights up
audio.FXF.update(thump=_thump, dial=_dial, chair=_chair, signoff=_signoff, signon=_signon)

def run(b, notes, bt, g=.5, v=.45, pan=.15):
    for i, (m, at) in enumerate(notes): st(b, pluck(m, 2.4, v, .35 if i % 5 == 0 else 0), at * bt, g, pan * (-1) ** i)
def _home():
    """the shop after closing: sparse, a little sad"""
    bt = 60 / 66; b = np.zeros((int(32 * bt * SR), 2))
    for i, ch in enumerate([(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62)]): st(b, pad(ch, 9 * bt, 780, 2), i * 8 * bt, .46); st(b, piano(ch[0], 4, .42), i * 8 * bt, .5); st(b, piano(ch[2], 3, .22), (i * 8 + 4) * bt, .45)
    run(b, [(76, 1), (74, 2.5), (72, 3), (69, 4), (72, 9), (74, 10), (76, 10.5), (79, 12), (76, 17), (74, 18.5), (72, 19), (67, 20), (69, 25), (71, 26), (74, 26.5), (71, 28), (69, 30.5)], bt)
    return wetst(b, .34, dk=.9)
def _ledger():
    """numbers falling into place: a quiet pulse under the string"""
    bt = 60 / 88; b = np.zeros((int(48 * bt * SR), 2))
    for i in range(96): st(b, bass((33, 33, 29, 31)[(i // 24) % 4] + 12, .26, .42 if i % 8 in (0, 3, 6) else .18), i * bt / 2, .5)
    for i, ch in enumerate([(57, 60, 64), (57, 60, 65), (53, 57, 60), (55, 59, 62)]): st(b, pad(ch, 13 * bt, 680, 2.4), i * 12 * bt, .48)
    run(b, [(69, 1), (72, 1.5), (76, 2), (81, 3.5), (69, 9), (72, 9.5), (77, 10), (81, 11.5), (65, 17), (69, 17.5), (72, 18), (77, 19.5), (67, 25), (71, 25.5), (74, 26), (79, 27.5), (76, 33), (74, 33.5), (72, 34), (69, 35.5), (76, 41), (79, 41.5), (81, 42), (84, 43.5)], bt, .48, .42)
    b = wetst(b, .28, dk=.75)
    for i in range(48): st(b, drytick(), (i + .5) * bt, .035, .4 * (-1) ** i)
    return b
def _rise():
    """someone is on the way"""
    bt = 60 / 112; b = np.zeros((int(64 * bt * SR), 2)); root = (45, 41, 48, 43)
    for i in range(128): st(b, bass(root[(i // 32) % 4], .22, .5 if i % 4 == 0 else .26), i * bt / 2, .55)
    for i, ch in enumerate([(57, 60, 64, 69), (57, 60, 65, 69), (55, 60, 64, 67), (55, 59, 62, 67)]): st(b, pad(ch, 17 * bt, 1100, 2), i * 16 * bt, .5); [st(b, piano(ch[k % 4] + 12, 1.8, .26), (i * 16 + k) * bt, .42, .25 * (-1) ** k) for k in range(16)]
    run(b, [(81, 2), (84, 4), (83, 6), (81, 7), (76, 10), (81, 18), (84, 20), (89, 22), (88, 23), (84, 26), (88, 34), (86, 36), (84, 38), (79, 39), (76, 42), (86, 50), (83, 52), (81, 54), (79, 55), (83, 58)], bt, .5, .48)
    return wetst(b, .26, dk=.7)
audio.EXTRA.update(lt_d_home=_home, lt_d_ledger=_ledger, lt_d_rise=_rise)
