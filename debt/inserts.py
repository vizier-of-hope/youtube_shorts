"""Close-ups that have to be readable: the ledger. fn(c, t, o) draws a full frame."""
import functools, random
from engine.gfx import *
from engine.scenes import vig
INK = "#1b2333"; OLDRED = "#a33226"
#  no., name, what was ordered, price. One bowl cost four yuan; nobody ever paid that. Together they are the recipe.
ROWS = [("韩屹", "加陈皮", "3.8"), ("王素兰", "加八角", "1.6"), ("李振海", "加桂皮", "2.2"), ("赵小梅", "加香叶", "0.9"), ("何志强", "加草果", "1.3"), ("刘巧云", "加丁香", "0.4"), ("陆小舟", "加茴香", "1.1"),
        ("孙福来", "加花椒", "2.6"), ("钱玉芬", "加白芷", "1.2"), ("吴大勇", "加良姜", "1.5"), ("郑秀英", "加砂仁", "0.8"), ("方晴", "加肉蔻", "0.7"), ("冯国平", "加甘草", "0.6"), ("陈阿妹", "加山奈", "1.0"), ("褚建军", "加白蔻", "0.9"),
        ("苏晨", "加荜拨", "0.5"), ("沈金花", "加罗汉果", "2.0"), ("卫东", "加干椒", "3.2"), ("罗桂兰", "加老姜", "5.0"), ("蒋文斌", "加大葱", "6.0"), ("韦小玲", "加洋葱", "4.5"), ("杨树根", "加冰糖", "3.0"), ("朱丽华", "加黄酒", "8.0"),
        ("秦有才", "加酱油", "7.5"), ("许春生", "加鸡架", "9.0"), ("吕红", "加筒骨", "9.5"), ("施小军", "加干贝", "1.8"), ("张美珍", "加虾皮", "1.4"), ("丁有福", "加盐", "2.8")]
CN = "一二三四五六七八九十"
def num(i): return CN[i - 1] if i <= 10 else ("十" if i < 20 else CN[i // 10 - 1] + "十") + (CN[i % 10 - 1] if i % 10 else "")
@functools.lru_cache(4)
def page(first=1):
    """seven lines of the ledger, 1080 x 1500"""
    def f(c):
        q = random.Random(first); rect(c, 0, 0, 1080, 1500, skia.Paint(Shader=lin(0, 0, 1080, 1500, [(0, "#eadfc2"), (.5, "#e2d3b0"), (1, "#cdb98f")])))
        for _ in range(46): glow(c, q.uniform(0, 1080), q.uniform(0, 1500), q.uniform(20, 150), "#8a6a3a", q.uniform(.02, .09), blend="mul")          # age and soup stains
        for x in (180, 460, 800): rect(c, x, 0, 2.5, 1500, fill(OLDRED, .45))
        for y in range(180, 1500, 190): rect(c, 0, y, 1080, 2, fill("#5b7a94", .38))
        for x, s in ((112, "号"), (320, "姓名"), (630, "要求"), (912, "欠")): text(c, s, x, 128, "brush", 60, OLDRED, .82, align="c")
        for k in range(7):
            i = first + k; y = 180 + k * 190
            if i > len(ROWS): break
            n, w, p = ROWS[i - 1]; c.save(); c.translate(q.uniform(-4, 4), q.uniform(-5, 5)); c.rotate(q.uniform(-.5, .5)); a = q.uniform(.84, .95)
            text(c, num(i), (112, 118, 120)[len(num(i)) - 1], y + 124 - 4 * (len(num(i)) == 3), "brush", {1: 74, 2: 54, 3: 38}[len(num(i))], INK, a, align="c"); text(c, n, 320, y + 126, "brush", 92, INK, a, align="c"); text(c, w, 630, y + 124, "brush", 88 if len(w) < 4 else 76, INK, a, align="c"); text(c, p, 912, y + 124, "brush", 88, INK, a, align="c"); c.restore()
    return layer(f, 1080, 1500)
def ledger(c, t, o):
    """IN("ledger", focus=1): the lamp finds one line and a pencil runs under it"""
    n = o.get("focus", 1); first = 1 + 7 * ((n - 1) // 7); k = n - first; z = 1.05 + .03 * t; fy = 180 + k * 190 + 95; c.drawPaint(fill("#0b0705")); c.save(); c.translate(540, 700); c.rotate(-2.2); c.scale(z, z); c.translate(-540, -min(max(fy, 640), 1010)); c.drawImage(page(first), 0, 0, SO)
    u = ease((t - .35) / .55); c.drawRect(skia.Rect.MakeXYWH(20, 182 + k * 190, 1040 * u, 186), skia.Paint(Color=col("#ffd45a", .30), BlendMode=skia.BlendMode.kMultiply)); rect(c, 40, 180 + k * 190 + 168, 1000 * u, 7, fill(OLDRED, .85)); c.restore()
    glow(c, 540, 380 + k * 40, 900, "#ffcf86", .16); vig(c, .85); c.drawRect(skia.Rect.MakeXYWH(0, 1230, 1080, 690), skia.Paint(Shader=lin(0, 1230, 0, 1325, [(0, ("#0b0705", 0)), (1, "#0b0705")])))          # the caption never lies on a written line
INS = dict(ledger=ledger)
