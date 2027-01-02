# 《末班车守则》 · Rules of the Last Train

A 30-episode Mandarin suspense micro-drama for YouTube Shorts, TikTok and Douyin. One night, one train, seven passengers.

> A sheet of rules is taped to the train door. Rule one: **"There are only six people on this train."** Jiang Yu counts seven. The small print at the bottom says one of the rules is false.

Viewers get a puzzle to argue about in the comments: which rule is the lie, who the extra passenger is, and who first said "it's only the wind". Every answer is planted before it is revealed.

| | |
|---|---|
| `episodes/ep01.mp4` … `ep30.mp4` | Finished videos: 1080×1920, 30 fps, H.264 + AAC, Chinese captions burned in |
| `episodes/subtitles/` | Chinese and English `.srt` for every episode |
| `acted/ep01.mp4` to `ep22.mp4` | The first twenty-two episodes as full drama: people move through real scenes (1080×1920, 24 fps), with subtitles in `acted/subtitles/`. Post these in place of the portrait versions |
| `covers/ep01.jpg` … `ep30.jpg` | Cover images |
| `posts.csv` | Per episode: caption with hashtags, a comment to pin, and Shorts title and description |

Post it the same way as the first series (see the [main README](../README.md#posting)), including the **"AI-generated" label**. Don't pin a comment that gives away the ending: episodes 9, 11, 24 and 30 turn the story over.

## Editing and re-rendering

The screenplay is plain text in `story1.py` to `story3.py`. After `./setup.sh` in the main folder:

```bash
.venv/bin/python -m lasttrain.film 1 2 3
```

```bash
.venv/bin/python -m lasttrain.publish
```

`python -m lasttrain.film --audio 1 2 3` replaces only the sound of finished episodes.

| File | Role |
|---|---|
| `dsl.py`, `story1.py` – `story3.py` | Screenplay |
| `cast.py` | The written descriptions every person, place, scene and prop was generated from |
| `assets/` | The cast (every expression, mouth shape and blink), places, scenes and props |
| `voices.py`, `sound.py` | Voice casting; sound effects and score |
| `look.py`, `props.py`, `screens.py`, `film.py` | Train look, close-ups, screens, timeline |

The cast does not exist, and no photo of a real person was used. Models, voices, fonts and licences are the same as in the main README. The story is fiction; episode 30 closes with the real mainland China emergency numbers 110 (police) and 120 (ambulance).

`python -m lasttrain.acted film 1 2` builds the acted episodes from the clips in `assets/acted`. How the clips are made is in [`studio/acted`](../studio/acted/README.md).
