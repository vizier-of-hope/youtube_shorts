"""Tiny screenplay DSL. An episode is a flat list of beats; timing comes from the synthesized voice."""
EPISODES = {}

def EP(n, title, en, tease, tease_en, beats, mood="mystery"):
    EPISODES[n] = dict(n=n, title=title, en=en, tease=tease, tease_en=tease_en, beats=beats, mood=mood)

def _line(who, zh, en, **k): return dict(k="line", who=who, zh=zh, en=en, **k)

# --- voices -------------------------------------------------------------
def N(zh, en, **k):  return _line("wan", zh, en, vo=True, **k)      # Lin Wan, inner voice
def W(zh, en, **k):  return _line("wan", zh, en, **k)               # Lin Wan, aloud
def Y(zh, en, **k):  return _line("yuan", zh, en, **k)              # Zhou Yu'an
def S(zh, en, **k):  return _line("suhe", zh, en, **k)              # Su He, best friend
def X(zh, en, **k):  return _line("xuman", zh, en, **k)             # Dr. Xu Man
def C(zh, en, **k):  return _line("chen", zh, en, **k)              # Officer Chen
def MA(zh, en, **k): return _line("mom", zh, en, **k)               # Mother
def H(zh, en, **k):  return _line("xiaoma", zh, en, **k)            # Xiao Ma, colleague
def G(zh, en, **k):  return _line("xiaoman", zh, en, **k)           # Xiao Man, epilogue
def P(zh, en, **k):  return _line("past", zh, en, msg="in", **k)    # message from "me"
def R(zh, en, **k):  return dict(k="reply", zh=zh, en=en, **k)      # Lin Wan types a reply

# --- picture ------------------------------------------------------------
def SC(name, **k):   return dict(k="shot", type="scene", name=name, **k)
def IN(name, **k):   return dict(k="shot", type="insert", name=name, **k)
def UI(name, **k):   return dict(k="shot", type="ui", name=name, **k)
def FACE(who, e="calm", **k): return dict(k="shot", type="face", who=who, e=e, **k)
def BIG(zh, en="", **k): return dict(k="shot", type="big", zh=zh, en=en, **k)
def BG(name, **k):   return dict(k="bg", name=name, **k)

# --- sound / time -------------------------------------------------------
def FX(name, gain=1.0):  return dict(k="fx", name=name, gain=gain)
def MU(name):            return dict(k="music", name=name)
def WAIT(s):             return dict(k="wait", s=s)
