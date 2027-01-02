"""e15_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 15. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'shen_thrown': 93, 'gu_exactly': 69, 'shen_chain': 105, 'bei_apart': 53, 'zhou_apart': 45, 'gu_smoke': 37, 'tao_hide': 49, 'shen_goes': 73, 'yu_seat15': 97, 'lights15': 65, 'yu_notme15': 69, 'straps15': 69, 'shadow15': 81, 'yu_smell': 85, 'yu_light15': 65, 'tao_look15': 65, 'gu_sick15': 57, 'yu_notmine': 49, 'lipstick15': 85, 'yu_eight15': 97}
OBJ=("shen_chain","lights15","straps15","shadow15","lipstick15")   # objects and small figures
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e15_"+n,"e15_"+n,f)
    if n in ("yu_seat15","shen_goes","gu_smoke","yu_eight15"): a=(f"e15_{n}_2",a[1],f)
    if what=="dd": q(f"dd_e15_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e15_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e15_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
