"""e4_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 4. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'door4': 65, 'turn': 65, 'yu_hear': 97, 'bei_knock': 61, 'gu_shout': 69, 'zhou_who': 65, 'nobody': 93, 'shen_wind': 65, 'yu_wind': 61, 'shen_wind2': 109, 'tao_rule': 65, 'relief': 73, 'yu_calm': 105, 'bei_ears': 65, 'yu_bei': 77, 'dark_door': 97, 'tao_phone': 89, 'tao_stream': 89, 'tao_end': 45}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e4_"+n,"e4_"+n,f)
    if what=="dd": q(f"dd_e4_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e4_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("door4","dark_door","nobody") else [522],src=f"dd_e4_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
