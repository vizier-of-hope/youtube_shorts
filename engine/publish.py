"""Covers (covers/epNN.jpg) and posting sheet (posts.csv). python -m engine.publish"""
import sys, os, csv, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.film import *
from story.posts import POSTS, TAGS
LIFT = {2: 700, 4: 640, 9: 600}          # move the picture up where its subject would sit behind the title
def cover(n):
    F = build(n); a, b, i, *_ = POSTS[n]; s = F.shots[i]; fr = int((s["t"] + s["d"] * .8) * FPS)
    size = min(190, 940 / max(tw(x, "serif", 100) / 100 for x in (a, b)))
    def f(c):
        up = LIFT.get(n, 0); c.drawPaint(fill("#04090b")); c.save(); c.translate(540, 700 - up); c.scale(1.06, 1.06); c.translate(-540, -700); frame(c, F, fr, clean=True); c.restore()
        if up: e = 1960 - up; rect(c, 0, e - 330, W, 1920, skia.Paint(Shader=lin(0, e - 330, 0, e - 10, [(0, ("#04090b", 0)), (1, ("#04090b", 1))])))
        rect(c, 0, 820, W, 1100, skia.Paint(Shader=lin(0, 820, 0, 1920, [(0, ("#04090b", 0)), (.30, ("#04090b", .82)), (1, ("#04090b", 1))])))
        t = f"第{n}集"; w = tw(t, "black", 60) + 64; rrect(c, 540 - w / 2, 1060, w, 96, 48, fill(AMBER)); text(c, t, 540, 1129, "black", 60, "#17110a", align="c")
        for k, x in enumerate((a, b)): text(c, x, 540, 1160 + size * (1.05 + 1.16 * k), "serif", size, BONE if k == 0 else RED, align="c")
        text(c, f"《{SERIES}》" + ("  全剧终" if n == TOTAL else f"  还剩{31 - storyday(n)}天"), 540, 1660, "bold", 46, "#a9c0c1", align="c")
    os.makedirs(f"{ROOT}/covers", exist_ok=True); os.makedirs(f"{ROOT}/build", exist_ok=True); p = f"{ROOT}/build/cover{n:02d}.png"; png(layer(f), p)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-q:v", "3", f"{ROOT}/covers/ep{n:02d}.jpg"], check=True); os.remove(p)
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout or 0)
def sheet():
    with open(f"{ROOT}/posts.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh); w.writerow(["集数", "视频", "封面", "时长(秒)", "抖音/TikTok 文案", "置顶评论", "YouTube Shorts 标题", "YouTube 说明", "English title"])
        for n, (a, b, _, cap, q, en) in POSTS.items():
            nx = EPISODES[n]["tease"].replace("\n", "") if n < TOTAL else ""
            w.writerow([n, f"episodes/ep{n:02d}.mp4", f"covers/ep{n:02d}.jpg", round(dur(f"{ROOT}/episodes/ep{n:02d}.mp4")), f"《{SERIES}》第{n}集｜{cap} {TAGS}", q,
                        f"第{n}集｜{a}{'，' if a[-1] not in '？！' else ''}{b}｜{SERIES} #短剧 #悬疑", f"悬疑短剧《{SERIES}》全{TOTAL}集，第{n}集：{EPISODES[n]['title']}。{('下一集：' + nx) if nx else '全剧终。'}\n本片由AI辅助制作（人物画面与配音均为AI生成，并非真人），故事纯属虚构。", f"Ep {n}: {en} | Me at 23:59"])
if __name__ == "__main__":
    [cover(int(a)) for a in (sys.argv[1:] or range(1, TOTAL + 1))]; sheet()
