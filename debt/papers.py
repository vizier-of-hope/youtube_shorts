"""The other documents of the story, drawn so that they can be read on a phone. IN("news"), IN("news", focus=1): focus 1, 2, .. marks a line."""
import functools, random
from engine.gfx import *
from engine.scenes import vig
from debt.inserts import INK, OLDRED, INS
RED = "#c0281c"; GREY = "#4a4a4a"

def paper(c, w, h, seed=1, a="#f1ece0", b="#d9cfb8", stains=18):
    q = random.Random(seed); rect(c, 0, 0, w, h, skia.Paint(Shader=lin(0, 0, w, h, [(0, a), (1, b)])))
    for _ in range(stains): glow(c, q.uniform(0, w), q.uniform(0, h), q.uniform(20, 160), "#8a6a3a", q.uniform(.02, .07), blend="mul")
    for x in (w * .5,): rect(c, x, 0, 2, h, fill("#000000", .05))
    rect(c, 0, h * .5, w, 2, fill("#000000", .05))
def stamp(c, x, y, r, top, mid="★", a=.78):
    """a round red company seal: the name runs around the edge"""
    c.save(); c.translate(x, y); c.rotate(-9); circ(c, 0, 0, r, fill(RED, a, stroke=7)); text(c, mid, 0, r * .2, "black", r * .62, RED, a, align="c")
    for i, ch in enumerate(top): g = -58 + 116 * (i + .5) / len(top); c.save(); c.rotate(g * 1.5); text(c, ch, 0, -r * .70, "black", r * .25, RED, a, align="c"); c.restore()
    c.restore()
def thumb(c, x, y, a=.6):
    """a fingerprint in red ink"""
    c.save(); c.translate(x, y); c.rotate(12)
    for i in range(1, 8): c.drawOval(skia.Rect.MakeLTRB(-6 * i, -8 * i, 6 * i, 8 * i), fill(RED, a, stroke=3.2))
    c.restore()

D = {}
def doc(name, w=960, h=1240, marks=(), **k):
    def deco(f): D[name] = (f, w, h, marks, k); return f
    return deco
def T(c, s, x, y, font, sz, colr=INK, a=.92, align="l"): text(c, s, x, y, font, sz, colr, a, align=align)

@doc("iou", marks=((70, 905, 820, 96),), a="#fbfaf5", b="#e9e4d6", stains=6)
def _iou(c):
    T(c, "借 款 协 议", 480, 160, "black", 82, "#222222", align="c")
    for i, s in enumerate(("今借到 苏建业 人民币", "叁拾万元整（300000元）。", "以“苏记面馆”店铺作抵押，", "到期不还，店铺归苏建业所有。")): T(c, s, 90, 310 + i * 92, "med", 56, "#2a2a2a")
    T(c, "借款单位：苏记面馆", 90, 730, "med", 50, "#2a2a2a"); T(c, "二〇一三年 五月 六日", 90, 815, "med", 50, "#2a2a2a")
    T(c, "统一社会信用代码：92330104MA2X", 90, 970, "med", 46, "#2a2a2a"); stamp(c, 720, 760, 135, "苏记面馆专用章")
@doc("dates", marks=())
def _dates(c):
    for i in range(9): y = 110 + i * 126; rect(c, 60, y + 40, 840, 2, fill("#5b7a94", .4)); T(c, f"{('一二三四五六七八九')[i]}", 110, y + 16, "brush", 62, OLDRED, align="c"); T(c, ("韩屹", "王素兰", "李振海", "赵小梅", "何志强", "刘巧云", "陆小舟", "孙福来", "钱玉芬")[i], 180, y + 18, "brush", 70); T(c, "2009.1.18", 540, y + 18, "brush", 74, RED)
@doc("shoes", marks=((60, 560, 840, 150),))
def _shoes(c):
    for i, (n, w, p) in enumerate((("李振海", "加桂皮", "2.2"), ("赵小梅", "加香叶", "0.9"), ("何志强", "加草果", "1.3"))): y = 170 + i * 150; T(c, n, 80, y, "brush", 86); T(c, w, 420, y, "brush", 80); T(c, p, 780, y, "brush", 84); rect(c, 60, y + 46, 840, 2, fill("#5b7a94", .4))
    T(c, "借棉鞋 三双", 480, 668, "brush", 118, OLDRED, align="c"); T(c, "（不用还了）", 480, 800, "brush", 74, INK, .7, align="c")
@doc("cut", marks=())
def _cut(c):
    for i, (k, n, w, p) in enumerate((("二十七", "施小军", "加干贝", "1.8"), ("二十八", "张美珍", "加虾皮", "1.4"), ("二十九", "丁有福", "加盐", "2.8"))): y = 210 + i * 180; T(c, k, 130, y, "brush", 58, align="c"); T(c, n, 240, y, "brush", 88); T(c, w, 520, y, "brush", 82); T(c, p, 780, y, "brush", 84); rect(c, 60, y + 56, 840, 2, fill("#5b7a94", .4))
    rect(c, 0, 700, 960, 150, fill("#1a0f09")); rect(c, 0, 700, 960, 14, skia.Paint(Shader=lin(0, 700, 0, 714, [(0, ("#000000", .5)), (1, ("#000000", 0))])))          # the strip that is gone: the table shows through
    rect(c, 0, 696, 960, 4, fill("#fffaf0", .9)); rect(c, 0, 850, 960, 4, fill("#fffaf0", .9)); T(c, "三十", 130, 800, "brush", 58, "#f2c14e", .55, align="c")
@doc("news", marks=((60, 905, 840, 110),), a="#e4dfd2", b="#c9c0aa", stains=26)
def _news(c):
    T(c, "江城晚报", 480, 140, "serif", 108, "#1c1c1c", align="c"); rect(c, 60, 170, 840, 4, fill("#1c1c1c", .8)); T(c, "2009年1月19日  星期一  农历腊月廿四", 480, 222, "med", 34, GREY, align="c"); rect(c, 60, 244, 840, 2, fill("#1c1c1c", .8))
    T(c, "东门市场昨晚失火", 480, 372, "serif", 100, "#141414", align="c")
    for i, s in enumerate(("昨晚九时许，东门市场突发大火。", "所幸无人死亡，全体人员已从市场", "大门安全撤离。经查，火灾系一名", "摊主违规使用电炉所致。")): T(c, s, 480, 500 + i * 82, "med", 50, "#262626", align="c")
    rect(c, 60, 850, 840, 2, fill("#1c1c1c", .5)); T(c, "现场证人：苏长庚", 480, 984, "serif", 74, "#141414", align="c"); T(c, "（已签字确认）", 480, 1080, "med", 46, GREY, align="c")
@doc("motto", h=1100, marks=((90, 440, 780, 190),))
def _motto(c): T(c, "账对了", 480, 360, "brush", 170, align="c"); T(c, "汤就对了", 480, 590, "brush", 170, OLDRED, align="c"); T(c, "—— 苏长庚", 860, 800, "brush", 70, INK, .75, align="r")
@doc("note", h=1100, marks=((70, 370, 820, 300),), stains=30)
def _note(c): T(c, "老马：", 90, 300, "brush", 120); T(c, "想学，你跟我说", 90, 480, "brush", 112); T(c, "一声就行。", 90, 640, "brush", 112); T(c, "长庚", 860, 860, "brush", 96, INK, .8, align="r")
@doc("notice", marks=((90, 700, 780, 150),), a="#fbfaf5", b="#e6e0d0", stains=5)
def _notice(c):
    rect(c, 40, 40, 880, 1160, fill(RED, .8, stroke=6)); T(c, "拆 除 通 知", 480, 230, "black", 112, RED, align="c")
    for i, s in enumerate(("苏记面馆：", "你处房屋已列入改造范围，", "请于规定期限内搬离。")): T(c, s, 110, 400 + i * 96, "med", 56, "#262626")
    T(c, "限期：三天", 480, 812, "black", 110, "#141414", align="c"); T(c, "文昌置业", 830, 1010, "med", 52, "#262626", align="r"); stamp(c, 700, 1000, 105, "文昌置业有限公司")
@doc("receipt", marks=((60, 395, 840, 180), (60, 800, 840, 100)))
def _receipt(c):
    T(c, "收  据", 480, 170, "serif", 108, "#222222", align="c"); T(c, "今收到人民币 捌万元整", 90, 320, "brush", 78)
    T(c, "本人证明：当晚市场大门", 90, 460, "brush", 72); T(c, "没有上锁。", 90, 552, "brush", 72); T(c, "签字：苏长庚", 90, 720, "brush", 92); T(c, "2009年1月21日", 90, 880, "brush", 80); thumb(c, 700, 690); T(c, "80000", 90, 1080, "brush", 120, OLDRED)
@doc("liar", h=1000, marks=(), a="#f6f1e4", b="#e2d8c0", stains=8)
def _liar(c): T(c, "骗 子", 480, 610, "brush", 330, RED, align="c")
@doc("bill", marks=((60, 640, 840, 130),), a="#f7f8f6", b="#dfe3de", stains=8)
def _bill(c):
    T(c, "江城儿童医院", 480, 150, "black", 74, "#1f3b57", align="c"); T(c, "住院费用清单", 480, 250, "med", 58, "#333333", align="c"); rect(c, 60, 290, 840, 3, fill("#1f3b57", .6))
    for i, s in enumerate(("姓名：苏棠        年龄：10岁", "手术：先天性心脏病修补术", "日期：2009年1月22日")): T(c, s, 90, 400 + i * 88, "med", 54, "#2a2a2a")
    T(c, "合计：80000元", 90, 732, "black", 86, "#141414"); T(c, "已 付 清", 690, 960, "black", 100, RED, .75, align="c")
@doc("report", marks=((60, 560, 840, 220),), a="#fbfaf5", b="#e3ddcc", stains=8)
def _report(c):
    T(c, "火灾事故认定书", 480, 180, "black", 94, "#1c1c1c", align="c"); rect(c, 60, 230, 840, 4, fill(RED, .8))
    for i, s in enumerate(("地点：东门市场", "起火时间：21时05分", "", "起火原因：19号摊摊主", "罗桂兰 使用电炉不慎", "", "人员死亡：0")): T(c, s, 90, 350 + i * 100, "med", 62, "#262626")
    stamp(c, 730, 1040, 120, "江城消防大队")
@doc("slip", h=1000, marks=((60, 540, 840, 230),), a="#f3e9c9", b="#dcc997", stains=26)
def _slip(c):
    T(c, "停 电 通 知", 480, 170, "black", 100, "#1c1c1c", align="c"); rect(c, 60, 210, 840, 3, fill("#1c1c1c", .6)); T(c, "东门市场  19号摊", 90, 330, "med", 66, "#262626"); T(c, "户主：罗桂兰", 90, 440, "med", 66, "#262626")
    T(c, "因欠费，已于2009年1月18日", 90, 610, "med", 58, "#262626"); T(c, "下午 6 时整 断电。", 90, 720, "black", 84, "#141414"); stamp(c, 760, 850, 100, "江城供电所")
def _row(c, y, struck=0.0):
    T(c, "三十", 74, y + 92, "brush", 46, align="c"); T(c, "苏长庚", 128, y + 96, "brush", 74); T(c, "欠 罗桂兰", 372, y + 96, "brush", 66); T(c, "一句实话", 684, y + 96, "brush", 64, OLDRED)
@doc("strip", h=1100, marks=((116, 700, 246, 150), (362, 700, 306, 150), (670, 700, 282, 150)))
def _strip(c):
    for i, (k, n, w, p) in enumerate((("二十七", "施小军", "加干贝", "1.8"), ("二十八", "张美珍", "加虾皮", "1.4"), ("二十九", "丁有福", "加盐", "2.8"))): y = 210 + i * 180; T(c, k, 100, y, "brush", 52, align="c"); T(c, n, 200, y, "brush", 86); T(c, w, 500, y, "brush", 80); T(c, p, 780, y, "brush", 84); rect(c, 60, y + 56, 840, 2, fill("#5b7a94", .4))
    rect(c, 0, 700, 960, 150, skia.Paint(Shader=lin(0, 700, 960, 850, [(0, "#efe6cc"), (1, "#ddcfa9")]))); rect(c, 0, 699, 960, 2.5, fill("#5a4326", .65)); rect(c, 0, 850, 960, 2.5, fill("#5a4326", .65)); _row(c, 700)
@doc("letter", h=1160, marks=(), stains=34)
def _letter(c):
    for i, s in enumerate(("桂兰：", "火，不是你放的。", "炉子，是冷的。", "我收了他们八万块，", "小棠要做手术。", "我天天想告诉你，", "天天不敢。")): T(c, s, 100, 190 + i * 142, "brush", 92 if i else 104, OLDRED if i in (1, 2) else INK)
@doc("tellnot", h=900, marks=((90, 460, 780, 170),))
def _tellnot(c): T(c, "十六", 110, 270, "brush", 60, align="c"); T(c, "苏晨", 210, 272, "brush", 96); T(c, "加荜拨", 480, 270, "brush", 86); T(c, "0.5", 780, 272, "brush", 88); rect(c, 60, 330, 840, 2, fill("#5b7a94", .4)); T(c, "别告诉他爸。", 480, 590, "brush", 128, OLDRED, align="c")
@doc("verdict", marks=(), a="#e9e5da", b="#cfc7b4", stains=16)
def _verdict(c):
    T(c, "江城晚报", 480, 140, "serif", 108, "#1c1c1c", align="c"); rect(c, 60, 170, 840, 4, fill("#1c1c1c", .8)); T(c, "东门市场失火案宣判", 480, 330, "serif", 86, "#141414", align="c"); T(c, "十七年前的真相大白", 480, 430, "med", 52, GREY, align="c")
    for i, (n, y) in enumerate((("贺文昌", "十四年"), ("苏建业", "七年"))): T(c, n, 120, 640 + i * 170, "serif", 100, "#141414"); T(c, y, 850, 640 + i * 170, "black", 110, RED, align="r")
    T(c, "摊主罗桂兰 恢复名誉", 480, 1010, "serif", 74, "#141414", align="c")
@doc("newbook", h=1100, marks=((60, 330, 840, 150), (60, 510, 840, 150)), a="#fbf7ea", b="#ece2c8", stains=4)
def _newbook(c):
    for x, s in ((110, "号"), (330, "姓名"), (700, "欠")): T(c, s, x, 230, "brush", 66, OLDRED, align="c")
    for i in range(5): rect(c, 60, 300 + i * 180, 840, 2, fill("#5b7a94", .4))
    T(c, "一", 110, 430, "brush", 80, align="c"); T(c, "小朋友", 200, 432, "brush", 96); T(c, "一碗面", 700, 432, "brush", 96, align="c"); T(c, "二", 110, 612, "brush", 80, align="c"); T(c, "陆小舟", 200, 614, "brush", 100); T(c, "一辈子", 700, 614, "brush", 104, OLDRED, align="c")

@functools.lru_cache(4)
def sheet(name):
    f, w, h, m, k = D[name]
    def g(c): paper(c, w, h, sum(map(ord, name)), **k); f(c)
    return layer(g, w, h)
def show(name, c, t, o):
    """the sheet lies on the dark table under the lamp; the camera drifts in; a marked line gets a stroke of yellow and a red line under it"""
    f, w, h, marks, _ = D[name]; n = o.get("focus", 0); m = marks[min(n, len(marks)) - 1] if n and marks else None; z = (1.0 if not m else 1.08) + .025 * t; z = min(z, 485 / max(m[0] + m[2] - w / 2, w / 2 - m[0])) if m else z;          # a marked line never touches the edge of the picture
    c.drawPaint(fill("#120a06")); glow(c, 540, 700, 900, "#ffb65a", .10)
    cy = 700 if h > 1150 else 740; dy = 0 if not m else max(-160, min(160, h / 2 - (m[1] + m[3] / 2))) * .8
    c.save(); c.translate(540, cy); c.rotate(-1.8 + .15 * t); c.scale(z, z); c.translate(-w / 2, -h / 2 + dy); c.drawRect(skia.Rect.MakeXYWH(14, 20, w, h), skia.Paint(Color=col("#000000", .55), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))); c.drawImage(sheet(name), 0, 0, SO)
    if m: u = ease((t - .25) / .55); c.drawRect(skia.Rect.MakeXYWH(m[0], m[1], m[2] * u, m[3]), skia.Paint(Color=col("#ffd45a", .34), BlendMode=skia.BlendMode.kMultiply)); rect(c, m[0], m[1] + m[3] - 6, m[2] * u, 7, fill(RED, .85))
    if o.get("strike"): u = ease((t - .5) / .6); c.save(); c.rotate(-.6); rect(c, 60, 782, 850 * u, 9, fill(RED, .95)); c.restore()
    c.restore(); glow(c, 540, 480, 900, "#ffcf86", .13); vig(c, .8)
def comment(c, t, o):
    """a phone during the live stream: messages run up, one stays"""
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, 1920, [(0, "#1a1420"), (1, "#08060a")]))); glow(c, 540, 500, 800, "#ffb65a", .10); rrect(c, 60, 360, 300, 84, 42, fill(RED)); text(c, "● 直播中", 210, 418, "black", 44, "#ffffff", align="c"); text(c, "50.3万人", 400, 418, "black", 48, "#ffffff", .9)
    for i, (n, s) in enumerate((("小鱼", "真的假的？？"), ("面馆老街坊", "我认识老苏！"), ("阿杰", "哭了……"), ("北街王姐", "罗婶是好人"))):
        y = 580 + i * 118 - 30 * t; k = min(1, max(0, (y - 62 - 452) / 40)); rrect(c, 60, y - 62, 60 + tw(n + "：" + s, "med", 46), 88, 44, fill("#000000", .42 * k)); text(c, n + "：", 90, y, "med", 46, "#8fd0ff", k); text(c, s, 90 + tw(n + "：", "med", 46), y, "med", 46, "#ffffff", k)          # gone before they reach the badge
    u = ease((t - .35) / .35); y = 1090 + 60 * (1 - u); rrect(c, 60, y - 40, 960, 230, 28, fill("#f2eee4", u)); text(c, "贺文昌", 110, y + 36, "black", 50, RED, u); text(c, "一张废纸。一个死人。", 110, y + 134, "black", 76, "#141414", u); vig(c, .5)
INS.update({n: functools.partial(show, n) for n in D}, comment=comment)
