"""e3_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 3. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'tao_cry':73,'shen_tao':109,'shen_order':45,'listen':49,'listen2':85,'yu_doubt':69,'yu_go':69,'yu_read':49,'qing_smile':65,'qing_board':93,'gone':73,'police':69,'yu_police':73,'yu_hands':49,'yu_hold':25,'bei_worry':57,'yu_fine':49,'bei_coat':65,'lookup':89,'yu_voice':69,'yu_tear':69}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e3_"+n,"e3_"+n,f)
    if what=="dd": q(f"dd_e3_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e3_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("yu_go","qing_board","gone","police","yu_hands") else [522],src=f"dd_e3_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
