"""Voice casting for 第三十笔账. Same model and cache as the other two series."""
from lasttrain.voices import tts
tts.CAST.update(
    su=({"zf_xiaoxiao": .5, "zf_xiaobei": .3, "zf_xiaoyi": .2}, 0.97, 0.965),
    lu=({"zm_yunxi": .7, "zm_yunyang": .3}, 0.98, 0.97),
    han=({"zm_yunyang": .6, "zm_yunxi": .4}, 0.88, 0.90),
    luo=({"zf_xiaoni": .6, "zf_xiaobei": .4}, 0.95, 0.88),
    unc=({"zm_yunxia": .4, "zm_yunjian": .6}, 1.02, 1.0),
    ma=({"zm_yunjian": 1}, 1.0, 0.86),
    guest=({"zm_yunxia": 1}, 1.02, 0.95),
    guest2=({"zf_xiaoni": .7, "zf_xiaoyi": .3}, 1.03, 0.94),
    fang=({"zf_xiaoxiao": .6, "zf_xiaoni": .4}, 0.90, 0.93),
    he=({"zm_yunyang": .8, "zm_yunjian": .2}, 0.80, 0.86),
    ding=({"zm_yunjian": .6, "zm_yunyang": .4}, 0.82, 0.92),
    dad=({"zm_yunjian": .5, "zm_yunxi": .5}, 0.86, 0.92),
    chen=({"zm_yunxi": 1}, 0.97, 1.0),
    kid=({"zf_xiaoyi": 1}, 0.95, 1.16),
    cop=({"zm_yunyang": 1}, 1.0, 0.95))
