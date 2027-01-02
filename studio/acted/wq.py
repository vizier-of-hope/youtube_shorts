"""wq.py : the video model written out by hand with its big matrix products in 8-bit whole numbers, which this processor does ~4x faster than decimals"""
import torch,torch.ao.quantization.fx._decomposed,numpy as np,time,math,torch.nn.functional as F,warnings; warnings.filterwarnings("ignore"); from gguf import GGUFReader,dequantize
torch.backends.quantized.engine="onednn"; W="/home/user/youtube_shorts/build/work/wan/"; D,H,HD=3072,24,128
class Src:
    def __init__(s,p=W+"tfm.gguf"): s.R={t.name:t for t in GGUFReader(p).tensors}
    def __call__(s,n): t=s.R[n]; return torch.from_numpy(np.array(dequantize(t.data,t.tensor_type))).float().reshape([int(k) for k in reversed(t.shape)])
class Lin:
    """x -> x W + b. Weights: one scale per output; inputs: one scale per group of tokens. sm: per-input-channel balancing"""
    def __init__(s,w,b,sm=None,q=True):
        s.q=q; s.sm=sm; w=w if sm is None else w*sm
        if not q: s.w,s.b=w,b; return
        s.sc=(w.abs().amax(1)/127).clamp(min=1e-9); s.z=torch.zeros(len(s.sc),dtype=torch.long); s.b=b; s.p=torch.ops.onednn.qlinear_prepack((w/s.sc[:,None]).round_().clamp_(-127,127).to(torch.int8),[128,w.shape[1]])
    def run(s,x):
        lo,hi=x.aminmax(); c=max((hi-lo).item()/255,1e-9); z=min(max(int(round(-lo.item()/c)),0),255); return torch.ops.onednn.qlinear_pointwise((x*(1/c)).round_().add_(z).clamp_(0,255).to(torch.uint8),c,z,s.p,s.sc,s.z,s.b,1.0,0,torch.float32,"none",[],"")
    def __call__(s,x,g=128):
        if s.sm is not None: x=x/s.sm
        if not s.q: return F.linear(x,s.w,s.b)
        n=x.shape[0]
        if n<=g: return s.run(x)
        o=torch.empty(n,len(s.sc))
        for a in range(0,n,g): o[a:a+g]=s.run(x[a:a+g])
        return o
def rms(x,w): return x*torch.rsqrt(x.pow(2).mean(-1,keepdim=True)+1e-6)*w
def ln(x): return F.layer_norm(x,(D,),eps=1e-6)
def sincos(n): p=torch.arange(n,dtype=torch.float64); return p
def rope(f,h,w):
    hw=2*(HD//6); d=[HD-2*hw,hw,hw]; A=[torch.outer(torch.arange(n,dtype=torch.float64),1/10000**(torch.arange(0,k,2,dtype=torch.float64)/k)) for n,k in zip((f,h,w),d)]
    a=torch.cat([A[0].view(f,1,1,-1).expand(f,h,w,-1),A[1].view(1,h,1,-1).expand(f,h,w,-1),A[2].view(1,1,w,-1).expand(f,h,w,-1)],-1).reshape(f*h*w,-1); return a.cos().float(),a.sin().float()
def rot(x,r):
    c,s=r; x=x.view(len(x),H,HD//2,2); a,b=x[...,0],x[...,1]; c,s=c[:,None],s[:,None]; return torch.stack([a*c-b*s,a*s+b*c],-1).flatten(2)
NEAR=None
def far(k,v):
    n,f,h,w=NEAR; p=lambda y: F.avg_pool2d(y.reshape(f,h,w,-1).permute(0,3,1,2),2,ceil_mode=True).permute(0,2,3,1).reshape(f,-1,H,HD); return p(k),p(v)
def att(q,k,v):
    if NEAR is None or len(k)!=len(q): return att0(q,k,v)
    n,f,h,w=NEAR; N=h*w; K,V=far(k,v); o=[]
    for i in range(f):
        a,b=max(0,i-n),min(f,i+n+1); ks=[k[a*N:b*N],K[:a].flatten(0,1),K[b:].flatten(0,1)]; vs=[v[a*N:b*N],V[:a].flatten(0,1),V[b:].flatten(0,1)]; o.append(att0(q[i*N:(i+1)*N],torch.cat(ks),torch.cat(vs)))
    return torch.cat(o)
def att0(q,k,v): return F.scaled_dot_product_attention(q.transpose(0,1)[None],k.transpose(0,1)[None],v.transpose(0,1)[None])[0].transpose(0,1).flatten(1)
class Block:
    def __init__(s,S,i,q=True,sm=None):
        g=lambda n: S(f"blocks.{i}.{n}"); s.m=g("modulation").view(6,D); s.nw,s.nb=g("norm3.weight"),g("norm3.bias"); s.L={}; s.N={}
        for a in ("self_attn","cross_attn"):
            for k in "qkvo": n=f"{a}.{k}"; s.L[n]=Lin(g(n+".weight"),g(n+".bias"),(sm or {}).get(n),q)
            for k in ("norm_q","norm_k"): s.N[f"{a}.{k}"]=g(f"{a}.{k}.weight")
        for n in ("ffn.0","ffn.2"): s.L[n]=Lin(g(n+".weight"),g(n+".bias"),(sm or {}).get(n),q)
    def ctx(s,e): k=rms(s.L["cross_attn.k"](e),s.N["cross_attn.norm_k"]).view(-1,H,HD); return k,s.L["cross_attn.v"](e).view(-1,H,HD)
    def __call__(s,x,tp,runs,r,e,hook=None):
        L,m=s.L,s.m[None]+tp; ho=hook or (lambda n,x:None)
        def mod(y,a,b):
            y=ln(y)
            for p,q,k in runs: y[p:q].mul_(1+m[k,b]).add_(m[k,a])
            return y
        def add(y,d,c):
            for p,q,k in runs: y[p:q].add_(d[p:q].mul_(m[k,c]))
        y=mod(x,0,1); ho("self_attn.q",y); q=rot(rms(L["self_attn.q"](y),s.N["self_attn.norm_q"]).view(-1,H,HD),r); k=rot(rms(L["self_attn.k"](y),s.N["self_attn.norm_k"]).view(-1,H,HD),r); v=L["self_attn.v"](y).view(-1,H,HD); o=att(q,k,v); del q,k,v; ho("self_attn.o",o); add(x,L["self_attn.o"](o),2)
        y=ln(x)*s.nw+s.nb; ho("cross_attn.q",y); k,v=s.ctx(e); o=att(rms(L["cross_attn.q"](y),s.N["cross_attn.norm_q"]).view(-1,H,HD),k,v); ho("cross_attn.o",o); x+=L["cross_attn.o"](o)
        y=mod(x,3,4); ho("ffn.0",y); G=2048
        o=[]
        for a in range(0,len(y),G): z=F.gelu(L["ffn.0"](y[a:a+G]),approximate="tanh"); ho("ffn.2",z); o.append(L["ffn.2"](z))
        add(x,torch.cat(o),5); return x
class Ends:
    def __init__(s,S): s.g={n:S(n) for n in ("patch_embedding.weight","patch_embedding.bias","text_embedding.0.weight","text_embedding.0.bias","text_embedding.2.weight","text_embedding.2.bias","time_embedding.0.weight","time_embedding.0.bias","time_embedding.2.weight","time_embedding.2.bias","time_projection.1.weight","time_projection.1.bias","head.head.weight","head.head.bias","head.modulation")}; s.pw=s.g["patch_embedding.weight"].reshape(D,48,2,2)
    def l(s,x,n): return F.linear(x,s.g[n+".weight"],s.g[n+".bias"])
    def text(s,e): return s.l(F.gelu(s.l(e,"text_embedding.0"),approximate="tanh"),"text_embedding.2")
    def time(s,ts):
        h=128; f=torch.exp(-math.log(10000)*torch.arange(h,dtype=torch.float64)/h); a=torch.tensor(ts,dtype=torch.float64)[:,None]*f; t=s.l(F.silu(s.l(torch.cat([a.cos(),a.sin()],-1).float(),"time_embedding.0")),"time_embedding.2"); return t,s.l(F.silu(t),"time_projection.1").view(-1,6,D)
    def patch(s,x): return F.conv2d(x[0].permute(1,0,2,3),s.pw,s.g["patch_embedding.bias"],stride=2).permute(0,2,3,1).reshape(-1,D)
    def head(s,x,t,runs,f,h,w):
        m=s.g["head.modulation"].view(1,2,D)+t[:,None]; y=ln(x)
        for p,q,k in runs: y[p:q].mul_(1+m[k,1]).add_(m[k,0])
        return s.l(y,"head.head").view(f,h,w,2,2,48).permute(5,0,1,3,2,4).reshape(1,48,f,h*2,w*2)
