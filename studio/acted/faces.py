"""Picture queue: q/NAME.json {p,w,h,steps,seed,init,strength} -> gen/NAME.png"""
import sys,time,os,json,glob; os.environ["HF_HUB_OFFLINE"]="1"; sys.path[:0]=["/home/user/youtube_shorts"]
import torch; from PIL import Image; from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, AutoencoderKL, EulerDiscreteScheduler
import sys; sys.path.insert(0,"/home/user/youtube_shorts/studio"); from cast import AVOID
R="/home/user/youtube_shorts/build/work/"; D=R+"dlimg/"; torch.set_num_threads(int(os.environ.get("T","4")))
import torch.nn as nn,torch.ao.quantization.fx._decomposed,gc; O=torch.ops.onednn
class QL(nn.Module):
    """a linear layer in 8-bit (this processor is ~4x faster at those)"""
    def __init__(s,l): super().__init__(); w=l.weight.data.float(); s.sc=(w.abs().amax(1)/127).clamp(min=1e-9); s.z=torch.zeros(len(s.sc),dtype=torch.long); s.bi=None if l.bias is None else l.bias.data.float(); s.p=O.qlinear_prepack((w/s.sc[:,None]).round_().clamp_(-127,127).to(torch.int8),[128,w.shape[1]]); s.in_features,s.out_features=l.in_features,l.out_features
    def one(s,x): lo,hi=x.aminmax(); c=max((hi-lo).item()/255,1e-9); z=min(max(int(round(-lo.item()/c)),0),255); return O.qlinear_pointwise((x*(1/c)).round_().add_(z).clamp_(0,255).to(torch.uint8),c,z,s.p,s.sc,s.z,s.bi,1.0,0,torch.float32,"none",[],"")
    def forward(s,x,*a,**k): y=x.float().reshape(-1,x.shape[-1]).contiguous(); return torch.cat([s.one(y[i:i+128]) for i in range(0,len(y),128)]).view(*x.shape[:-1],-1)
fl=torch.float32
p=StableDiffusionXLPipeline.from_pretrained(D+"rv",variant="fp16",torch_dtype=torch.bfloat16,vae=AutoencoderKL.from_pretrained(D+"vae",torch_dtype=fl)); p.vae.enable_tiling(); p.vae.tile_sample_min_size=768; p.vae.tile_latent_min_size=96; p.vae.tile_overlap_factor=.2
p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing="trailing",use_karras_sigmas=False); p.set_progress_bar_config(disable=True); p.load_ip_adapter(D+"ip",subfolder="sdxl_models",weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",image_encoder_folder=None)
rss=lambda: round(int(open('/proc/self/statm').read().split()[1])*4096/1e9,1); print('loaded',rss(),'GB',flush=True); nq=0
for nm,m in list(p.unet.named_modules()):
    for cn,l in list(m.named_children()):
        if type(l) is nn.Linear and l.in_features>=320 and "transformer_blocks" in nm and "ip" not in cn and "ip" not in nm.split(".")[-1]: setattr(m,cn,QL(l)); nq+=1; l.weight=None; l.bias=None
gc.collect(); p.unet.to(fl); p.unet.to(memory_format=torch.channels_last); p.vae.to(memory_format=torch.channels_last); import ctypes; trim=lambda: (gc.collect(),ctypes.CDLL('libc.so.6').malloc_trim(0)); trim(); print("8-bit layers",nq,round(int(open("/proc/self/statm").read().split()[1])*4096/1e9,1),"GB",flush=True)
from diffusers.image_processor import IPAdapterMaskProcessor
FACES={}
def face_args(j,w,h):
    """face: name, or [[name,x0,y0,x1,y1],...] in fractions of the frame when two people are in shot"""
    f=j.get("face"); s=j.get("fs",.6); FACES=torch.load(R+"t2/work/faces.pt")
    if not f: p.set_ip_adapter_scale(0.); return dict(ip_adapter_image_embeds=[torch.zeros(1,1,257,1280,dtype=torch.float32)])
    if isinstance(f,str): p.set_ip_adapter_scale(s); return dict(ip_adapter_image_embeds=[FACES[f][None].float()])
    L=[]
    for a in f: m=torch.zeros(h,w); m[int(a[2]*h):int(a[4]*h),int(a[1]*w):int(a[3]*w)]=1; L.append(Image.fromarray((m.numpy()*255).astype("uint8")))
    ms=IPAdapterMaskProcessor().preprocess(L,height=h,width=w); p.set_ip_adapter_scale([[s]*len(f)]); return dict(ip_adapter_image_embeds=[torch.stack([FACES[a[0]][0].float() for a in f])[None]],cross_attention_kwargs=dict(ip_adapter_masks=[ms.reshape(1,len(f),h,w).to(torch.float32)]))
i2i=StableDiffusionXLImg2ImgPipeline(**{k:v for k,v in p.components.items()}); i2i.set_progress_bar_config(disable=True); 
def f32(o):
    e=o.encode_prompt; o.encode_prompt=lambda *a,**k: tuple(x.float() if x is not None else None for x in e(*a,**k))
f32(p); f32(i2i); print("ready",flush=True)
while not os.path.exists(R+"t2/q/STOP"):
    J=sorted(glob.glob(R+"t2/q/*.json"),key=lambda f:(json.load(open(f)).get("prio",5),os.path.basename(f)))
    if not J: time.sleep(1); continue
    j=json.load(open(J[0])); n=os.path.basename(J[0])[:-5]; t=time.time()
    trim()
    try:
        g=torch.Generator().manual_seed(j.get("seed",0)); k=dict(prompt=j["p"],prompt_2=j.get("p2",j["p"]),negative_prompt=AVOID,num_inference_steps=j.get("steps",6),guidance_scale=j.get("cfg",1.0),generator=g,**face_args(j,j.get("w",832),j.get("h",1216)))
        if j.get("init"): im=i2i(image=Image.open(j["init"]).convert("RGB").resize((j["w"],j["h"]),Image.LANCZOS),strength=j.get("strength",.35),**k).images[0]
        else: im=p(width=j.get("w",832),height=j.get("h",1216),**k).images[0]
        for fc in j.get("faces",[]):          # redraw one face at a time as the right person: [who, centre x, centre y, box width (fractions of the picture width), what they do, strength]
            who,cx,cy,bw,act,st=fc[:6]; from lasttrain.cast import PEOPLE; from PIL import ImageDraw,ImageFilter; Wd,Hd=im.size; bs=int(bw*Wd); x0=int(min(max(cx*Wd-bs/2,0),Wd-bs)); y0=int(min(max(cy*Hd-bs/2,0),Hd-bs)); cr=im.crop((x0,y0,x0+bs,y0+bs)); q=832
            pr=f"cinematic film still, close-up, {act}, {PEOPLE[who]}, night subway train, photorealistic, natural skin"; k2=dict(prompt=pr,prompt_2=pr,negative_prompt=AVOID,num_inference_steps=8,guidance_scale=1.0,generator=torch.Generator().manual_seed(j.get("seed",0)+7),**face_args(dict(face=who,fs=fc[6] if len(fc)>6 else .7),q,q))
            ne=i2i(image=cr.resize((q,q),Image.LANCZOS),strength=st,**k2).images[0].resize((bs,bs),Image.LANCZOS); mk=Image.new("L",(bs,bs),0); ImageDraw.Draw(mk).ellipse((bs*.10,bs*.06,bs*.90,bs*.94),fill=255); im=im.copy(); im.paste(ne,(x0,y0),mk.filter(ImageFilter.GaussianBlur(bs*.05)))
        im.save(R+f"t2/gen/{n}.tmp.png"); os.replace(R+f"t2/gen/{n}.tmp.png",R+f"t2/gen/{n}.png"); print(n,round(time.time()-t),"s",rss(),"GB",flush=True)
    except Exception as e: import traceback; print(n,"FAIL",traceback.format_exc()[-700:],flush=True)
    if os.path.exists(J[0]): os.replace(J[0],J[0].replace('/q/','/done/'))
