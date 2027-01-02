# post_a.sh EP : when the acted episode is built: technical checks, contact sheet (wan/x8.jpg), biggest jumps (wan/x7.jpg)
S=/tmp/claude-0/s/943993868521/scratchpad; cd /home/user/youtube_shorts; while pgrep -f "lasttrain.acted film $1\$" >/dev/null; do sleep 3; done; tail -3 $S/filmA$1.log
(PYTHONPATH=. $S/venv/bin/python $S/verify_a.py $1 2>&1 | grep -v ontconf > $S/v1.txt) & (PYTHONPATH=. $S/venv/bin/python $S/mixqa_a.py $1 2>&1 | grep -v ontconf > $S/v2.txt) & wait; cat $S/v1.txt $S/v2.txt
F=/home/user/youtube_shorts/lasttrain/acted/ep$(printf %02d $1).mp4; cd $S; ffmpeg -y -loglevel error -i $F -vf "fps=1/2.2,scale=247:-1,tile=10x3" -frames:v 1 wan/x8.jpg; vimg/bin/python wan/glitch.py $F 2>&1 | grep -v WARN | tail -1; date -u
