"""compare: exact sums vs 8-bit (plain, and with balanced input channels), block by block on the same picture; keeps the balancing numbers"""
import sys,time,torch; sys.path.insert(0,"/home/user/youtube_shorts/build/work/wan"); from wq import *; import json; from diffusers import AutoencoderKLWan
torch.set_num_threads(4); vc=json.load(open(W+"vae/config.json")); MU=torch.tensor(vc["latents_mean"]).view(1,48,1,1,1); SD=torch.tensor(vc["latents_std"]).view(1,48,1,1,1)
with torch.inference_mode():
    S=Src(); E=Ends(S); z=((torch.load(W+"out/c1_walkin.pt").float()-MU)/SD)[:,:,[0,5,6],:32,:]; f,h,w=3,16,15; g=torch.Generator().manual_seed(1); n=torch.randn(z.shape,generator=g); res={}; X={}
    e=torch.zeros(512,4096); q=torch.load(W+"emb/h_walkin.pt").float(); e[:len(q)]=q; ctx=E.text(e); r=rope(f,h,w); N=h*w; runs=[(0,N,0),(N,N*f,1)]; T={}
    for s in (757,1000): x=(1-s/1000)*z+s/1000*n; x[:,:,:1]=z[:,:,:1]; t,tp=E.time([0.,float(s)]); T[s]=(t,tp); X[s]=x
    st={s:[E.patch(X[s])]*3 for s in X}; SM={}; t0=time.time(); rel=lambda a,b:((a-b).pow(2).mean().sqrt()/b.pow(2).mean().sqrt()).item()
    for i in range(30):
        am={}
        def hook(n,x): a=x.abs().amax(0); am[n]=torch.maximum(am[n],a) if n in am else a
        B=Block(S,i,q=False); new={}
        for s in X: new[s]=[B(st[s][0].clone(),T[s][1],runs,r,ctx,hook)]
        for k in ("self_attn.k","self_attn.v"): am[k]=am["self_attn.q"]
        am["cross_attn.k"]=am["cross_attn.v"]=ctx.abs().amax(0); sm={}
        for n,a in am.items():
            wm=B.L[n].w.abs().amax(0).clamp(min=1e-6); a=a.clamp(min=a.max()*1e-3); c=(a/wm).sqrt(); sm[n]=(c/c.mean()).clamp(.05,20)
        SM[i]=sm; del B
        for j,m in ((1,None),(2,sm)):
            B=Block(S,i,q=True,sm=m)
            for s in X: new[s].append(B(st[s][j].clone(),T[s][1],runs,r,ctx))
            del B
        st=new
        if i%5==4 or i==0: print(i,round(time.time()-t0),"s",{s:[round(rel(st[s][j],st[s][0]),3) for j in (1,2)] for s in X},flush=True)
    for s in X: o=[E.head(st[s][j],T[s][0],runs,f,h,w)[:,:,1:] for j in range(3)]; print("final",s,"plain",round(rel(o[1],o[0]),4),"balanced",round(rel(o[2],o[0]),4),flush=True)
    torch.save(SM,W+"sm.pt")
