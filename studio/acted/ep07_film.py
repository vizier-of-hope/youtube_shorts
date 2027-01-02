"""e7_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 7. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'zhou_rail': 89, 'yu_know': 53, 'zhou_drove': 49, 'zhou_twelve': 69, 'brake7': 33, 'tao_stop': 61, 'tunnel7': 73, 'stopped7': 53, 'zhou_four': 85, 'zhou_count': 49, 'watch7': 41, 'moves7': 57, 'yu_how': 69, 'zhou_guess': 45, 'yu_sure': 57, 'zhou_night': 73, 'yu_night': 45, 'zhou_cry': 85, 'shen_enough': 61, 'known7': 85}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e7_"+n,"e7_"+n,f)
    if what=="dd": q(f"dd_e7_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e7_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("brake7","tunnel7","stopped7","watch7","moves7") else [522],src=f"dd_e7_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
