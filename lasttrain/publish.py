"""Covers (lasttrain/covers/epNN.jpg) and posting sheet (lasttrain/posts.csv).  python -m lasttrain.publish"""
import csv, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lasttrain.film import *
from lasttrain.posts import POSTS, TAGS
LIFT = {1: 250, 5: 250, 6: 250, 8: 250, 9: 250, 13: 130, 23: 300}          # move the picture up where its subject would sit behind the title
WHEN = {15: .35, 20: .3, 28: .12}          # which moment of the shot, 0 to 1
AI = "本片由AI辅助制作（人物画面与配音均为AI生成，并非真人），故事纯属虚构。"
def cover(n):
    F = build(n); a, b, i, *_ = POSTS[n]; s = next(x for x in F.shots if i in (x.get("name"), f"{x.get('who')}/{x.get('e')}")); fr = int((s["t"] + s["d"] * WHEN.get(n, .8)) * FPS); size = min(190, 940 / max(tw(x, "serif", 100) / 100 for x in (a, b)))
    def f(c):
        up = LIFT.get(n, 0); c.drawPaint(fill("#04090b")); c.save(); c.translate(540, 700 - up); c.scale(1.06, 1.06); c.translate(-540, -700); frame(c, F, fr, clean=True); c.restore(); e = 1960 - up
        if up: rect(c, 0, e - 330, W, 1920, skia.Paint(Shader=lin(0, e - 330, 0, e - 10, [(0, ("#04090b", 0)), (1, ("#04090b", 1))])))
        rect(c, 0, 820, W, 1100, skia.Paint(Shader=lin(0, 820, 0, 1920, [(0, ("#04090b", 0)), (.30, ("#04090b", .82)), (1, ("#04090b", 1))])))
        rrect(c, 380, 1052, 320, 112, 16, fill("#050708")); c.drawRoundRect(skia.Rect.MakeXYWH(380, 1052, 320, 112), 16, 16, fill("#2b3438", 1, stroke=5)); led(c, f"第{n}集", 540, 1130, 62, AMBER, f="black")
        for k, x in enumerate((a, b)): text(c, x, 540, 1170 + size * (1.05 + 1.16 * k), "serif", size, BONE if k == 0 else RED, align="c")
        linemap(c, 1650, n, .25); text(c, f"《{SERIES}》" + ("  全剧终" if n == TOTAL else ""), 540, 1730, "bold", 44, "#a9c0c1", align="c")
    os.makedirs(f"{HERE}/covers", exist_ok=True); d = f"{os.path.dirname(HERE)}/build/lasttrain"; os.makedirs(d, exist_ok=True); p = f"{d}/cover{n:02d}.png"; png(layer(f), p)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-q:v", "3", f"{HERE}/covers/ep{n:02d}.jpg"], check=True); os.remove(p)
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout or 0)
def sheet():
    with open(f"{HERE}/posts.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh); w.writerow(["集数", "视频", "封面", "时长(秒)", "抖音/TikTok 文案", "置顶评论", "YouTube Shorts 标题", "YouTube 说明", "English title"])
        for n, (a, b, _, cap, q, en) in POSTS.items():
            nx = EPISODES[n]["tease"] if n < TOTAL else ""
            w.writerow([n, f"episodes/ep{n:02d}.mp4", f"covers/ep{n:02d}.jpg", round(dur(f"{HERE}/episodes/ep{n:02d}.mp4")), f"《{SERIES}》第{n}集｜{cap}（人物与配音由AI生成） {TAGS}", q,
                        f"第{n}集｜{a}{'，' if a[-1] not in '？！。' else ''}{b}｜{SERIES} #短剧 #悬疑", f"悬疑短剧《{SERIES}》全{TOTAL}集，第{n}集：{EPISODES[n]['title']}。{('下一集：' + nx) if nx else '全剧终。'}\n{AI}", f"Ep {n}: {en} | Rules of the Last Train"])
if __name__ == "__main__":
    a = sys.argv[1:]
    if a != ["sheet"]: [cover(int(x)) for x in (a or range(1, TOTAL + 1))]
    if not a or a == ["sheet"]: sheet()
