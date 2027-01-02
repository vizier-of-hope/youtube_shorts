# How the acted episodes are made

The portrait version of 末班车守则 is in `lasttrain/episodes`. The acted version, where people move through real scenes, goes in `lasttrain/acted`.

Working files go in `build/work` (not in git). Only one big program fits in memory at a time: stop `gen8.py` before starting `faces.py` or `enc.py`.

1. **Directions.** One or two sentences per shot: who, where, what they do (`directions/ep01.json`). `enc.py FILE.json` turns them into what the video model reads.
2. **Staging.** `gen8.py` films nine frames of each shot from text alone, at 704x1280 (directions starting with `F_`). Make two takes and pick one.
3. **Pictures.** `faces.py` cleans the picked frame and redraws each face as the right cast member (`ep01_faces.py`). Then look for garbled signs, stickers and logos and paint them out with `unsign.py`; `spots.py` removes specks from skin. The results are in `start/`.
4. **Rehearsal.** `ep01_clips.py daily` films every shot small (480x832) from its start picture, about 5 minutes a clip. Look at each with `strip.py` and `look.py` and try another seed or simpler words when hands, faces or doors go wrong.
5. **Filming.** `ep01_clips.py final NAME:SEED ..` enlarges an approved rehearsal and films the last step at 704x1280, about 10 minutes a clip. The action stays the same; faces, hands and cloth become sharp.
6. **Faces.** The quick decoder that turns the model's output into pictures smears a face for a few frames whenever the head moves. `fullface.py SHOT ..` develops just the face windows (`directions/ep01_faces.json`) again with the full decoder, 5 to 15 minutes a shot, and `blend.py SHOT ..` blends them in. Check a take at full size over eight consecutive frames of the busiest movement; single frames hide this fault (`busy.py` finds and shows them, `grid.py` helps to place the windows). Never run it beside `gen8.py`: they slow each other down four times. If cloth or limbs come apart in the rehearsal too, the full decoder cannot help; film again from a closer picture.
7. **Retouching.** Small slips are quicker to fix than to film again. `vfix.py` repairs garbled signs, draws the emergency-handle notice and turns a moustache back into skin; it makes the repair once and lets it follow the camera (`directions/ep02_signs.json`). `ep02_fixes/` holds episode 2's blackout and its one-off repairs. `ep01_fixes/` has the ones for episode 1: a handbag that turned brown, a moustache on a clean-shaven man, a dark tuft behind a cap, an uneven loudspeaker grille. For episode 3 all corrections are small functions on the finished frames, one line per shot, in `ep03_grade.py`: gibberish letters taken off signs, grey streaks out of black hair, the surveillance picture in black and white, and the last tear, which is taken off the cheek and drawn again so that it runs. Episode 4 adds two ways to change only the hair (`ep04_grade.py`): `tracked` lets a hand-drawn outline follow the head, and `keyed` takes the outline at several moments when the head turns and the hair does not follow it. Choosing hair by colour alone paints grey patches on foreheads and necks. Episode 5's corrections are in `ep05_grade.py`: a broken phone whose screen stutters and dies (`dying`), a slow camera move for a scene that stands still (`push`), wet ink that follows the fingers (`ink`), a red train painted blue (`bluetrain`), and a stranger behind a braid who is replaced by the empty seat of the first frame (`emptyseat`).
8. **Takes.** `need.py 1` lists how many frames each shot lasts in the edit, and `ready.py` cuts the chosen takes (`directions/ep01_takes.json`) to that length into `lasttrain/assets/acted/ep01`. It starts at frame 8, because the first frames are still the softer start picture, and hides the few missing frames at the stillest moments. Do not shrink the takes: that made the first version soft.
9. **Episode.** `python -m lasttrain.acted plan 1` says how many frames each shot needs (film 5 or more extra); `python -m lasttrain.acted film 1` builds it.
10. **Last look.** `glitch.py` lists frames that differ from both neighbours, which finds one-frame faults. Look at the first few it names; passing lights and camera shakes are normal.

`gen8.py` runs the video model in 8 bit (`wq.py`), four times faster on processors without 16-bit matrix units. `balance.py` measures the numbers it needs (`sm.pt`) once. `gen.py` is the older 16-bit version for processors that have those units.

The train rushing past a station (`passby.py`) is not filmed by the model, which smears fast sideways movement. It is a staged carriage picture with a platform picture moved behind the glass, with motion blur.

What to write in a direction:

- One simple, calm action. Say that hands and arms stay where they are, or they melt.
- Say what the face does ("serious, lips closed"), or people smile.
- "Steady even white light, still camera". Words like "flicker" make the whole picture flash red.
- "Natural colours, soft contrast, sharp detail, realistic film", not "cinematic thriller".
- Compare the hair and the coat with the other shots of the same person. A lamp behind black hair turns it brown or grey.
- When a head moves, look at what it uncovers. Somebody may be sitting there.
- Look at the start picture brightened three times. A dark blur behind an actor, such as a reflection in a window, becomes a stranger once it moves. Paint it out first.
- A fist that beats on something loses its fingers. Press it against the thing, keep the arm still and let the face do the shouting.
- For two short shouts write "the mouth opens wide, the lips meet, the mouth opens wide again", or there is one long open mouth.
- For a stare write "wide open eyes stare steadily, like a portrait". Naming a blink gives three of them.
- Banknotes come out as dollars. `ep06_grade.py` turns them into red 100-yuan notes.
- A watch dial changes its hands and grows letters in every take. `ep07_watch.py` animates the retouched still instead: ticking second hand, breathing arm, slow push in.
- A raised arm dissolves as soon as the mouth has to open wide. Ask for a whisper and say that arm, fist and watch stay still.
- When the train stands still, nothing may pass the window. `ep07_grade.py` keeps one calm window for the whole shot (`stillwindow`) and makes signs plain (`flat`).
- Check the clock in the corner and every spoken time against the story: `CLOCK("01:02")` changes the corner, `said=` ties the timer to the spoken minutes.
- "Bare fist", not "hammers", or a hammer appears. "Plain black phone", or a brand logo appears.
- Paper in a hand stays blank in the start picture and still gets scribbles in the final take. `ep08_print.py` follows the outline of the paper, lays clean old paper over it and prints on that, behind the fingers. `ep08_ticket.py` animates the close-up of a handwritten ticket from a still.
- When the story counts the passengers, look into the far end of the carriage and behind every collar. `ep08_grade.py` tightens the frame (`closer`) or turns strangers into the wall next to them (`aisle`).
- Black hair turns brown as soon as an actor moves. Correct it in two zones (`two`): the crown completely, the fringe and the sides only where the pixels are brown and not skin or ceiling.
- A wide shot of all passengers brings a crowd at the far end. `ep08_count.py` shows one face per passenger instead, seven frames each, with a tick for each.

Models: FastWan2.2-TI2V-5B-FullAttn (Apache 2.0), umt5-xxl (Apache 2.0), taew2_2 decoder (MIT), RealVisXL Lightning with IP-Adapter for faces.
- A filmed close-up of hands can burn out into flat white patches. `still()` in `ep09_grade.py` uses the start picture itself instead, with a slow push in and a little sway of the hand held camera.
- Check hair cut and fringe from shot to shot before filming, not only hair colour. In episode 9 the opening shot had to be made again for that reason (`ep09_home.py`).
- A correction of dark hair must end softly at the neck, or the coat gets a horizontal edge (`ep09_line.py`).
- An empty hanging strap turns into a clock face in the final take, and a dark window behind an old man into a second head: `hoop` and `night` in `ep09_grade.py`.
- A made-up sign on a wall is best erased, not painted over: `erase()` in `ep10_grade.py` follows the wall and lets the bare wall around the sign flow over it, seams and light included.
- Loose hairs across the forehead turn into a grid of lines and pink spots on a monitor into lettering. Take both out of the start picture before the rehearsal (`ep10_fix.py`).
- Look at every mouth large before a close-up is accepted (`mouthzoom.py`): on a contact sheet gappy teeth look fine. A smaller mouth movement and a sentence about even upper teeth in the direction of the final step cure it.
- A mouth that is wide open in the start picture stays open for the whole take. Start a shout from a half open mouth.
- Light from straight above draws a moustache under a nose; lighten the upper lip in the start picture (`lift()` in `ep11_fix.py`).
- Brass straps, brown roots on a moving head, a violet cast on skin and clouds on an empty wall are cured by `steel()`, `keyed()`, `noviolet()` and `calm()` in `ep11_grade.py`.
- A ride through a tunnel needs a direction that names the camera ("the camera moves forward very fast along the rails, lamps rush toward the camera"), or the picture stands still.

**Teeth and photos (episode 11).** If a new seed and better wording still leave uneven teeth in an extreme close-up, `teeth()` in `ep11_grade.py` softens only what is hardly red between the lips and puts it in shadow; give it a box around the mouth alone. Drawn pages (statements, chat heads) take their photos from `lasttrain/assets/acted/id/`, made by `idphotos.py` with the cut-out model in `matte.py`, so that they show the acted cast and not the portrait cast.

**Lessons of episode 12.** "Candle" always brings flames (use the start picture with a slow push instead, `push()`); a "phone at the ear" becomes an old receiver unless it is called a thin flat smartphone; phone screens grow logos (`screen()`). Rough skin in a hard lit close-up turns into a crust as soon as a tear is asked for: smooth the cheek, ask for wet eyes, not for a running tear. When a shot is slowed down, a fast view behind a pole tears: `RAW` in `ep12_clips.py` keeps the filmed pictures there.

**Lessons of episode 13.** `enc.py` skips names it knows: a new direction needs a new name (`_2`). Objects on a floor grow things (ribbon, lettering): `move()` in `ep13_grade.py` is a camera with open shutter on the clean start picture, with `shake()` for an impact and `warn()` for a red warning light. "Lips hardly part" means no speech at all; "one short sentence ... then silent" works. Brown teeth cannot be repaired, only filmed again; a green tint can (`nogreen()`). Hair that turns brown: `blackhair()`; a rain jacket that turns brown: `yellowcoat()`.

**Lessons of episode 14.** Bright reflection lines in a window glide over a face in front of it: take them out of the start picture (`ep14_then.py`). An old face that talks "slowly, almost whispering, the lips meet with every word" twists its mouth; "says one short sentence calmly … his cheeks stay smooth" does not. Asking for tears makes a face twenty years older: film wet eyes and closed lips, then draw the tear with `realtear()`. A full disk cuts files off without stopping the work: count the frames of every take and clip afterwards.

**Lessons of episode 15.** Some things are better drawn than filmed: lamps that die one after another (`lightsout()` in `ep15_grade.py`: darkness grows out of the vanishing point) and a stranger who walks past the camera in the dark (`passer()`: a blurred black outline in front of an emptied window; the filmed one dissolved). A person who turns away at the end loses the face: let the head turn toward the camera and stay. `paleskin()` matches a filmed neck or hand to the actor. States of filmed takes (`.pt`) are removed as soon as the final exists.

**Lessons of episode 16.** Hands that press or push something dissolve: `move()` on the clean start picture and a change of light (`pressed()`, `broken()`, `short()` in `ep16_grade.py`) tell the same. A blue edge light on a face turns into lumpy patches as soon as the face moves: `ep16_rim.py` takes it out of the start picture, on the face only. Look at the mouth in the finished take, not only in the rehearsal: the final can purse the lips and crease the cheeks for half a second. Where the pictures before and after match, `CUT` in `ep16_grade.py` leaves those frames out and the rest is slowed evenly.

**Lessons of episode 17.** Blue light is easier to calm in the finished take than in the start picture: `dull()` in `ep17_grade.py` turns the electric blue on faces, clothes and windows into a dull night blue, picture by picture, and the lumpy patches on a moving cheek go with it. Someone who sobs or trembles while talking gets broken teeth: ask for one short clear sentence and "clean white teeth". Blood on a sleeve is painted into the start picture (`blood()` in `ep17_retouch.py`) and only the camera moves. Dr Shen's short hair holds in "close-up of the face" framing; in medium shots it grows.

**Lessons of episode 18.** A shout holds for about a second, then it turns into a grin: use the first good part forward and back (`andback()` in `ep18_grade.py`) and look at the middle of the finished clip, not only at its start. White streaks that flash over dark hair for a single picture come out with `nostreak()` (the middle value of the neighbours in time, only where the picture is dark). Red stains turn into holes as soon as they move: `move()` on the clean start picture. Look at single pictures of a finished film with `peek.py`; `mouthzoom.py` loads the whole file and runs out of memory beside the generator.

**Lessons of episode 19.** A final starts from the latent picture of its rehearsal (`dd_*.pt`): keep those files until the last final of the episode is done, even when the disk is nearly full. "Talks very quietly, trembling, looks down" smears the mouth in a very close view: ask for open eyes that look beside the camera, one short sentence, then silence. Lamps that go out belong in the grade (`lightsout()` in `ep19_grade.py`), not in the direction. For a shot of one second a slow push on the clean start picture beats a take with wandering reflections.
