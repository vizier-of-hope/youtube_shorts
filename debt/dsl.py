"""Screenplay words for 第三十笔账. Same grammar as engine.dsl, with its own cast and its own list of episodes."""
from engine.dsl import SC, IN, BIG, FX, MU, WAIT, _line
EPISODES = {}
def EP(n, title, en, tease, tease_en, beats, mood="d_home"):
    EPISODES[n] = dict(n=n, title=title, en=en, clock="", tease=tease, tease_en=tease_en, beats=beats, mood=mood, ticks=(), eight=0)
def V(zh, en, **k): return _line("su", zh, en, vo=True, **k)       # 苏棠, inner voice
def S(zh, en, **k): return _line("su", zh, en, **k)                # 苏棠, aloud
def X(zh, en, **k): return _line("lu", zh, en, **k)                # 陆小舟, delivery rider
def H(zh, en, **k): return _line("han", zh, en, **k)               # 韩屹, restaurant owner
def L(zh, en, **k): return _line("luo", zh, en, **k)               # 罗婶, dishwasher
def U(zh, en, **k): return _line("unc", zh, en, **k)               # 苏建业, the uncle
def M(zh, en, **k): return _line("ma", zh, en, **k)                # 马奎, head cook
def G(zh, en, **k): return _line("guest", zh, en, **k)             # customers and neighbours
def CL(name, **o): return dict(k="shot", type="clip", name=name, **o)     # a moving, acted shot: assets/acted/epNN/NAME.mp4
