"""e5_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 5. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'tao_who': 65, 'phone_floor': 69, 'gu_mock': 77, 'look2': 61, 'zhou_no': 73, 'zhou_pale': 61, 'ghost': 97, 'ghost2': 65, 'red_platform': 73, 'bei_her': 37, 'red_close': 53, 'dark_again': 73, 'tao_no': 69, 'silent': 73, 'yu_ask': 57, 'tao_lie': 61, 'tao_shake': 89, 'yu_see': 65, 'yu_ink': 105}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e5_"+n,"e5_"+n,f)
    if what=="dd": q(f"dd_e5_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e5_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("phone_floor","ghost","red_platform","dark_again") else [522],src=f"dd_e5_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
