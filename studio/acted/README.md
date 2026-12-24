# How the acted episodes are made

The portrait version of 末班车守则 is in `lasttrain/episodes`. The acted version, where people move through real scenes, goes in `lasttrain/acted`.

Working files go in `build/work` (not in git). Only one of the two big programs fits in memory at a time: stop `gen.py` before starting `faces.py` or `enc.py`.

1. **Directions.** One or two sentences per shot: who, where, what they do (`directions/ep01.json`). `enc.py FILE.json` turns them into what the video model reads.
2. **Staging.** `gen.py` films nine frames of each shot from text alone, at 480x832. It is good at blocking: two people on a bench, a hand on a collar. Make two or three takes and pick one.
3. **Faces.** `faces.py` cleans the picked frame and redraws each face as the right cast member (`ep01_faces.py`). The results are in `start/`.
4. **Filming.** `gen.py` again, now starting from that picture (`ep01_clips.py`). `python -m lasttrain.acted plan 1` says how many frames every shot needs. Allow 3 to 7 minutes a clip on four processor cores.
5. **Takes.** Look at every clip. `ep01_takes.py` lists the chosen ones, keeps only their good frames, grades them and puts them in `lasttrain/assets/acted/ep01`.
6. **Episode.** `python -m lasttrain.acted film 1`

What to write in a direction: say what the face does ("serious, lips closed, nobody laughs"), or people smile. Say "bare fist", not "hammers", or a hammer appears. Say "plain black phone", or a brand logo appears.

Models: FastWan2.2-TI2V-5B-FullAttn (Apache 2.0), umt5-xxl (Apache 2.0), taew2_2 decoder (MIT), RealVisXL Lightning with IP-Adapter for faces.
