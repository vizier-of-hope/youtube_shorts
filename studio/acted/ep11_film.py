"""e11_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 11. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'yu_notrules': 85, 'room11': 101, 'gu_where': 53, 'yu_more': 57, 'bei_state': 49, 'tao_state': 45, 'gu_state': 29, 'zhou_state': 37, 'shen_state': 57, 'yu_unchanged': 69, 'yu_recite': 85, 'zhou_sent': 73, 'yu_forgot': 77, 'tao_false': 65, 'yu_reverse': 45, 'yu_six11': 69, 'gu_nonsense': 41, 'yu_true': 69, 'tao_which': 41, 'yu_silent11': 49, 'yu_glass11': 69}
OBJ=()   # objects and small figures
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e11_"+n,"e11_"+n,f)
    if what=="dd": q(f"dd_e11_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e11_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e11_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
