"""queue the clips: name -> [direction, starting picture, frames]"""
import json,sys; S="/home/user/youtube_shorts/build/work/wan/"
C=dict(sit=["sit","sit",65],pound=["pound","pound",61],touch=["touch","touch",73],taobei=["taobei2","taobei",97],lurch=["lurch2","lurch",85],group=["group","group",93],walkin=["walkin","walkin",69],phone=["phone","phone",69],
 window=["window","window",57],doze=["doze","doze",81],seven2=["seven2","seven2",73],stare=["stare","stare",65],ink=["ink","ink",77],nod=["nod","nod",85],board=["board","board",93],tao_live=["tao_live","tao_live",61],seven=["seven","seven",65],pound2=["pound2","pound2",49])
def q(n,seed=1,prio=1.,tag=""): e,i,f=C[n]; json.dump(dict(emb=e,img=S+f"start/{i}.png",w=480,h=832,frames=f,seed=seed,prio=prio),open(S+f"q/c1_{n}{tag}.json","w"))
if __name__=="__main__":
    for i,n in enumerate(C): q(n,prio=1+i*.01)
    print(len(C),sum(v[2] for v in C.values()))
