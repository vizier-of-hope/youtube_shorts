"""e17_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 17. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'zhou_wires': 97, 'zhou_stop17': 57, 'gu_driver': 73, 'yu_calm17': 89, 'yu_wall17': 81, 'yu_plan17': 81, 'tao_crash': 53, 'zhou_track': 57, 'works17': 57, 'rails17': 29, 'tao_mum': 77, 'gu_fault': 53, 'yu_guilt17': 81, 'doors17': 61, 'shen_think': 89, 'shen_where': 57, 'bei_asked': 45, 'bei_stammer': 41, 'stares17': 57, 'sleeve17': 77}
OBJ=("works17","rails17","doors17","sleeve17")   # objects and small figures
V2=("tao_mum","bei_asked")   # shots with a second direction (_2)
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e17_"+n,"e17_"+n,f)
    if n in V2: a=(f"e17_{n}_2",a[1],f)
    if what=="dd": q(f"dd_e17_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e17_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e17_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
