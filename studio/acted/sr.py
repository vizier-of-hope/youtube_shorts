"""sr.py in.mp4 out.mp4 : sharpen to 1080x1920 with realesr-general-x4v3 (run one per core)"""
import sys,torch,numpy as np,subprocess,time; import torch.nn as nn,torch.nn.functional as F
S="/home/user/youtube_shorts/build/work/"
def net():
    sd=torch.load(S+"dlimg/sr/realesr-general-x4v3.pth",weights_only=True,map_location="cpu"); sd=sd.get("params",sd); L=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
    for _ in range(32): L+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
    L+=[nn.Conv2d(64,48,3,1,1)]; m=nn.Sequential(*L); m.load_state_dict({k.replace("body.",""):v for k,v in sd.items()}); return m.eval().to(torch.bfloat16).to(memory_format=torch.channels_last)
def rd(p):
    w,h=map(int,subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip().split(",")[:2]); return np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(-1,h,w,3)
def up(m,f,mix=.75):
    x=torch.from_numpy(f.copy()).permute(2,0,1)[None].float()/255
    with torch.inference_mode(): r=m(x.to(torch.bfloat16).to(memory_format=torch.channels_last)).float(); b=F.interpolate(x,scale_factor=4,mode="nearest"); y=F.pixel_shuffle(r,4)+b; g=F.interpolate(x,scale_factor=4,mode="bicubic"); y=y*mix+g*(1-mix)
    h,w=y.shape[2:]; cw=min(w,round(h*9/16)); a=(w-cw)//2; y=F.interpolate(y[:,:,:,a:a+cw],size=(1920,1080),mode="area"); return (y[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()
if __name__=="__main__":
    torch.set_num_threads(int(sys.argv[3]) if len(sys.argv)>3 else 1); m=net(); A=rd(sys.argv[1]); t=time.time(); q=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","24","-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p",sys.argv[2]],stdin=subprocess.PIPE)
    for f in A: q.stdin.write(up(m,f).tobytes())
    q.stdin.close(); q.wait(); print(sys.argv[1].split("/")[-1],len(A),"frames",round((time.time()-t)/len(A),2),"s each",flush=True)
