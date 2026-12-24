"""Screenplay words for 末班车守则. Same grammar as engine.dsl, with its own cast and its own list of episodes."""
from engine.dsl import SC, IN, UI, FACE, BIG, BG, FX, MU, WAIT, _line
EPISODES = {}
def EP(n, title, en, clock, tease, tease_en, beats, mood="mystery", ticks=(), eight=0):
    """clock: time on the train when the episode starts. ticks: rules already ticked in red. eight: the eighth rule is on the sheet"""
    EPISODES[n] = dict(n=n, title=title, en=en, clock=clock, tease=tease, tease_en=tease_en, beats=beats, mood=mood, ticks=tuple(ticks), eight=eight)

def J(zh, en, **k): return _line("yu", zh, en, vo=True, **k)       # 江雨, inner voice
def U(zh, en, **k): return _line("yu", zh, en, **k)                # 江雨, aloud
def Q(zh, en, **k): return _line("qing", zh, en, **k)              # 江晴, her sister
def PA(zh, en, **k): return _line("qing", zh, en, pa=1, hold=1, **k)     # the train's announcements, in 江晴's voice
def D(zh, en, **k): return _line("shen", zh, en, **k)              # 沈若华, doctor
def T(zh, en, **k): return _line("tao", zh, en, **k)               # 陶桃, streamer
def B(zh, en, **k): return _line("bei", zh, en, **k)               # 程北, delivery rider
def G(zh, en, **k): return _line("gu", zh, en, **k)                # 顾衍, heir
def Z(zh, en, **k): return _line("zhou", zh, en, **k)              # 周师傅, former driver
def K(zh, en, **k): return _line("qin", zh, en, **k)               # 老秦, train attendant
def NU(zh, en, **k): return _line("nurse", zh, en, **k)
def PO(zh, en, **k): return _line("cop", zh, en, **k)
def CLOCK(s): return dict(k="clock", s=s)                          # the time in the corner changes
def PAST(on=1): return dict(k="past", on=on)                       # three years ago: corner tag and faded colours
RULES = ["车上只有六个人。", "四号车厢的灯坏了，里面什么也没有。", "那不是敲门声，是风。", "列车中途没有停过。", "穿红衣服的女孩，已经下车了。", "没有人喊救命。", "天亮之前，门会开的。"]

def CL(name, **o): return dict(k="shot", type="clip", name=name, **o)     # a moving, acted shot: clips/NAME.mp4 (see acted.py)
