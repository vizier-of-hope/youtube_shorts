"""e14_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 14. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'shen_kneel14': 97, 'shen_sorry': 89, 'shen_tears': 81, 'shen_hate': 69, 'shen_hands14': 45, 'yu_almost': 57, 'yu_then14': 57, 'bei_still14': 41, 'gu_still14': 37, 'yu_dead14': 61, 'tao_wind14': 57, 'bei_notwind': 69, 'tao_ears14': 53, 'yu_why14': 57, 'zhou_locked': 73, 'lock14': 57, 'key14': 49, 'gu_notme': 57, 'yu_who14': 49, 'shen_silent14': 49, 'depot14': 105, 'yu_gone14': 45, 'yu_key14': 77, 'yu_eyes14': 69}
OBJ=("depot14",)   # objects and small figures
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e14_"+n,"e14_"+n,f)
    if what=="dd": q(f"dd_e14_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e14_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e14_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
