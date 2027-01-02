"""e16_film.py dd|nd SEED PRIO [NAME..] : rehearsals (480x832, two steps) or finals (704x1280 from the rehearsal) of acted episode 16. frames = need + a little, slowed evenly afterwards"""
import sys,json; W="/tmp/claude-0/s/943993868521/scratchpad/wan/"; sys.path[:0]=[W]; from hq import q
NEED={'yu_onething': 69, 'qin_mine': 73, 'qin_table': 65, 'qin_ill': 77, 'qin_lie': 93, 'qin_seven': 65, 'yu_seven16': 41, 'papers16': 81, 'qin_cab': 61, 'switch16': 53, 'qin_last16': 85, 'yu_radio': 81, 'radio16': 73, 'yu_worry16': 73, 'yu_run16': 53, 'qin_floor16': 33, 'yu_qin16': 37, 'shen_check': 101, 'shen_care': 73, 'panel16': 53, 'button16': 37, 'tunnel16': 53, 'yu_end16': 65}
OBJ=("papers16","switch16","radio16","yu_run16","panel16","button16","tunnel16")   # objects and small figures
V2=('qin_ill','qin_lie','qin_seven','qin_table','yu_end16','yu_run16')   # shots with a second direction (_2)
V=sys.argv if __name__=='__main__' else ['','none','0','0']
what,seed,prio=V[1],int(V[2]),float(V[3]); N=V[4:] or list(NEED); t=0
for i,n in enumerate(N if what in ('dd','nd') else []):
    f=min(97,-(-(NEED[n]+3)//4)*4+1); t+=f; a=("e16_"+n,"e16_"+n,f)
    if n in V2: a=(f"e16_{n}_2",a[1],f)
    if what=="dd": q(f"dd_e16_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,w=480,h=832,ts=[1000,757],hold=.5)
    else: q(f"nd_e16_{n}_{seed}",*a,seed=seed,prio=prio+i*.0001,ts=[400] if n not in OBJ else [522],src=f"dd_e16_{n}_{seed}",hold=.5)
if what!="none": print(len(N),"jobs",t,"frames")
