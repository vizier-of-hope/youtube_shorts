"""e13_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 13. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'bei_say': 33, 'gu_stop': 49, 'bei_three': 45, 'bei_door13': 93, 'gu_drunk13': 45, 'wrist13': 45, 'tao_wrist': 57, 'bei_past13': 69, 'zhou_dare': 73, 'qing_rise': 61, 'qing_let': 53, 'gu_what13': 49, 'gu_shove13': 41, 'pole13': 45, 'red_floor': 61, 'cake_floor': 65, 'gu_push13': 73, 'tao_save': 45, 'alarm13': 77, 'zhou_nothing': 85, 'bei_dead': 69, 'yu_who13': 41, 'tao_turn13': 45, 'zhou_turn13': 61, 'shen_me': 53, 'shen_doctor': 69}
OBJ=()   # objects and small figures
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e13_"+n,"e13_"+n,f)
    if what=="dd": q(f"dd_e13_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e13_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e13_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
