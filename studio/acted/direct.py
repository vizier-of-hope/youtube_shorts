"""direct.py : the wording that works, in one place. Writes the still and the movement directions of an acted episode.
write(EP, {NAME: (still, movement)}) -> directions/epEP.json (and the working copy in the scratch folder, if it is there)"""
import json, os
W = {
 "yu": ("a pretty young Chinese woman with a black low ponytail, charcoal grey wool coat and black turtleneck", "a young woman in a charcoal grey coat with a black ponytail", "her"),
 "qing": ("a beautiful 26 year old Chinese woman with long wavy black hair, a deep red wool coat and a cream knitted scarf", "a young woman with long wavy black hair, a deep red coat and a cream scarf", "her"),
 "shen": ("a middle aged Chinese woman with neat jaw length black hair and a beige trench coat", "a middle aged woman with short black hair and a beige trench coat", "her"),
 "tao": ("a pretty young Chinese woman with two loose brown pigtails and a pink jacket with a fluffy cream collar", "a young woman with brown pigtails and a pink jacket", "her"),
 "bei": ("a handsome young Chinese man with messy black hair and a yellow hooded rain jacket", "a young man with messy black hair and a yellow rain jacket", "his"),
 "gu": ("a handsome Chinese man with slicked back black hair, a dark grey suit and a burgundy shirt with open collar", "a man with slicked back black hair, a dark grey suit and a burgundy shirt", "his"),
 "qin": ("an old Chinese subway worker with grey hair and a kind wrinkled narrow face, simple plain dark navy work jacket without any badges, white shirt, dark navy tie, without a hat", "an old man with grey hair and a dark navy work jacket", "his"),
 "zhou": ("an older Chinese man with thick short grey hair, bare upper lip, a worn brown leather jacket and a black turtleneck", "an older man with short grey hair and a brown leather jacket", "his")}
DK = "in an almost black subway car, very dim cold blue light from one side"; TR = "in a modern night subway train with blue benches and steel poles"
REAL = "Natural colours, soft contrast, sharp detail, realistic film."; C = "Close-up of the face"; S = "Close shot"; M = "Medium shot"
who = lambda n: W[n.split("_")[0]]; he = lambda w: {"her": "she", "his": "he"}[w[2]]
def still(n, frame, mood, dark=0): return f"{frame} of {who(n)[0]}, {DK if dark else TR}, {mood}." + ("" if dark else " Cool white fluorescent light.") + " Realistic film still."
def _end(w, dark, cam): return f" {w[2].capitalize()} head stays in place. {'Very dim cold light' if dark else 'Steady even white light'}, {cam}. {REAL}"
def say(n, mood, dark=0, eyes="looks beside the camera", long=0):
    """a line of speech; long=1: the mouth keeps moving to the end of the shot (for lines that fill it)"""
    w = who(n); p = he(w); T = f"talks the whole time with clear pronunciation: {w[2]} mouth opens and closes again with every word, the lips meet, clean white teeth, smooth cheeks." if long else f"says one short sentence with clear pronunciation, {w[2]} lips move a little, clean white teeth, smooth cheeks, then {p} is silent and {w[2]} lips meet."
    return f"Close view of {w[1]} in {'an almost black subway car' if dark else 'a night subway train'}, {mood}, {p} {eyes} and {T}" + _end(w, dark, "still camera")
def act(n, what, dark=0): w = who(n); return f"Close view of {w[1]} in {'an almost black subway car' if dark else 'a night subway train'}. {what}" + _end(w, dark, "slow camera push in")
def thing(still, move): return still + " Realistic film still.", move + " Slow camera push in. Natural colours, sharp detail, realistic film."
def write(ep, A):
    J = {}
    for k, (a, b) in A.items(): J[f"E{ep}F_{k}"] = a; J[f"e{ep}_{k}"] = b
    t = json.dumps(J, ensure_ascii=False, indent=1); open(f"{os.path.dirname(os.path.abspath(__file__))}/directions/ep{ep}.json", "w").write(t); w = "/tmp/claude-0/s/943993868521/scratchpad/wan/"
    if os.path.isdir(w): open(f"{w}e{ep}.json", "w").write(t); s = open(w + "e20_tests.py").read(); open(f"{w}e{ep}_tests.py", "w").write(s.replace("E20", f"E{ep}").replace("e20", f"e{ep}").replace("episode 20", f"episode {ep}"))
    return list(A)
