"""prepclips.py : pick the takes, grade them and put them where the episode builder looks. NAME=FILE[:in-out[:slow]]"""
import sys,subprocess,os; from concurrent.futures import ThreadPoolExecutor
S="/home/user/youtube_shorts/build/work/"; O="/home/user/youtube_shorts/lasttrain/assets/acted/ep01/"; os.makedirs(O,exist_ok=True)
G="eq=contrast=0.90:brightness=0.012:saturation=0.86,curves=all='0/0.018 0.5/0.5 1/0.965',colorbalance=bs=0.02:gm=0.01"
P=dict(seven="c1_seven_b",ink="c1_ink",board="c1_board",walkin="c1_walkin",phone="c1_phone",tao_live="c1_tao_live_c:3-50:1.28",taobei="c1_taobei",doze="c1_doze_b:4-32:2.9",seven2="c1_seven2",stare="c1_stare",sit="c1_sit_b:5-37:1.95",nod="c1_nod",touch="c1_touch_b",window="c1_window",lurch="c1_lurch",pound2="c1_pound2_b",pound="c1_pound",group="c1_group")
def go(kv):
    n,v=kv; f,_,r=v.partition(":"); r,_,sl=r.partition(":"); src=S+f"wan/out/{f}.mp4"; vf=[]
    if not os.path.exists(src): return n+" missing"
    if r: a,b=map(int,r.split("-")); vf.append(f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS")
    if sl: vf.append(f"setpts={sl}*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    e=subprocess.run(["ffmpeg","-y","-loglevel","error","-threads","1","-i",src,"-vf",",".join(vf+[G]),"-c:v","libx264","-preset","slow","-crf","16","-pix_fmt","yuv420p",(O if "--raw" in sys.argv else S+"wan/graded_")+n+".mp4"],capture_output=True,text=True).stderr; return n+" "+(e[:200] or "ok")
if __name__=="__main__":
    ns=[a for a in sys.argv[1:] if a[0]!="-"] or list(P)
    with ThreadPoolExecutor(4) as ex: print("\n".join(ex.map(go,[(n,P[n]) for n in ns])))
