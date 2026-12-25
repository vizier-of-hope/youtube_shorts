"""prep2.py [NAME..] : put approved takes where the episode builder looks, at full size (704x1280, no shrinking, no extra grading). TAKES: NAME=FILE[:in-out]"""
import sys,subprocess,os; from concurrent.futures import ThreadPoolExecutor
S="/home/user/youtube_shorts/build/work/"; O="/home/user/youtube_shorts/lasttrain/assets/acted/ep01/"; os.makedirs(O,exist_ok=True)
import json; TAKES=json.load(open(S+"wan/takes.json"))
def go(kv):
    n,v=kv; f,_,r=v.partition(":"); src=S+f"wan/out/{f}.mp4"; vf=[]
    if not os.path.exists(src): return n+" MISSING "+f
    if r: a,b=map(int,r.split("-")); vf.append(f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS")
    e=subprocess.run(["ffmpeg","-y","-loglevel","error","-threads","1","-i",src]+(["-vf",",".join(vf)] if vf else [])+["-an","-c:v","libx264","-preset","slow","-crf","15","-pix_fmt","yuv420p",O+n+".mp4"],capture_output=True,text=True).stderr; return f"{n} {os.path.getsize(O+n+'.mp4')/1e6:.1f} MB {e[:200] or 'ok'}"
if __name__=="__main__":
    ns=sys.argv[1:] or list(TAKES)
    with ThreadPoolExecutor(3) as ex: print("\n".join(ex.map(go,[(n,TAKES[n]) for n in ns])))
