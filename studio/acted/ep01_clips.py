"""plan.py daily [NAME[:SEED]..]  : cheap low-res rehearsals (first two steps) -> out/d_NAME_SEED
   plan.py final NAME:SEED ..      : finish approved rehearsals at 704x1280   -> out/n_NAME_SEED"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from hq import q
#       clip     direction   start    frames
C=dict(arrive=("h_arrive","arrive",45),board=("h_board","board",49),walkin=("h_walkin2","walkin",65),seven=("h_seven","seven",65),ink=("h_ink","ink",77),phone=("h_phone","phone",65),
 tao_live=("h_tao3","tao2",61),taobei=("h_taobei","taobei",61),bei=("h_bei2","bei",61),doze=("h_doze","doze",81),seven2=("h_seven2","seven2",69),stare=("h_stare","stare",61),sit=("h_sit","sit",61),
 nod=("h_nod","nod",81),touch=("h_touch","touch",69),window=("h_window2","window",49),lurch=("h_lurch","lurch",45),pound2=("h_pound2","pound2",33),pound=("h_pound","pound",57),group=("h_group","group",53),yuup=("h_yuup","yuup",45))
if __name__=="__main__":
    a=[x.split(":") for x in sys.argv[2:]] or [[n] for n in C]
    for i,x in enumerate(a):
        n=x[0]; s=int(x[1]) if len(x)>1 else 11; e,st,f=C[n]
        if sys.argv[1]=="daily": q(f"d_{n}_{s}",e,st,f,seed=s,prio=1+i*.01,w=480,h=832,ts=[1000,757],hold=.5)
        else: q(f"n_{n}_{s}",e,st,f,seed=s,prio=2+list(C).index(n)*.01,ts=[522],src=f"d_{n}_{s}",hold=.5)
