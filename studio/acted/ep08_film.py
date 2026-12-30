"""e8_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 8. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'yu_ask8': 69, 'tao_no8': 45, 'gu_no8': 41, 'yu_fast': 69, 'shen_nerves': 65, 'bei_yes': 53, 'bei_met': 93, 'gu_shut': 49, 'past8': 97, 'yu_why8': 73, 'bei_ticket': 93, 'tao_too': 89, 'zhou_mine': 61, 'tao_seventh': 61, 'shen_wait': 45, 'shen_count': 69, 'shen_turn': 65, 'shen_who': 65, 'yu_who8': 45}
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e8_"+n,"e8_"+n,f)
    if what=="dd": q(f"dd_e8_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e8_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in ("past8",) else [522],src=f"dd_e8_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
