"""Voice casting for 第三十笔账. Same model and cache as the other two series."""
from lasttrain.voices import tts
tts.CAST.update(
    su=({"zf_xiaoxiao": .5, "zf_xiaobei": .3, "zf_xiaoyi": .2}, 0.97, 0.965),
    lu=({"zm_yunxi": .7, "zm_yunyang": .3}, 0.98, 0.97),
    han=({"zm_yunyang": .6, "zm_yunxi": .4}, 0.88, 0.90),
    luo=({"zf_xiaoni": .6, "zf_xiaobei": .4}, 0.95, 0.88),
    unc=({"zm_yunxia": .4, "zm_yunjian": .6}, 1.02, 1.0),
    ma=({"zm_yunjian": 1}, 1.0, 0.86),
    guest=({"zm_yunxia": 1}, 1.02, 0.95))
