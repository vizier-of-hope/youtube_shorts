"""e18_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 18. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'gu_accuse18': 61, 'shen_hands': 85, 'bei_deny': 77, 'bei_inside': 77, 'glass18': 85, 'cut18': 73, 'fall18': 85, 'yu_pick18': 57, 'gu_what18': 53, 'yu_date18': 69, 'fist18': 61, 'yu_where18': 45, 'grab18': 61, 'yu_beg18': 57, 'bei_cant': 41, 'yu_tell18': 49, 'whisper18': 81, 'bei_whisper': 57, 'others18': 29, 'yu_know18': 77, 'bei_guard': 81}
OBJ=("glass18","cut18","fall18","fist18")   # objects and small figures
V2=("bei_guard","yu_beg18","yu_tell18","gu_accuse18","yu_date18"); V3=("bei_cant","bei_inside","bei_deny")   # shots with a second direction (_2)
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e18_"+n,"e18_"+n,f)
    if n in V2: a=(f"e18_{n}_2",a[1],f)
    if n in V3: a=(f"e18_{n}_3",a[1],f)
    if what=="dd": q(f"dd_e18_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e18_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e18_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
