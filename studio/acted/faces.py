"""Picture queue: q/NAME.json {p,w,h,steps,seed,init,strength} -> gen/NAME.png"""
import sys,time,os,json,glob; os.environ["HF_HUB_OFFLINE"]="1"; sys.path[:0]=["/home/user/youtube_shorts"]
import torch; from PIL import Image; from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, AutoencoderKL, EulerDiscreteScheduler
import sys; sys.path.insert(0,"/home/user/youtube_shorts/studio"); from cast import AVOID
R="/home/user/youtube_shorts/build/work/"; D=R+"dlimg/"; torch.set_num_threads(int(os.environ.get("T","4")))
p=StableDiffusionXLPipeline.from_pretrained(D+"rv",variant="fp16",torch_dtype=torch.bfloat16,vae=AutoencoderKL.from_pretrained(D+"vae",torch_dtype=torch.bfloat16)); p.unet.to(memory_format=torch.channels_last); p.vae.to(memory_format=torch.channels_last); p.vae.enable_slicing()
p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing="trailing",use_karras_sigmas=False); p.set_progress_bar_config(disable=True); p.load_ip_adapter(D+"ip",subfolder="sdxl_models",weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",image_encoder_folder=None); p.unet.to(torch.bfloat16)
from diffusers.image_processor import IPAdapterMaskProcessor
FACES={}
def face_args(j,w,h):
    """face: name, or [[name,x0,y0,x1,y1],...] in fractions of the frame when two people are in shot"""
    f=j.get("face"); s=j.get("fs",.6); FACES=torch.load(R+"t2/work/faces.pt")
    if not f: p.set_ip_adapter_scale(0.); return dict(ip_adapter_image_embeds=[torch.zeros(1,1,257,1280,dtype=torch.bfloat16)])
    if isinstance(f,str): p.set_ip_adapter_scale(s); return dict(ip_adapter_image_embeds=[FACES[f][None]])
    L=[]
    for a in f: m=torch.zeros(h,w); m[int(a[2]*h):int(a[4]*h),int(a[1]*w):int(a[3]*w)]=1; L.append(Image.fromarray((m.numpy()*255).astype("uint8")))
    ms=IPAdapterMaskProcessor().preprocess(L,height=h,width=w); p.set_ip_adapter_scale([[s]*len(f)]); return dict(ip_adapter_image_embeds=[torch.stack([FACES[a[0]][0] for a in f])[None]],cross_attention_kwargs=dict(ip_adapter_masks=[ms.reshape(1,len(f),h,w).to(torch.bfloat16)]))
i2i=StableDiffusionXLImg2ImgPipeline(**{k:v for k,v in p.components.items()}); i2i.set_progress_bar_config(disable=True); print("ready",flush=True)
while not os.path.exists(R+"t2/q/STOP"):
    J=sorted(glob.glob(R+"t2/q/*.json"),key=lambda f:(json.load(open(f)).get("prio",5),os.path.basename(f)))
    if not J: time.sleep(1); continue
    j=json.load(open(J[0])); n=os.path.basename(J[0])[:-5]; t=time.time()
    try:
        g=torch.Generator().manual_seed(j.get("seed",0)); k=dict(prompt=j["p"],prompt_2=j.get("p2",j["p"]),negative_prompt=AVOID,num_inference_steps=j.get("steps",6),guidance_scale=j.get("cfg",1.0),generator=g,**face_args(j,j.get("w",832),j.get("h",1216)))
        if j.get("init"): im=i2i(image=Image.open(j["init"]).convert("RGB").resize((j["w"],j["h"]),Image.LANCZOS),strength=j.get("strength",.35),**k).images[0]
        else: im=p(width=j.get("w",832),height=j.get("h",1216),**k).images[0]
        for fc in j.get("faces",[]):          # redraw one face at a time as the right person: [who, centre x, centre y, box width (fractions of the picture width), what they do, strength]
            who,cx,cy,bw,act,st=fc[:6]; from lasttrain.cast import PEOPLE; from PIL import ImageDraw,ImageFilter; Wd,Hd=im.size; bs=int(bw*Wd); x0=int(min(max(cx*Wd-bs/2,0),Wd-bs)); y0=int(min(max(cy*Hd-bs/2,0),Hd-bs)); cr=im.crop((x0,y0,x0+bs,y0+bs)); q=832
            pr=f"cinematic film still, close-up, {act}, {PEOPLE[who]}, night subway train, photorealistic, natural skin"; k2=dict(prompt=pr,prompt_2=pr,negative_prompt=AVOID,num_inference_steps=8,guidance_scale=1.0,generator=torch.Generator().manual_seed(j.get("seed",0)+7),**face_args(dict(face=who,fs=fc[6] if len(fc)>6 else .7),q,q))
            ne=i2i(image=cr.resize((q,q),Image.LANCZOS),strength=st,**k2).images[0].resize((bs,bs),Image.LANCZOS); mk=Image.new("L",(bs,bs),0); ImageDraw.Draw(mk).ellipse((bs*.10,bs*.06,bs*.90,bs*.94),fill=255); im=im.copy(); im.paste(ne,(x0,y0),mk.filter(ImageFilter.GaussianBlur(bs*.05)))
        im.save(R+f"t2/gen/{n}.tmp.png"); os.replace(R+f"t2/gen/{n}.tmp.png",R+f"t2/gen/{n}.png"); print(n,round(time.time()-t),"s",flush=True)
    except Exception as e: print(n,"FAIL",str(e)[:300],flush=True)
    if os.path.exists(J[0]): os.remove(J[0])
