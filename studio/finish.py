"""Upscale (Real-ESRGAN compact, BSD-3) and person cut-out (MediaPipe segmentation, refined against the photo)."""
import os,numpy as np,cv2,torch,torch.nn as nn,torch.nn.functional as F
HOME = os.environ.get("STUDIO", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "studio"))
D=HOME+"/models/"
class SR(nn.Module):
    def __init__(s):
        super().__init__(); b=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
        for _ in range(32): b+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
        s.body=nn.ModuleList(b+[nn.Conv2d(64,48,3,1,1)]); s.up=nn.PixelShuffle(4)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+F.interpolate(x,scale_factor=4,mode="nearest")
_sr=None
@torch.no_grad()
def upscale(rgb,scale=2.):
    global _sr
    if _sr is None: _sr=SR(); _sr.load_state_dict(torch.load(D+"sr/realesr-general-x4v3.pth",map_location="cpu",weights_only=True)["params"]); _sr.eval()
    h,w=rgb.shape[:2]; x=torch.from_numpy(rgb.copy()).float().permute(2,0,1)[None]/255
    with torch.autocast("cpu",torch.bfloat16): y=_sr(x)
    y=(y[0].float().permute(1,2,0).clamp(0,1).numpy()*255).astype(np.uint8); return cv2.resize(y,(round(w*scale),round(h*scale)),interpolation=cv2.INTER_AREA)
_sg=None
def guided(g,p,r,eps):
    b=lambda x: cv2.boxFilter(x,-1,(r,r)); mg,mp=b(g),b(p); a=(b(g*p)-mg*mp)/(b(g*g)-mg*mg+eps); return b(a)*g+b(mp-a*mg)
def cutout(rgb,reach=14):
    """alpha: rough person mask, then hair edges recovered from the difference to the plain backdrop"""
    global _sg
    import mediapipe as mp; from mediapipe.tasks import python as P; from mediapipe.tasks.python import vision as V
    if _sg is None: _sg=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=P.BaseOptions(model_asset_path=D+"mp/selfie_multiclass_256x256.tflite"),output_confidence_masks=True,output_category_mask=False))
    m=_sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb))).confidence_masks; m=1-np.squeeze(m[0].numpy_view()).astype(np.float32); f=rgb.astype(np.float32)/255; h,w=m.shape
    # masks and the smooth backdrop behind the person are low-frequency: work them out at 1/8 size
    q=8; sw,sh=w//q,h//q; k=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,n),max(3,n))); ms=cv2.resize(m,(sw,sh),interpolation=cv2.INTER_AREA); fs=cv2.resize(f,(sw,sh),interpolation=cv2.INTER_AREA); big=lambda z,i=cv2.INTER_LINEAR: cv2.resize(z.astype(np.float32),(w,h),interpolation=i)
    sure=big(cv2.erode((ms>.9).astype(np.uint8),k(sw//40|1)))>.99; aw=1-cv2.dilate((ms>.15).astype(np.uint8),k(sw//reach|1)); away=big(aw)>.99
    wt=aw.astype(np.float32); sg=sw/9; gb=lambda z,s: cv2.GaussianBlur(z,(0,0),s,borderType=cv2.BORDER_REFLECT); den=gb(wt,sg)[...,None]; back=big(np.where(den>.02,gb(fs*wt[...,None],sg)/np.maximum(den,1e-6),gb(fs*wt[...,None],sg*4)/np.maximum(gb(wt,sg*4)[...,None],1e-6)),cv2.INTER_CUBIC)
    # transparency at the edge: how far each pixel sits between the backdrop and the nearest solid colour of the person
    inn=cv2.erode((ms>.8).astype(np.uint8),k(sw//32|1)).astype(np.float32); near=lambda s_: (gb(fs*inn[...,None],s_),gb(inn,s_)[...,None]); n1,d1=near(3.); n2,d2=near(14.); fg=big(np.where(d1>.03,n1/np.maximum(d1,1e-6),n2/np.maximum(d2,1e-6)))
    v=fg-back; vv=(v*v).sum(2); am=np.clip(((f-back)*v).sum(2)/np.maximum(vv,1e-4),0,1); am=np.clip((am-.06)/.80,0,1); trust=np.clip((np.sqrt(vv)-.16)/.16,0,1); sm=np.clip((m-.45)/.4,0,1)
    dif=np.linalg.norm(f-back,axis=2); near=np.clip(cv2.GaussianBlur(m,(0,0),w/110)*4,0,1) if reach>=14 else np.clip((dif-.10)/.10,0,1); a=trust*am*near+(1-trust)*sm; a=np.maximum(a,np.clip((m-.6)/.3,0,1)*np.clip((dif-.05)/.07,0,1));          # solid parts the colour test misjudges, but never backdrop-coloured fringe
    a=np.where(sure,np.maximum(a,1),np.where(away,0,a)).astype(np.float32); g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    return np.where(trust>.5,a,np.clip(guided(g,a,9,1e-4),0,1)),back
