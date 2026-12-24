"""gen.py : video queue. wan/q/NAME.json {emb, img, w, h, frames, seed, last(optional image)} -> wan/out/NAME.pt (latents) ; dec.py turns them into frames"""
import sys,os,json,glob,time,torch,numpy as np; from gguf import GGUFReader,dequantize; from diffusers import WanTransformer3DModel,AutoencoderKLWan; from PIL import Image
from diffusers.loaders.single_file_utils import convert_wan_transformer_to_diffusers
W="/home/user/youtube_shorts/build/work/wan/"; torch.set_num_threads(4); t0=time.time(); bf=torch.bfloat16
vc={k:v for k,v in json.load(open(W+"vae/config.json")).items() if k[0]!="_"}; V=AutoencoderKLWan.from_pretrained(W+"vae",torch_dtype=torch.float32); V.decoder=None; V.post_quant_conv=None; V.eval(); import gc; gc.collect()
sd={}
for t in GGUFReader(W+"tfm.gguf").tensors:
    a=torch.from_numpy(np.array(dequantize(t.data,t.tensor_type))); s=[int(k) for k in reversed(t.shape)]; sd[t.name]=a.reshape(s).to(bf)
if "patch_embedding.weight" in sd and sd["patch_embedding.weight"].ndim!=5: sd["patch_embedding.weight"]=sd["patch_embedding.weight"].reshape(3072,48,1,2,2)
sd=convert_wan_transformer_to_diffusers(sd); c={k:v for k,v in json.load(open(W+"tfm/config.json")).items() if k[0]!="_"}
with torch.device("meta"): T=WanTransformer3DModel(**c)
S0={k:v.shape for k,v in T.state_dict().items()}; sd={k:(v.reshape(S0[k]) if k in S0 else v) for k,v in sd.items()}; print(T.load_state_dict(sd,strict=False,assign=True)); del sd; T.rope=type(T.rope)(c["attention_head_dim"],tuple(c["patch_size"]),c["rope_max_seq_len"]); T.eval()
MU=torch.tensor(vc["latents_mean"]).view(1,48,1,1,1); SD=torch.tensor(vc["latents_std"]).view(1,48,1,1,1); print("ready",round(time.time()-t0),"s",flush=True)
sys.path.insert(0,W); from dec import tiny,stream,mp4; TD=tiny(W+"taew2_2.safetensors"); print("packed",round(time.time()-t0),"s",flush=True)
def lat(p,w,h):
    I=Image.open(p).convert("RGB"); k=max(w/I.width,h/I.height); I=I.resize((round(I.width*k),round(I.height*k)),Image.LANCZOS); x,y=(I.width-w)//2,(I.height-h)//2; a=torch.from_numpy(np.asarray(I.crop((x,y,x+w,y+h))).copy()).float().permute(2,0,1)[None,:,None]/127.5-1
    return (V.encode(a).latent_dist.mode()-MU)/SD
while not os.path.exists(W+"q/STOP"):
    Q=sorted(glob.glob(W+"q/*.json"),key=lambda f:(json.load(open(f)).get("prio",5),f))
    if not Q: time.sleep(.5); continue
    j=json.load(open(Q[0])); n=os.path.basename(Q[0])[:-5]; t=time.time()
    try:
        with torch.inference_mode():
            w,h,F=j["w"],j["h"],j["frames"]; L=(F-1)//4+1; g=torch.Generator().manual_seed(j.get("seed",1)); E=torch.load(W+f"emb/{j['emb']}.pt"); e=torch.zeros(1,512,4096,dtype=bf); e[0,:len(E)]=E
            shape=(1,48,L,h//16,w//16); x=torch.randn(shape,generator=g); M=torch.ones(1,1,L,h//16,w//16); C=torch.zeros(shape)
            if j.get("img"): C[:,:,:1]=lat(j["img"],w,h); M[:,:,0]=0
            if j.get("last"): C[:,:,-1:]=lat(j["last"],w,h); M[:,:,-1]=0
            te=time.time()-t; ts=j.get("ts",[1000,757,522]); tok=M[0,0,:,::2,::2].flatten()
            for i,s in enumerate(ts):
                sg=s/1000; xi=M*x+(1-M)*C; v=T(hidden_states=xi.to(bf),timestep=(tok*s)[None],encoder_hidden_states=e,return_dict=False)[0].float(); x0=xi-sg*v; x0=M*x0+(1-M)*C
                x=x0 if i+1==len(ts) else (1-ts[i+1]/1000)*x0+ts[i+1]/1000*torch.randn(shape,generator=g)
                print(n,"step",i+1,round(time.time()-t),"s",flush=True)
            torch.save((x*SD+MU).half(),W+f"out/{n}.tmp"); os.replace(W+f"out/{n}.tmp",W+f"out/{n}.pt"); mp4(stream(TD,x[0]),W+f"out/{n}.tmp.mp4"); os.replace(W+f"out/{n}.tmp.mp4",W+f"out/{n}.mp4"); print("DONE",n,round(time.time()-t),"s; image read",round(te),flush=True)
    except Exception as ex: import traceback; traceback.print_exc(); print(n,"FAIL",str(ex)[:300],flush=True)
    os.rename(Q[0],W+f"out/{n}.job")
