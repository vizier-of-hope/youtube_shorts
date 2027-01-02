"""e19_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 19. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'bei_tied19': 73, 'yu_let19': 77, 'yu_ask19': 73, 'tao_lie19': 49, 'yu_money19': 77, 'pocket19': 61, 'gu_shock19': 53, 'tao_cold19': 85, 'gu_rage19': 53, 'face19': 97, 'yu_soft19': 73, 'phone19': 37, 'tao_fear19': 61, 'listen19': 53, 'tao_listen19': 61, 'yu_again19': 45, 'yu_heard19': 93, 'eyes19': 73, 'yu_look19': 45, 'shen_back19': 25, 'dark19': 37}
OBJ=('pocket19', 'face19', 'phone19', 'listen19', 'eyes19', 'dark19')   # objects and small figures
V2=("tao_fear19","tao_lie19","bei_tied19","yu_let19","tao_cold19","gu_shock19","gu_rage19"); V3=()   # shots with a second direction (_2)
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e19_"+n,"e19_"+n,f)
    if n in V2: a=(f"e19_{n}_2",a[1],f)
    if n in V3: a=(f"e19_{n}_3",a[1],f)
    if what=="dd": q(f"dd_e19_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e19_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e19_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
