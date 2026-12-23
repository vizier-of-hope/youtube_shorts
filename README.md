# 《23:59的我》 · Me at 23:59

A 30-episode Mandarin suspense micro-drama for YouTube Shorts, TikTok and Douyin. Each episode is one day of a 30-day countdown.

> The night she moves in with her boyfriend, Lin Wan gets a message at 23:59 from her own account: **"You have 30 days left. Don't tell anyone."**

| | |
|---|---|
| `episodes/ep01.mp4` … `ep30.mp4` | Finished videos: 1080×1920, 30 fps, H.264 + AAC, Chinese captions burned in |
| `episodes/subtitles/` | Chinese and English `.srt` for every episode |
| `covers/ep01.jpg` … `ep30.jpg` | Cover images; the title stays inside the centre 3:4 crop used on profile grids |
| `posts.csv` | Per episode: caption with hashtags, a comment to pin, and Shorts title and description |

## Posting

1. Upload in order. Every episode ends on a hook that the next one picks up, so put them in a playlist or 合集.
2. Copy the caption and pinned comment from `posts.csv`, and set the matching cover.
3. On YouTube, add `epNN.en.srt` as English subtitles to reach viewers outside China.
4. **Turn on the "AI-generated" label.** The voices are synthetic and the pictures are drawn by code.
5. **Douyin and other mainland platforms:** serialized micro-dramas can need registration (微短剧备案) before release. Check the platform's current rules first.

Episodes run just over a minute because TikTok's creator payouts have required videos longer than one minute. Check the current terms for your region.

## Editing and re-rendering

The whole series is plain text in `story/part1.py` to `part3.py`. Each line holds the Chinese, the English subtitle, and the shot.

```python
Y("你的头发，怎么在门口？", "Why is your hair by the door?", e="cold", bg="corridor", glare=1), FX("heart"),
```

Run the setup once. It fetches the models and fonts (about 450 MB) plus Python packages. You also need `ffmpeg`; on Linux, install `libegl1 libgl1 libgles2` too.

```bash
./setup.sh
```

Render one or more episodes. Changed lines are re-voiced automatically.

```bash
.venv/bin/python -m engine.film 1 2 3
```

Rebuild the covers and `posts.csv`.

```bash
.venv/bin/python -m engine.publish
```

Check every voice line against the script with speech recognition.

```bash
.venv/bin/python -m engine.qa_voice
```

| File | Role |
|---|---|
| `engine/dsl.py` | Screenplay vocabulary |
| `engine/tts.py` | Voice casting and synthesis |
| `engine/portrait.py`, `figures.py`, `scenes.py`, `inserts.py`, `ui.py` | Characters, locations, props, phone screens |
| `engine/audio.py` | Synthesized score, sound effects and mix (−14 LUFS) |
| `engine/film.py` | Timeline, captions, encoding |

## Rights

- Story, artwork, music and sound effects are original to this project. No stock footage, samples or licensed songs are used.
- Voices: [Kokoro-82M](https://github.com/hexgrad/kokoro), Apache-2.0. Speech check: Whisper small, MIT.
- Fonts: Noto Sans SC, Noto Serif SC, Ma Shan Zheng, JetBrains Mono, all SIL Open Font License.
- The story is fiction. Episode 30 closes with real mainland China helplines: 110 (police) and 12338 (women's rights).
