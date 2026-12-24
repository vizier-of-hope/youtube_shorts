"""LivePortrait on CPU as an expression editor: one photo in, any expression / mouth shape / blink / head turn out."""
import sys,os,yaml,numpy as np,cv2,torch
L=os.path.join(os.environ.get("STUDIO",os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"build","studio")),"models","lp","")          # a checkout of LivePortrait with its liveportrait/ weights
sys.path.insert(0,L)
from src.modules.spade_generator import SPADEDecoder
from src.modules.warping_network import WarpingNetwork
from src.modules.motion_extractor import MotionExtractor
from src.modules.appearance_feature_extractor import AppearanceFeatureExtractor
from src.modules.stitching_retargeting_network import StitchingRetargetingNetwork
from src.utils.camera import headpose_pred_to_degree, get_rotation_matrix
W=L+"pretrained_weights/liveportrait/"
def ld(p): return torch.load(p,map_location="cpu",weights_only=True)
class LP:
    def __init__(s,threads=4):
        torch.set_num_threads(threads); P=yaml.safe_load(open(L+"src/config/models.yaml"))["model_params"]; g=lambda M,k,f:(lambda m:(m.load_state_dict(ld(W+"base_models/"+f)),m.eval())[1])(M(**P[k+"_params"]))
        s.F=g(AppearanceFeatureExtractor,"appearance_feature_extractor","appearance_feature_extractor.pth"); s.M=g(MotionExtractor,"motion_extractor","motion_extractor.pth"); s.W=g(WarpingNetwork,"warping_module","warping_module.pth"); s.G=g(SPADEDecoder,"spade_generator","spade_generator.pth")
        c=ld(W+"retargeting_models/stitching_retargeting_module.pth"); q=P["stitching_retargeting_module_params"]; s.R={}
        for k,n in (("stitching","retarget_shoulder"),("lip","retarget_mouth"),("eye","retarget_eye")): m=StitchingRetargetingNetwork(**q[k]); m.load_state_dict({a.replace("module.",""):b for a,b in c[n].items()}); s.R[k]=m.eval()
    @torch.no_grad()
    def source(s,rgb,eye=.38,lip=0.):
        """rgb: square crop around the face. eye/lip: open ratios measured on the source"""
        x=torch.from_numpy(cv2.resize(rgb,(256,256),interpolation=cv2.INTER_AREA)).float().permute(2,0,1)[None]/255
        s.f=s.F(x); k=s.M(x); s.kp=k["kp"].view(1,21,3); s.ex=k["exp"].view(1,21,3); s.t=k["t"]; s.sc=k["scale"]; s.pyr=[headpose_pred_to_degree(k[a]) for a in ("pitch","yaw","roll")]; s.e0,s.l0=eye,lip; s.x=s._kp(s.ex,(0,0,0))
    def _kp(s,ex,d): x=s.kp@get_rotation_matrix(*[a+b for a,b in zip(s.pyr,d)])+ex; x=x*s.sc[...,None]; x[:,:,:2]+=s.t[:,None,:2]; return x
    @torch.no_grad()
    def render(s,smile=0,brow=0,furrow=0,drop=0,eye=None,lip=None,aaa=0,eee=0,woo=0,gaze=(0,0),pitch=0,yaw=0,roll=0,bf16=True):
        d=torch.zeros_like(s.ex); a=lambda i,j,v: d.__setitem__((0,i,j),d[0,i,j]+v)
        for i,j,v in ((20,1,-.01),(14,1,-.02),(17,1,.0065),(17,2,.003),(13,1,-.00275),(16,1,-.00275),(3,1,-.0035),(7,1,-.0035)): a(i,j,v*(smile-drop*.55))
        b=brow*22; a(1,1,b*.001); a(2,1,-b*.001); u=-furrow*24; a(1,0,-u*.001); a(2,0,u*.001); a(1,1,u*.0003); a(2,1,-u*.0003)
        for i,j,v in ((14,1,.001),(3,1,-.0005),(7,1,-.0005),(17,2,-.0005)): a(i,j,v*eee)
        for i,j,v in ((20,2,-.001),(20,1,-.001),(14,1,-.001)): a(i,j,v*woo)
        for i,j,v in ((19,1,.001),(19,2,.0001),(17,1,-.0001)): a(i,j,v*aaa)
        gx,gy=gaze; a(11,0,gx*(.0007 if gx>0 else .001)); a(15,0,gx*(.001 if gx>0 else .0007)); a(11,1,-gy*.001); a(15,1,-gy*.001)
        x=s._kp(s.ex+d,(pitch,yaw,roll))
        if eye is not None: x=x+s.R["eye"](torch.cat([s.x.view(1,-1),torch.tensor([[s.e0,s.e0,eye]])],1)).view(1,21,3)
        if lip is not None: x=x+s.R["lip"](torch.cat([s.x.view(1,-1),torch.tensor([[s.l0,lip]])],1)).view(1,21,3)
        r=s.R["stitching"](torch.cat([s.x.view(1,-1),x.view(1,-1)],1)); x=x+r[:,:63].view(1,21,3); x[...,:2]+=r[:,63:65].view(1,1,2)
        with torch.autocast("cpu",torch.bfloat16,enabled=bf16): o=s.G(feature=s.W(s.f,kp_source=s.x,kp_driving=x)["out"])
        return (o[0].float().permute(1,2,0).clamp(0,1).numpy()*255).astype(np.uint8)
