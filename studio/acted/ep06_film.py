"""e6_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 6. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'gu_yell': 73, 'gu_price': 57, 'gu_cards': 61, 'yu_money': 85, 'gu_read': 41, 'listen6': 85, 'speaker6': 65, 'yu_call': 73, 'zhou_white': 81, 'gu_off': 49, 'gu_never': 93, 'yu_told': 53, 'gu_mute': 77, 'tao_back': 77, 'shen_sit': 85, 'gu_obey': 77, 'shen_still': 81, 'yu_name': 97, 'yu_name2': 69}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e6_"+n,"e6_"+n,f)
    if what=="dd": q(f"dd_e6_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e6_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("speaker6",) else [522],src=f"dd_e6_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
