"""Transcribe every voice line with Whisper and flag the ones that drift from the script (pinyin distance, so homophones pass)."""
import sys, os, re, json, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy.signal import resample_poly
from pypinyin import lazy_pinyin
import story.all; from engine.dsl import EPISODES; from engine.tts import synth, spoken, MODELS, path
from multiprocessing import Pool
def norm(s):
    import cn2an
    s = re.sub(r"(\d+)[:：](\d+)", r"\1点\2", s); s = cn2an.transform(s, "an2cn"); return lazy_pinyin(re.sub(r"[^\u4e00-\u9fff]", "", s))
def dist(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
M = None
def job(j):
    global M
    if M is None:
        from faster_whisper import WhisperModel; M = WhisperModel(f"{MODELS}/whisper", device="cpu", compute_type="int8", cpu_threads=1)
    a = resample_poly(synth(*j), 1, 3).astype(np.float32); a = np.concatenate([np.zeros(4000, np.float32), a, np.zeros(6000, np.float32)])
    t = "".join(s.text for s in M.transcribe(a, language="zh", beam_size=5, initial_prompt="以下是普通话的句子。", condition_on_previous_text=False)[0]); A, B = norm(j[1]), norm(t); return dist(A, B) / max(1, len(A)), len(A), j, t
if __name__ == "__main__":
    jobs = {}
    for n, e in EPISODES.items():
        for b in e["beats"]:
            if b["k"] == "line": jobs.setdefault((b["who"], spoken(b)), n)
    with Pool(4) as p: R = p.map(job, sorted(jobs), chunksize=4)
    bad = sorted((r for r in R if r[0] > .15), key=lambda r: -r[0]); tot = sum(r[0] * r[1] for r in R) / sum(r[1] for r in R)
    print(f"{len(R)} lines, syllable error rate {tot:.1%}, flagged {len(bad)}")
    for d, _, j, t in bad: print(f"ep{jobs[j]:02d} {d:.0%} {j[0]}: {j[1]}  ->  {t}")
