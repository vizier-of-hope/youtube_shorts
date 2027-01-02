"""e22_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 22. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'yu_knock22': 73, 'tao_hear22': 53, 'shen_wind22': 61, 'yu_same22': 77, 'bei_shout22': 61, 'tao_open22': 53, 'shen_wait22': 73, 'zhou_wait22': 49, 'gu_wait22': 61, 'silent22': 73, 'yu_slide22': 101, 'knuckles22': 61, 'qing_knock22': 61, 'yu_why22': 101, 'qing_voice22': 73, 'qing_smile22': 81, 'yu_sorry22': 77, 'door22': 33, 'tao_wind22': 53, 'bei_no22': 49, 'bei_again22': 97, 'bei_last22': 73}
OBJ=('silent22', 'knuckles22', 'door22')   # objects and small figures
V2=('tao_open22', 'qing_smile22', 'qing_voice22', 'shen_wind22'); V3=()   # shots with a second direction (_2)
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e22_"+n,"e22_"+n,f)
    if n in V2: a=(f"e22_{n}_2",a[1],f)
    if n in V3: a=(f"e22_{n}_3",a[1],f)
    if what=="dd": q(f"dd_e22_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e22_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e22_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
