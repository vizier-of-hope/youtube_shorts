"""e10_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 10. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'yu_wrote': 69, 'yu_hand10': 81, 'yu_tick10': 41, 'tao_woman': 57, 'dummy10': 61, 'yu_stand10': 73, 'yu_job': 93, 'yu_files': 77, 'tao_insane': 57, 'tunnel10': 53, 'yu_alone': 53, 'yu_dawn': 101, 'gu_threat': 69, 'yu_ahead': 89, 'gu_quiet': 57, 'shen_want': 57, 'yu_sister': 65, 'yu_down': 69, 'yu_truth': 105}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e10_"+n,"e10_"+n,f)
    if what=="dd": q(f"dd_e10_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e10_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("dummy10","tunnel10","yu_stand10") else [522],src=f"dd_e10_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
