"""e8_text.py : (render venv) the printed front of the tickets and the handwritten back of Zhou's ticket, as transparent pictures -> wan/tk_front.png, wan/tk_zhou.png"""
import sys,skia; sys.path[:0]=["/home/user/youtube_shorts"]
from engine.gfx import *
from lasttrain import props
W_="/tmp/claude-0/s/943993868521/scratchpad/wan/"
def make(name,fn,w,h):
    s=skia.Surface(w*2,h*2); c=s.getCanvas(); c.clear(0); c.translate(w,h); c.scale(2,2); fn(c,w,h); s.makeImageSnapshot().save(W_+name,skia.kPNG)
def front(c,w,h): text(c,"七号线 · 末班车",0,-h*.24,"serif",50,"#3a2a1c",.92,align="c"); rect(c,-w*.43,-h*.19,w*.86,2.5,fill("#3a2a1c",.55)); text(c,"请遵守守则",0,h*.09,"brush",80,"#8c1f18",.95,align="c"); text(c,"单程票",w*.27,h*.34,"serifm",40,"#3a2a1c",.85,align="c")
def back(c,w,h): text(c,"列车中途",0,-h*.05,"brush",98,"#1d1a1a",.95,align="c"); text(c,"没有停过。",14,h*.27,"brush",98,"#1d1a1a",.95,align="c")
make("tk_front.png",front,520,370); make("tk_zhou.png",back,520,349)
