"""Contact sheet: one frame per shot. python -m engine.preview 1 out.png [--fast]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import tts
if "--fast" in sys.argv: tts.synth = lambda who, text: np.full(int(tts.SR * (.25 + .185 * len(text))), .1, np.float32)
from engine.film import *
def sheet(n, path, cols=10, k=.2, frac=.62):
    F = build(n); pts = [s["t"] + min(s["d"] * frac, s["d"] - .1) for s in F.shots]; R = (len(pts) + cols - 1) // cols; s = surf(cols * W * k, R * H * k); C = s.getCanvas(); C.clear(skia.ColorBLACK)
    for i, t in enumerate(pts):
        im = layer(lambda c: frame(c, F, int(t * FPS))); C.save(); C.translate(i % cols * W * k, i // cols * H * k); C.scale(k, k); C.drawImage(im, 0, 0, SO); C.restore()
    png(s.makeImageSnapshot(), path); print(n, round(F.T, 1), len(F.shots), "shots")
if __name__ == "__main__": sheet(int(sys.argv[1]), sys.argv[2])
