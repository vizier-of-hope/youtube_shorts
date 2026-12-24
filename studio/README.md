# studio

Makes the photos in `assets/photo/`. You only need this to recast someone or reshoot a location: rendering episodes uses the finished files.

Everything runs locally on open models, on a CPU if need be (about a minute a picture on four cores). No photo of a real person goes in at any point: each face starts from a text description in `cast.py`.

| Step | File | Model | Licence |
|---|---|---|---|
| 1. Generate people, places, props | `pictures.py`, prompts in `cast.py` | RealVisXL V5.0 Lightning | CreativeML OpenRAIL++ |
| 1b. Put the cast's own faces into staged scenes | `pictures.py face` | [IP-Adapter](https://huggingface.co/h94/IP-Adapter) plus-face for SDXL, with its CLIP ViT-H encoder | Apache-2.0 |
| 2. Act: expressions, mouth shapes, blinks from one photo | `acting.py`, `expressions.py` | LivePortrait | MIT |
| 3. Upscale, cut out, split mouth and eyelid layers | `pack.py`, `finish.py` | Real-ESRGAN (BSD-3), MediaPipe (Apache-2.0) | |

Put the models in `$STUDIO/models` (default `build/studio/models`): `rv/` ([SG161222/RealVisXL_V5.0_Lightning](https://huggingface.co/SG161222/RealVisXL_V5.0_Lightning)), `vae/` ([madebyollin/sdxl-vae-fp16-fix](https://huggingface.co/madebyollin/sdxl-vae-fp16-fix)), `ip/` (from h94/IP-Adapter: `sdxl_models/ip-adapter-plus-face_sdxl_vit-h.safetensors` and `models/image_encoder/`), `lp/` (LivePortrait code plus `pretrained_weights/liveportrait`), `sr/realesr-general-x4v3.pth`, `mp/face_landmarker.task` and `mp/selfie_multiclass_256x256.tflite`. 

What the film adds itself, on top of a plain photo: the hair in the door gap and on the floor, the ring engraving, phone and recorder screens, the seat measurement, the insurance papers, the reflections in the dark phone and the rear-view mirror (`engine/inserts.py`), the door plate and the security-camera look (`engine/scenes.py`). Two props are crops of a wider picture (`box`, `ring_in`) and one had a stray mug painted out (`plant`). The door goes in with `pack.py places door FILE.png`.

LivePortrait's own demo uses InsightFace detection models that are licensed for non-commercial use only; this pipeline does not use them.
