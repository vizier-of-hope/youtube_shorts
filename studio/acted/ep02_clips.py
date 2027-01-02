"""e2_clips.py stage [NAME..]          : three quick small stagings of each shot from text -> out/E2F_NAME_{1,2,3}
   e2_clips.py still NAME:SEED ..      : the picked staging finished at 704x1280        -> out/E2S_NAME
   e2_clips.py daily [NAME[:SEED] ..]  : rehearsals from the start pictures             -> out/d2_NAME_SEED
   e2_clips.py final NAME:SEED ..      : finish approved rehearsals at 704x1280         -> out/n2_NAME_SEED"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hq import q
#  frames to film: what the edit needs + 8 soft ones at the start, rounded up to 4k+1
C=json.load(open("/home/user/youtube_shorts/build/work/wan/e2_frames.json")); N=list(C)
if __name__=="__main__":
    w=sys.argv[1]; a=[x.split(":") for x in sys.argv[2:]] or [[n] for n in N]
    for i,x in enumerate(a):
        n=x[0]; s=int(x[1].split(",")[0]) if len(x)>1 else 11; f=C[n]
        if w=="stage": [q(f"E2F_{n}_{z}","E2F_"+n,None,5,seed=z,prio=1+z*.1+i*.001,w=480,h=832) for z in ((1,2,3) if len(x)<2 else map(int,x[1].split(",")))]
        elif w=="still": q(f"E2S_{n}","E2F_"+n,None,5,seed=s,prio=3+i*.01,ts=[522],src=f"E2F_{n}_{s}")
        elif w=="daily": q(f"d2_{n}_{s}","e2_"+n,"e2_"+n,f,seed=s,prio=1+i*.01,w=480,h=832,ts=[1000,757],hold=.5)
        else: q(f"n2_{n}_{s}","e2_"+n,"e2_"+n,f,seed=s,prio=2+N.index(n)*.01,ts=[522],src=f"d2_{n}_{s}",hold=.5)
