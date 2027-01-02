"""mk.py N : tools of acted episode N out of those of episode 18 (NEED from the plan), plus waits; F is filled in by hand afterwards"""
import sys,re,subprocess,json
n=int(sys.argv[1]); S="/tmp/claude-0/s/943993868521/scratchpad/"; R="/home/user/youtube_shorts"
pl=subprocess.run([S+"venv/bin/python","-m","lasttrain.acted","plan",str(n)],cwd=R,capture_output=True,text=True).stdout; need=eval(re.search(r"\{.*?\}",pl)[0]); J=json.load(open(S+f"wan/e{n}.json")); need={k:v for k,v in need.items() if f"E{n}F_{k}" in J}
for f in ("e18_film.py","e18_faces.py","go_e18.sh","keep18.py","e18_retouch.py","e18_grade.py","ready_l18.py","e18_group.sh"):
    t=open(S+"wan/"+f).read()
    for a,b in (("e18",f"e{n}"),("E18",f"E{n}"),("ep18",f"ep{n}"),("episode 18",f"episode {n}"),("l18",f"l{n}"),("f18",f"f{n}"),("compare.py 18",f"compare.py {n}"),("keep18",f"keep{n}")): t=t.replace(a,b)
    if f=="e18_film.py":
        t=re.sub(r"NEED=\{.*?\}","NEED="+repr(need),t); obj=tuple(k for k in need if not re.match("(yu|qing|shen|tao|bei|gu|qin|zhou)_",k)); t=re.sub(r"OBJ=\(.*?\)","OBJ="+repr(obj),t); t=re.sub(r"V2=\(.*?\); V3=\(.*?\)","V2=(); V3=()",t)
    if f=="go_e18.sh": t=re.sub(r"for n in .*?; do","for n in "+" ".join(need)+"; do",t)
    if f=="e18_retouch.py": t=re.sub(r"SIGNS=dict\(.*\)","SIGNS=dict()",t); t=re.sub(r'        if n=="fist18".*\n',"",t); t=re.sub(r'        if n==.sleeve18.*\n',"",t)
    if f=="e18_faces.py": t=re.sub(r"\nF=\{.*\}\n","\nF={}\n",t); t=re.sub(r"PL=\{.*?\}","PL={}",t)
    if f=="e18_grade.py": i=t.index("GRADE={"); t=t[:i]+"GRADE={}\nCUT={}\n" if "CUT=" in t else t[:i]+"GRADE={}\n"
    open(S+"wan/"+f.replace("18",str(n)),"w").write(t)
json.dump({k:f"nd_e{n}_{k}_11" for k in need},open(S+f"wan/e{n}_takes.json","w"),indent=1); print(need)
