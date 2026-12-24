"""Generate the photos described in cast.py.
  python studio/pictures.py people [NAME ...] [--take N]       a new take of someone (seed changes with N)
  python studio/pictures.py places|scenes|props|figures [NAME ...] [--take N]
  python studio/pictures.py detail NAME --photo FILE           the 1.5x detail pass that gives real skin texture
  python studio/pictures.py face NAME --photo SCENE.png --at X Y HALF --pose "looking down, dim light" [--strength .5] [--scale .6]
      repaint one face in a staged scene as our actor (NAME, or wan_sleep for eyes closed) and blend it back; X Y HALF: centre and half-size of the face area in pixels
Results land in $STUDIO/gen. Look at them, pick a take, then run acting.py (people) or pack.py (the rest)."""
import argparse, os, sys
import cv2, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
from finish import HOME, upscale
from PIL import Image
from diffusers import AutoencoderKL, EulerDiscreteScheduler, StableDiffusionXLImg2ImgPipeline, StableDiffusionXLPipeline

def load():
    M = f"{HOME}/models"; bf = torch.bfloat16
    p = StableDiffusionXLPipeline.from_pretrained(f"{M}/rv", variant="fp16", torch_dtype=bf, vae=AutoencoderKL.from_pretrained(f"{M}/vae", torch_dtype=bf))
    if torch.cuda.is_available(): p.to("cuda")
    p.scheduler = EulerDiscreteScheduler.from_config(p.scheduler.config, timestep_spacing="trailing", use_karras_sigmas=False); return p

def detail_input(photo):
    """2x upscale that keeps the photo's own skin grain in brightness and takes colour from the clean version"""
    I = cv2.imread(photo)[:, :, ::-1].copy(); h, w = I.shape[:2]; lab = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2LAB).astype(np.float32)
    A, B = lab(upscale(I, 2.)), lab(cv2.resize(I, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)); A[..., 0] = .35 * A[..., 0] + .65 * B[..., 0]; W, H = int(w * 1.5) // 8 * 8, int(h * 1.5) // 8 * 8
    return Image.fromarray(cv2.resize(cv2.cvtColor(A.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB), (W, H), interpolation=cv2.INTER_AREA))

def reference(who):
    """the actor's face as the picture model sees it. wan_sleep uses the acted, eyes-closed frame"""
    import json; from transformers import CLIPImageProcessor, CLIPVisionModelWithProjection
    w = who.split("_")[0]; M = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/photo/cast/cast.json")))[w]; I = cv2.imread(f"{HOME}/work/wan/sleep_comp.png" if who == "wan_sleep" else f"{HOME}/gen/detail_{w}.png")[:, :, ::-1]
    (x, y), h = M["face"], M["fh"] * .72; y -= M["fh"] * .08; n = int(2 * h); x0, y0 = int(x - h), int(y - h); C = cv2.copyMakeBorder(I, n, n, n, n, cv2.BORDER_REPLICATE)[y0 + n:y0 + 2 * n, x0 + n:x0 + 2 * n]
    E = CLIPVisionModelWithProjection.from_pretrained(f"{HOME}/models/ip/models/image_encoder").eval()
    with torch.no_grad(): return E(CLIPImageProcessor()(Image.fromarray(C), return_tensors="pt").pixel_values, output_hidden_states=True).hidden_states[-2].to(torch.bfloat16)[None]

def repaint(p, who, photo, at, pose, strength, scale, N=768):
    x, y, h = at; ref = reference(who); p.load_ip_adapter(f"{HOME}/models/ip", subfolder="sdxl_models", weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors", image_encoder_folder=None); p.set_ip_adapter_scale(scale)
    I = cv2.imread(photo); A = cv2.resize(cv2.copyMakeBorder(I, h, h, h, h, cv2.BORDER_REFLECT)[y:y + 2 * h, x:x + 2 * h], (N, N), interpolation=cv2.INTER_LANCZOS4)
    G = StableDiffusionXLImg2ImgPipeline(**p.components)(prompt=STAGED.format(f"close-up of {PEOPLE[who.split('_')[0]]}, {pose}"), image=Image.fromarray(A[:, :, ::-1]), strength=strength, num_inference_steps=10, guidance_scale=1.0, ip_adapter_image_embeds=[ref], generator=torch.Generator().manual_seed(77)).images[0]
    G = np.array(G)[:, :, ::-1].astype(np.float32); lo = lambda a: cv2.GaussianBlur(a.astype(np.float32), (0, 0), 90); G = cv2.resize(G + (lo(A) - lo(G)) * .8, (2 * h, 2 * h), interpolation=cv2.INTER_AREA)          # keep the scene's own light
    yy, xx = np.mgrid[-1:1:2j * h, -1:1:2j * h]; m = np.clip((1 - np.hypot(xx, yy)) / .38, 0, 1)[..., None]; m = m * m * (3 - 2 * m); H, W = I.shape[:2]; X0, Y0, X1, Y1 = max(0, x - h), max(0, y - h), min(W, x + h), min(H, y + h); q = slice(Y0 - y + h, Y1 - y + h), slice(X0 - x + h, X1 - x + h)
    J = I.astype(np.float32); J[Y0:Y1, X0:X1] = J[Y0:Y1, X0:X1] * (1 - m[q]) + G[q] * m[q]; out = os.path.splitext(photo)[0] + "_cast.png"; cv2.imwrite(out, J.clip(0, 255).astype(np.uint8)); print(out)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("kind", choices=["people", "places", "scenes", "props", "figures", "detail", "face"]); a.add_argument("names", nargs="*"); a.add_argument("--take", type=int, default=1); a.add_argument("--photo"); a.add_argument("--at", nargs=3, type=int); a.add_argument("--pose", default=""); a.add_argument("--strength", type=float, default=.5); a.add_argument("--scale", type=float, default=.6); a = a.parse_args(); os.makedirs(f"{HOME}/gen", exist_ok=True); p = load()
    if a.kind == "face": repaint(p, a.names[0], a.photo, a.at, a.pose, a.strength, a.scale); sys.exit()
    if a.kind == "detail":
        w = a.names[0]; im = detail_input(a.photo); i2i = StableDiffusionXLImg2ImgPipeline(**p.components)
        i2i(prompt=f"film still, waist up, {PEOPLE[w]}, facing camera, neutral, soft side light, plain grey backdrop, natural skin texture, visible pores, fine hair, sharp focus, 85mm", image=im, strength=.42, num_inference_steps=10, guidance_scale=1.0, generator=torch.Generator().manual_seed(5)).images[0].save(f"{HOME}/gen/detail_{w}.png"); sys.exit()
    D = dict(people=PEOPLE, places=PLACES, scenes=SCENES, props=PROPS, figures=FIGURES)[a.kind]
    for i, n in enumerate(D):
        if a.names and n not in a.names: continue
        W, H = (832, 1216) if a.kind == "people" else (640, 1536) if a.kind == "figures" and n != "door" else (768, 1344); t = (PORTRAIT if a.kind == "people" else "{}" if a.kind == "figures" else STAGED).format(D[n])
        p(prompt=t, negative_prompt=AVOID, width=W, height=H, num_inference_steps=6, guidance_scale=1.0, generator=torch.Generator().manual_seed(1000 * a.take + i)).images[0].save(f"{HOME}/gen/{a.kind}_{n}_{a.take}.png"); print(a.kind, n, a.take, flush=True)
