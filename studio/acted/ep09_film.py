"""e9_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 9. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'yu_home': 65, 'gu_search': 49, 'yu_away': 45, 'shen_soft': 49, 'shen_look': 81, 'yu_yield': 69, 'bag9': 69, 'tao_red': 57, 'gu_knew': 57, 'zhou_jiang': 37, 'bei_sister': 53, 'shen_white': 37, 'tao_white': 37, 'yu_name9': 89, 'zhou_alike': 69, 'gu_tricked': 61, 'tao_kill': 69, 'closing9': 61, 'yu_heart': 65, 'shen_rules': 77, 'yu_three': 57, 'yu_done': 85}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e9_"+n,"e9_"+n,f)
    if what=="dd": q(f"dd_e9_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e9_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("bag9","closing9") else [522],src=f"dd_e9_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
