"""gen3.py : like gen.py, for big pictures, in 8-bit. Extra job keys: ts (steps), hold (0..1 how firmly colour/contrast is kept to the first picture), src (finished take in out/ to redo sharper: its frames are enlarged, re-noised to ts[0] and filmed again)"""
import sys,os,json,glob,time,torch,numpy as np,gc; import torch.nn as nn,torch.nn.functional as F; from diffusers import AutoencoderKLWan; from PIL import Image
from safetensors.torch import load_file
W="/home/user/youtube_shorts/build/work/wan/"; torch.set_num_threads(4); t0=time.time(); bf=torch.bfloat16; sys.path.insert(0,W); from dec import tiny,stream,mp4,Mem
vc={k:v for k,v in json.load(open(W+"vae/config.json")).items() if k[0]!="_"}; V=AutoencoderKLWan.from_pretrained(W+"vae",torch_dtype=torch.float32); V.decoder=None; V.post_quant_conv=None; V.eval(); gc.collect()
MU=torch.tensor(vc["latents_mean"]).view(1,48,1,1,1); SD=torch.tensor(vc["latents_std"]).view(1,48,1,1,1)
class Pool(nn.Module):
    def __init__(s,n,k): super().__init__(); s.k=k; s.conv=nn.Conv2d(n*k,n,1,bias=False)
    def forward(s,x): b,c,h,w=x.shape; return s.conv(x.reshape(b//s.k,c*s.k,h,w))
def tinyenc(p):
    sd={k[8:]:v for k,v in load_file(p).items() if k.startswith("encoder.")}; L=[nn.Conv2d(12,64,3,padding=1),nn.ReLU()]
    for i in (2,7,12): L+=[Pool(64,sd[f"{i}.conv.weight"].shape[1]//64),nn.Conv2d(64,64,3,stride=2,padding=1,bias=False)]+[Mem(64,64) for _ in range(3)]
    L+=[nn.Conv2d(64,48,3,padding=1)]; E=nn.Sequential(*L); E.load_state_dict(sd); return E.eval()
def small(E,A):
    """frames (n,h,w,3 uint8), n=4k+1 -> latents; four frames at a time with remembered state"""
    st={}; out=[]; A=np.concatenate([A[:1]]*3+[A]) 
    for i in range(0,len(A),4):
        y=F.pixel_unshuffle(torch.from_numpy(A[i:i+4].copy()).permute(0,3,1,2).float()/255,2)
        for k,m in enumerate(E):
            if isinstance(m,Mem): p=torch.cat([st.get(k,torch.zeros_like(y[:1])),y[:-1]]); st[k]=y[-1:].clone(); y=F.relu(m.conv(torch.cat([y,p],1))+m.skip(y))
            else: y=m(y)
        out.append(y)
    return torch.cat(out).permute(1,0,2,3)[None]
def lat(p,w,h):
    I=Image.open(p).convert("RGB"); k=max(w/I.width,h/I.height); I=I.resize((round(I.width*k),round(I.height*k)),Image.LANCZOS); x,y=(I.width-w)//2,(I.height-h)//2; a=torch.from_numpy(np.asarray(I.crop((x,y,x+w,y+h))).copy()).float().permute(2,0,1)[None,:,None]/127.5-1
    return (V.encode(a).latent_dist.mode()-MU)/SD
import wq,ctypes
def mem(): gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); return str(round(int(open('/proc/self/statm').read().split()[1])*4096/1e9,1))+' GB'
class Net:
    """the video model in 8-bit. near=k: later steps look at frames up to k away in full and at the rest four patches at a time"""
    def __init__(s):
        S=wq.Src(); SM=torch.load(W+"sm.pt"); s.E=wq.Ends(S); s.B=[]
        for i in range(30): s.B.append(wq.Block(S,i,True,SM[i]))
        s.tt=[0.,0.]
    def __call__(s,x,runs,ts,e,near=0):
        f,h,w=x.shape[2],x.shape[3]//2,x.shape[4]//2; r=wq.rope(f,h,w); t,tp=s.E.time(ts); c=s.E.text(e[0].float()); y=s.E.patch(x.float()); wq.NEAR=(near,f,h,w) if near else None
        for b in s.B: y=b(y,tp,runs,r,c)
        return s.E.head(y,t,runs,f,h,w)
def hold(x0,ref,k,k2=.3):
    """pull every later frame's colour balance and contrast part of the way back to the first picture"""
    if not k: return x0
    n,c,f,h,w=x0.shape; lp=lambda y: F.avg_pool2d(F.pad(y[0].permute(1,0,2,3),(4,4,4,4),mode="replicate"),9,1).permute(1,0,2,3)[None]      # broad colour only: fine detail is left alone
    y,r=lp(x0),lp(ref); m,s=y.mean((3,4),keepdim=True),y.std((3,4),keepdim=True); M,S=r.mean((3,4),keepdim=True),r.std((3,4),keepdim=True); x0=x0+k*((y-m)/s*S+M-y); s,S=x0.std((3,4),keepdim=True),ref.std((3,4),keepdim=True); m=x0.mean((3,4),keepdim=True); return (x0-m)*(1-k2+k2*(S/s))+m
if __name__=="__main__":
    T=Net(); TD,TE=tiny(W+"taew2_2.safetensors"),tinyenc(W+"taew2_2.safetensors"); print("ready",round(time.time()-t0),"s",mem(),flush=True)
    while not os.path.exists(W+"q/STOP"):
        Q=sorted(glob.glob(W+"q/*.json"),key=lambda f:(json.load(open(f)).get("prio",5),f))
        if not Q: time.sleep(.5); continue
        j=json.load(open(Q[0])); n=os.path.basename(Q[0])[:-5]; t=time.time()
        try:
            with torch.inference_mode():
                w,h,FR=j["w"],j["h"],j["frames"]; g=torch.Generator().manual_seed(j.get("seed",1)); E=torch.load(W+f"emb/{j['emb']}.pt"); e=torch.zeros(1,512,4096); e[0,:len(E)]=E.float(); hk=j.get("hold",0)
                def run(w,h,ts,big=None):
                    """film at one size. big: frames of a rough take to start from instead of pure noise. gives the clean estimate after the last step"""
                    L=(FR-1)//4+1; shape=(1,48,L,h//16,w//16); C=lat(j["img"],w,h) if j.get("img") else None; N=(h//32)*(w//32); runs=[(0,N,0),(N,N*L,1)] if C is not None else [(0,N*L,1)]; x=torch.randn(shape,generator=g)
                    if big is not None: x0=small(TE,np.stack([np.asarray(Image.fromarray(q).resize((w,h),Image.LANCZOS)) for q in big])); x0=hold(x0,C,hk,j.get('hold2',.3)) if C is not None else x0; s=ts[0]/1000; x=(1-s)*x0+s*x
                    print(n,w,"prepared",round(time.time()-t),"s",mem(),flush=True)
                    for i,s in enumerate(ts):
                        sg=s/1000
                        if C is not None: x[:,:,:1]=C
                        x0=x-sg*T(x,runs,[0.,float(s)],e); x0=hold(x0,C,hk,j.get('hold2',.3)) if C is not None else x0
                        if C is not None: x0[:,:,:1]=C
                        x=x0 if i+1==len(ts) else (1-ts[i+1]/1000)*x0+ts[i+1]/1000*torch.randn(shape,generator=g)
                        print(n,w,"step",i+1,round(time.time()-t),"s",mem(),flush=True)
                    return x
                ts=j.get("ts",[1000,757,522]); big=None
                if j.get("src"): big=stream(TD,((torch.load(W+f"out/{j['src']}.pt").float()-MU)/SD)[0])[j.get("from",0):][:FR]
                elif j.get("pre"): p=j["pre"]; big=stream(TD,run(p[0],p[1],ts[:-1])[0]); ts=ts[-1:]
                x=run(w,h,ts,big); del big
                torch.save((x*SD+MU).half(),W+f"out/{n}.tmp"); os.replace(W+f"out/{n}.tmp",W+f"out/{n}.pt"); mp4(stream(TD,x[0]),W+f"out/{n}.tmp.mp4"); os.replace(W+f"out/{n}.tmp.mp4",W+f"out/{n}.mp4"); print("DONE",n,round(time.time()-t),"s",flush=True)
        except Exception as ex: import traceback; traceback.print_exc(); print(n,"FAIL",str(ex)[:300],flush=True)
        os.rename(Q[0],W+f"out/{n}.job")
