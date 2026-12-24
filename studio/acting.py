"""python studio/acting.py WHO PHOTO.png [EXPRESSION ...] : one photo -> every expression, mouth shape and blink the screenplay needs.
Output work/WHO/EXPR_{base,m1,m2,m3,m4,b1,b2}.png on the source photo's own canvas (scaled by UP)."""
import sys,time,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from expressions import *; from finish import HOME
S=HOME+"/"
import mediapipe as mp; from mediapipe.tasks import python as MP; from mediapipe.tasks.python import vision as MV
_fl=None
def marks(rgb):
    global _fl
    if _fl is None: _fl=MV.FaceLandmarker.create_from_options(MV.FaceLandmarkerOptions(base_options=MP.BaseOptions(model_asset_path=S+"models/mp/face_landmarker.task"),num_faces=1))
    r=_fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(rgb))).face_landmarks
    return np.array([(p.x*rgb.shape[1],p.y*rgb.shape[0]) for p in r[0]],np.float32) if r else None
def ratios(p):
    d=lambda a,b: float(np.linalg.norm(p[a]-p[b])); return (d(159,145)/d(33,133)+d(386,374)/d(263,362))/2, d(13,14)/d(78,308)
EXPR=dict(calm={},smile=dict(smile=.62,eye=-.04),cold=dict(brow=-.42,eye=-.06),doubt=dict(furrow=.6,brow=.1,gaze=(9,0),eye=-.05),worry=dict(furrow=.62,brow=.42,drop=.3),fear=dict(brow=.65,furrow=.4,eye=.07,drop=.2,open=16),
 shock=dict(brow=.85,eye=.10,open=34),sad=dict(brow=.42,furrow=.5,drop=.6,eye=-.03,gaze=(0,-3)),cry=dict(brow=.5,furrow=.9,drop=.85,eye=-.08,open=8),sleep=dict(eye=-1))
MOUTH=dict(m1=dict(aaa=22),m2=dict(aaa=46),m3=dict(aaa=74),m4=dict(aaa=40,woo=-14))
NEED=dict(wan="doubt fear calm cold sad cry shock smile sleep",yuan="smile cold calm worry shock",xuman="smile calm cold doubt shock fear sad",suhe="smile sad calm worry shock fear",chen="worry calm cold sad",mom="doubt worry cold smile calm",xiaoma="worry calm",xiaoman="fear calm")
OWN={("suhe","sad"):dict(eye=-.01,furrow=.75,brow=.25,drop=.55,gaze=(0,-2))}          # adjustments for one face
def crop_of(p):
    c=(p.min(0)+p.max(0))/2; r=float((p.max(0)-p.min(0)).max())*1.02; return c[0],c[1]-r*.10,r     # half-size of the square
def go(who,src,threads=4,only=None):
    I=cv2.imread(src)[:,:,::-1].copy(); p=marks(I); cx,cy,r=crop_of(p); n=int(2*r); M=np.float32([[n/(2*r),0,-(cx-r)*n/(2*r)],[0,n/(2*r),-(cy-r)*n/(2*r)]]); C=cv2.warpAffine(I,M,(n,n),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    e0,l0=ratios(p); L=LP(threads); L.source(C,e0,l0); os.makedirs(S+f"work/{who}",exist_ok=True); np.save(S+f"work/{who}/crop.npy",np.array([cx,cy,r])); np.save(S+f"work/{who}/marks.npy",p); cv2.imwrite(S+f"work/{who}/src.png",I[:,:,::-1]); print(who,"eye",round(e0,3),"lip",round(l0,3),"crop",round(cx),round(cy),round(r),flush=True)
    def shot(name,ex,m=None,blink=0):
        k={a:b for a,b in ex.items() if a not in("eye","open")}; de=ex.get("eye",0); eye=None
        if blink: eye=e0*(1-blink)*(1 if blink<1 else 0)
        elif de<=-1: eye=0.
        elif de: eye=max(.05,e0+de)
        a=ex.get("open",0)
        if m: 
            for q,v in MOUTH[m].items(): k[q]=k.get(q,0)+v
        k["aaa"]=k.get("aaa",0)+a*(1 if not m else .5); cv2.imwrite(S+f"work/{who}/{name}.png",L.render(eye=eye,**k)[:,:,::-1])
    shot("ref",{})
    for e in (only or NEED[who].split()):
        if os.path.exists(S+f"work/{who}/{e}_b2.png") or (e=="sleep" and os.path.exists(S+f"work/{who}/sleep_base.png")): continue
        t=time.time(); X={**EXPR[e],**OWN.get((who,e),{})}; shot(e+"_base",X)
        if e!="sleep":
            for m in MOUTH: shot(f"{e}_{m}",X,m)
            shot(e+"_b1",X,blink=.55); shot(e+"_b2",X,blink=1)
        print(" ",e,round(time.time()-t,1),"s",flush=True)
if __name__=="__main__": go(sys.argv[1],sys.argv[2],only=sys.argv[3:] or None)
