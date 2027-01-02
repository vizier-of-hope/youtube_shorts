"""facedec.py : develop a window of a take with the full decoder. box in latent cells (16 px each)"""
import torch,json,time,gc,numpy as np
W="/home/user/youtube_shorts/build/work/wan/"
def load(threads=4):
    from diffusers import AutoencoderKLWan
    torch.set_num_threads(threads); V=AutoencoderKLWan.from_pretrained(W+"vae",torch_dtype=torch.float32,low_cpu_mem_usage=True); V.encoder=None; V.quant_conv=None; gc.collect(); return V.eval()
def dec(V,z,box,t0,t1,lead=2):
    """frames of latent steps t0..t1-1 (step 0 gives 1 frame, the others 4), with `lead` earlier steps for the decoder's memory"""
    x0,y0,x1,y1=box; a=max(0,t0-lead); c=z[:,:,a:t1,y0:y1,x0:x1].float()
    with torch.inference_mode(): y=V.decode(c,return_dict=False)[0]
    y=((y[0].clamp(-1,1)+1)*127.5).round().byte().permute(1,2,3,0).numpy(); f=lambda t: 0 if t==0 else 1+4*(t-1); return y[f(t0-a):] if a==0 else y[1+4*(t0-a-1):]
