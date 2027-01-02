"""e20_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 20. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'dark20': 65, 'tao_cry20': 65, 'shen_blame': 69, 'yu_what20': 37, 'shen_lure': 65, 'yu_accused20': 61, 'gu_yes20': 65, 'circle20': 97, 'shen_calm20': 77, 'yu_all20': 89, 'gu_doubt20': 61, 'door20': 85, 'black20': 69, 'yu_lock20': 65, 'hole20': 61, 'shine20': 89, 'yu_key20': 61, 'yu_enter20': 45, 'trap20': 65, 'shut20': 45}
OBJ=('dark20', 'circle20', 'door20', 'black20', 'hole20', 'shine20', 'trap20', 'shut20')   # objects and small figures
V2=("dark20","yu_all20","gu_doubt20","trap20","yu_key20"); V3=()   # shots with a second direction (_2)
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e20_"+n,"e20_"+n,f)
    if n in V2: a=(f"e20_{n}_2",a[1],f)
    if n in V3: a=(f"e20_{n}_3",a[1],f)
    if what=="dd": q(f"dd_e20_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e20_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e20_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
