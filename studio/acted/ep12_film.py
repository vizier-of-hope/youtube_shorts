"""e12_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 12. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'sisters12': 65, 'qing_cook': 85, 'qing_rain': 97, 'booth12': 53, 'city12': 73, 'yu_proud': 101, 'booth13': 101, 'qing_shop': 65, 'cake12': 45, 'qing_call': 89, 'yu_wait12': 53, 'plates12': 81, 'yu_found': 89, 'yu_night12': 73, 'yu_ear12': 61, 'door12': 81, 'yu_said12': 61, 'yu_which12': 45, 'yu_last12': 69}
OBJ=('city12','cake12','plates12','door12')   # objects and small figures
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e12_"+n,"e12_"+n,f)
    if what=="dd": q(f"dd_e12_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e12_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e12_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
