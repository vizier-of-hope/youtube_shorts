"""e21_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 21. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'yu_open21': 53, 'palm21': 57, 'yu_quiet21': 49, 'yu_lamp21': 89, 'old21': 77, 'depot21': 65, 'yu_depot21': 61, 'yu_dream21': 97, 'qing_crouch21': 85, 'qing_hear21': 73, 'yu_sees21': 57, 'pin21': 81, 'yu_cry21': 33, 'yu_she21': 41, 'shen_say21': 97, 'yu_think21': 81, 'shen_door21': 69, 'qing_up21': 57, 'shen_cold21': 57}
OBJ=('palm21', 'old21', 'depot21', 'pin21')   # objects and small figures
V2=("yu_open21","yu_quiet21","yu_lamp21","yu_dream21","qing_up21"); V3=()   # shots with a second direction (_2)
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e21_"+n,"e21_"+n,f)
    if n in V2: a=(f"e21_{n}_2",a[1],f)
    if n in V3: a=(f"e21_{n}_3",a[1],f)
    if what=="dd": q(f"dd_e21_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e21_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e21_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
