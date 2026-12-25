# How the acted episodes are made

The portrait version of 末班车守则 is in `lasttrain/episodes`. The acted version, where people move through real scenes, goes in `lasttrain/acted`.

Working files go in `build/work` (not in git). Only one big program fits in memory at a time: stop `gen8.py` before starting `faces.py` or `enc.py`.

1. **Directions.** One or two sentences per shot: who, where, what they do (`directions/ep01.json`). `enc.py FILE.json` turns them into what the video model reads.
2. **Staging.** `gen8.py` films nine frames of each shot from text alone, at 704x1280 (directions starting with `F_`). Make two takes and pick one.
3. **Pictures.** `faces.py` cleans the picked frame and redraws each face as the right cast member (`ep01_faces.py`). Then look for garbled signs, stickers and logos and paint them out with `unsign.py`; `spots.py` removes specks from skin. The results are in `start/`.
4. **Rehearsal.** `ep01_clips.py daily` films every shot small (480x832) from its start picture, about 5 minutes a clip. Look at each with `strip.py` and try another seed or simpler words when hands, faces or doors go wrong.
5. **Filming.** `ep01_clips.py final NAME:SEED ..` enlarges an approved rehearsal and films the last step at 704x1280, about 10 minutes a clip. The action stays the same; faces, hands and cloth become sharp.
6. **Takes.** `ep01_takes.py` puts the chosen takes in `lasttrain/assets/acted/ep01` at full size. Do not shrink them: that made the first version soft.
7. **Episode.** `python -m lasttrain.acted plan 1` says how many frames each shot needs; `python -m lasttrain.acted film 1` builds it.

`gen8.py` runs the video model in 8 bit (`wq.py`), four times faster on processors without 16-bit matrix units. `balance.py` measures the numbers it needs (`sm.pt`) once. `gen.py` is the older 16-bit version for processors that have those units.

The train rushing past a station (`passby.py`) is not filmed by the model, which smears fast sideways movement. It is a staged carriage picture with a platform picture moved behind the glass, with motion blur.

What to write in a direction:

- One simple, calm action. Say that hands and arms stay where they are, or they melt.
- Say what the face does ("serious, lips closed"), or people smile.
- "Steady even white light, still camera". Words like "flicker" make the whole picture flash red.
- "Natural colours, soft contrast, sharp detail, realistic film", not "cinematic thriller".
- "Bare fist", not "hammers", or a hammer appears. "Plain black phone", or a brand logo appears.

Models: FastWan2.2-TI2V-5B-FullAttn (Apache 2.0), umt5-xxl (Apache 2.0), taew2_2 decoder (MIT), RealVisXL Lightning with IP-Adapter for faces.
