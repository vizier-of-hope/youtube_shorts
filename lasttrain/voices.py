"""Voice casting for 末班车守则. Same model and cache as engine.tts; python -m lasttrain.voices synthesizes every line."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import tts
tts.MODEL = "kokoro-full.onnx"          # full precision: slightly cleaner, and three times faster on a CPU
tts.CAST.update(
    yu=({"zf_xiaoxiao": .55, "zf_xiaoyi": .45}, 0.95, 0.985),
    qing=({"zf_xiaoxiao": .8, "zf_xiaobei": .2}, 0.88, 1.04),
    shen=({"zf_xiaobei": .6, "zf_xiaoxiao": .4}, 0.90, 0.93),
    tao=({"zf_xiaoyi": 1}, 1.03, 1.07),
    bei=({"zm_yunxi": 1}, 0.94, 1.03),
    gu=({"zm_yunyang": 1}, 1.02, 1.0),
    zhou=({"zm_yunjian": 1}, 0.95, 0.92),
    qin=({"zm_yunyang": .5, "zm_yunjian": .5}, 0.88, 0.88),
    nurse=({"zf_xiaobei": 1}, 0.95, 1.04),
    cop=({"zm_yunyang": 1}, 1.0, 0.94))
if __name__ == "__main__":
    from multiprocessing import Pool
    import lasttrain.story1, lasttrain.story2, lasttrain.story3; from lasttrain.dsl import EPISODES
    jobs = {(b["who"], tts.spoken(b)) for e in EPISODES.values() for b in e["beats"] if b["k"] == "line"}
    todo = sorted((j for j in jobs if not os.path.exists(tts.path(*j))), key=lambda j: -len(j[1])); print(len(jobs), "lines,", len(todo), "to synthesize", flush=True)
    with Pool(int(os.environ.get("JOBS", 4))) as p: p.starmap(tts.synth, todo, chunksize=1)
    print("done", round(sum(len(tts.synth(*j)) for j in jobs) / tts.SR / 60, 1), "minutes")
