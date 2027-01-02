"""need.py EPISODE : frames each shot of an acted episode needs -> wan/need.json (run with the render environment, from the project folder)"""
import sys,json; from lasttrain.acted import build
N={}
for s in build(int(sys.argv[1])).shots:
    if s["type"]=="clip": N[s["name"]]=max(N.get(s["name"],0),max(1,int(s["d"]*24))+2)
json.dump(N,open("/home/user/youtube_shorts/build/work/wan/need.json","w")); print(N)
