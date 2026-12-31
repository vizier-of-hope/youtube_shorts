"""e15_tests.py PRIO SEEDS NAME.. : small test pictures for acted episode 15 (three steps, five frames)"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
J=json.load(open(W+"e15.json")); N=sys.argv[3:] or [k[5:] for k in J if k.startswith("E15F_")]
for s in sys.argv[2].split(","):
    for i,n in enumerate(N): q(f"E15F_{n}_{s}","E15F_"+n,None,5,seed=int(s),prio=float(sys.argv[1])+int(s)*.01+i*.0001,w=480,h=832,ts=[1000,757,522])
print(len(N),"pictures")
