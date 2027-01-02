"""dec.py NAME... [--full] : latents -> frames (uint8 npy) with the small fast decoder, or the full one"""
import sys,torch,numpy as np,json,time,subprocess; import torch.nn as nn,torch.nn.functional as F; from safetensors.torch import load_file
W="/home/user/youtube_shorts/build/work/wan/"; torch.set_num_threads(4)
vc=json.load(open(W+"vae/config.json")); MU=torch.tensor(vc["latents_mean"]).view(1,48,1,1,1); SD=torch.tensor(vc["latents_std"]).view(1,48,1,1,1)
class Mem(nn.Module):
    def __init__(s,a,b): super().__init__(); s.conv=nn.Sequential(nn.Conv2d(2*a,b,3,padding=1),nn.ReLU(),nn.Conv2d(b,b,3,padding=1),nn.ReLU(),nn.Conv2d(b,b,3,padding=1)); s.skip=nn.Conv2d(a,b,1,bias=False) if a!=b else nn.Identity()
    def forward(s,x): return F.relu(s.conv(torch.cat([x,torch.cat([torch.zeros_like(x[:1]),x[:-1]])],1))+s.skip(x))
class Grow(nn.Module):
    def __init__(s,n,k): super().__init__(); s.conv=nn.Conv2d(n,n*k,1,bias=False)
    def forward(s,x): n,c,h,w=x.shape; return s.conv(x).reshape(-1,c,h,w)
class Clamp(nn.Module):
    def forward(s,x): return torch.tanh(x/3)*3
def tiny(path):
    sd={k[8:]:v for k,v in load_file(path).items() if k.startswith("decoder.")}; n=[sd["1.weight"].shape[0],sd["8.weight"].shape[0],sd["14.weight"].shape[0],sd["20.weight"].shape[0]]; g=[sd[f"{i}.conv.weight"].shape[0]//sd[f"{i}.conv.weight"].shape[1] for i in (7,13,19)]
    L=[Clamp(),nn.Conv2d(48,n[0],3,padding=1),nn.ReLU()]
    for i in range(3): L+=[Mem(n[i],n[i]) for _ in range(3)]+[nn.Upsample(scale_factor=2),Grow(n[i],g[i]),nn.Conv2d(n[i],n[i+1],3,padding=1,bias=False)]
    D=nn.Sequential(*L,nn.ReLU(),nn.Conv2d(n[3],sd["22.weight"].shape[0],3,padding=1)); D.load_state_dict(sd); D.trim=int(np.prod(g))-1; return D.eval()
def decode(D,z):
    x=((z.float()-MU)/SD)[0].permute(1,0,2,3)
    with torch.inference_mode(): y=D(x)
    y=F.pixel_shuffle(y,2) if y.shape[1]==12 else y; return (y[D.trim:].clamp(0,1)*255).round().byte().permute(0,2,3,1).numpy()
def stream(D,x):
    """one latent frame at a time, each memory block remembering its last input: same picture, little memory"""
    st={}; out=[]
    with torch.inference_mode():
        for i in range(x.shape[1]):
            y=x[:,i][None]
            for k,m in enumerate(D):
                if isinstance(m,Mem): p=torch.cat([st.get(k,torch.zeros_like(y[:1])),y[:-1]]); st[k]=y[-1:].clone(); y=F.relu(m.conv(torch.cat([y,p],1))+m.skip(y))
                else: y=m(y)
            y=F.pixel_shuffle(y,2) if y.shape[1]==12 else y; out.append((y.clamp(0,1)*255).round().byte().permute(0,2,3,1))
    return torch.cat(out)[D.trim:].numpy()
def full(z):
    from diffusers import AutoencoderKLWan
    V=AutoencoderKLWan.from_pretrained(W+"vae",torch_dtype=torch.bfloat16); V.encoder=None
    with torch.inference_mode(): y=V.decode(z.to(torch.bfloat16),return_dict=False)[0]
    return ((y[0].float().clamp(-1,1)+1)*127.5).round().byte().permute(1,2,3,0).numpy()
def mp4(a,p,fps=24):
    h,w=a.shape[1:3]; q=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r",str(fps),"-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p",p],stdin=subprocess.PIPE); q.communicate(a.tobytes())
if __name__=="__main__":
    fu="--full" in sys.argv; D=None if fu else tiny(W+"taew2_2_light.safetensors" if "--light" in sys.argv else W+"taew2_2.safetensors")
    for n in [a for a in sys.argv[1:] if a[0]!="-"]: t=time.time(); z=torch.load(W+f"out/{n}.pt"); a=full(z) if fu else decode(D,z); mp4(a,W+f"out/{n}{'_full' if fu else ''}.mp4"); print(n,a.shape,round(time.time()-t),"s",flush=True)
