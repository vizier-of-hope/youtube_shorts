"""Mandarin voices. Kokoro-82M (Apache-2.0) on ONNX Runtime; every line is cached by content hash."""
import os, re, json, hashlib, warnings, logging, sys
warnings.filterwarnings("ignore")
import numpy as np
from scipy.signal import resample_poly
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("MODELS", os.path.join(ROOT, "models"))
CACHE = os.path.join(ROOT, "build", "voice")
SR = 48000

# role: ({voice: weight}, speed, pitch)
CAST = {
    "wan":     ({"zf_xiaoxiao": 1}, 0.94, 1.0),
    "past":    ({"zf_xiaoxiao": 1}, 0.9, 0.975),
    "yuan":    ({"zm_yunxi": 1}, 0.92, 1.0),
    "suhe":    ({"zf_xiaoyi": 1}, 1.0, 1.02),
    "xuman":   ({"zf_xiaobei": 1}, 0.96, 0.97),
    "chen":    ({"zm_yunjian": 1}, 0.96, 0.96),
    "mom":     ({"zf_xiaobei": .5, "zf_xiaoyi": .5}, 0.98, 0.91),
    "xiaoma":  ({"zm_yunxia": 1}, 1.02, 1.0),
    "xiaoman": ({"zf_xiaoyi": .6, "zf_xiaoxiao": .4}, 0.95, 1.06),
}
PUNCT = {"，": ", ", "。": ". ", "！": "! ", "？": "? ", "、": ", ", "：": ": ", "；": "; ", "……": "… ", "…": "… ", "—": "— "}
SAY = [("23:59", "二十三点五十九分"), ("23:58", "二十三点五十八分"), ("30", "三十"), ("\n", "，")]
MODEL = "kokoro.onnx"          # 8-bit; 末班车守则 uses the full-precision file
_g2p = _sess = _vocab = None

def _load(threads=1):
    global _g2p, _sess, _vocab
    if _sess: return
    import onnxruntime as ort, jieba
    jieba.setLogLevel(logging.ERROR)
    from misaki import zh
    _g2p = zh.ZHG2P()
    _vocab = json.load(open(f"{MODELS}/kokoro_config.json"))["vocab"]
    so = ort.SessionOptions(); so.intra_op_num_threads = threads
    _sess = ort.InferenceSession(f"{MODELS}/{MODEL}", so)

def _style(mix, n):
    return sum(w * np.fromfile(f"{MODELS}/voices/{v}.bin", dtype=np.float32).reshape(-1, 256)[min(n, 509)] for v, w in mix.items())

def spoken(b):
    t = b.get("say") or b["zh"]
    for a, c in SAY: t = t.replace(a, c)
    return t

def path(who, text):
    h = hashlib.sha1(json.dumps([CAST[who][0], CAST[who][1:], text], sort_keys=True).encode()).hexdigest()[:16]
    return os.path.join(CACHE, f"{who}_{h}.npy")

def synth(who, text):
    """float32 mono @48k, silence-trimmed, peak-normalised"""
    p = path(who, text)
    if os.path.exists(p): return np.load(p)
    _load()
    mix, speed, pitch = CAST[who]
    r = _g2p(text); r = r[0] if isinstance(r, tuple) else r
    for a, c in PUNCT.items(): r = r.replace(a, c)
    r = re.sub(r" +", " ", r).strip()
    ids = [_vocab[c] for c in r if c in _vocab]
    a = _sess.run(None, {"input_ids": np.array([[0] + ids + [0]]), "style": _style(mix, len(ids))[None].astype(np.float32),
                         "speed": np.array([speed / pitch], np.float32)})[0].reshape(-1)
    a = resample_poly(a, int(round(2000 / pitch)), 1000).astype(np.float32)          # 24k -> 48k plus pitch shift
    e = np.abs(a); th = 0.012 * e.max(); idx = np.where(e > th)[0]
    a = a[max(0, idx[0] - 1200): idx[-1] + 3600]
    f = min(240, len(a) // 4); a[:f] *= np.linspace(0, 1, f); a[-1200:] *= np.linspace(1, 0, 1200)
    rms = np.sqrt(np.mean(a[np.abs(a) > 0.02 * np.abs(a).max()] ** 2)); a = a * (0.11 / rms)
    os.makedirs(CACHE, exist_ok=True); np.save(p + ".tmp.npy", a.astype(np.float32)); os.replace(p + ".tmp.npy", p)
    return a

if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    from multiprocessing import Pool
    import story.all; from engine.dsl import EPISODES
    jobs = {(b["who"], spoken(b)) for e in EPISODES.values() for b in e["beats"] if b["k"] == "line"}
    todo = sorted((j for j in jobs if not os.path.exists(path(*j))), key=lambda j: -len(j[1]))
    print(len(jobs), "lines,", len(todo), "to synthesize", flush=True)
    with Pool(4) as p:
        for i, _ in enumerate(p.starmap(synth, todo, chunksize=1)): pass
    print("done", sum(len(synth(*j)) for j in jobs) / SR / 60, "minutes")
