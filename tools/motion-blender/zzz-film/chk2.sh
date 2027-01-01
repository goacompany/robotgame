cd /tmp/claude-0/s/348376429559/scratchpad/z1;bash chk.sh 4 | grep -v above
cd f;for k in 0 1 2;do (DJ=n$k.json timeout 100 ../../v/bin/python self.py > ns$k.txt)& done;wait;cd ..;python3 cmp.py ../z1bak/f f|grep -v "was ([0-9]"
python3 cmp.py ../z1bak/f f|grep part25
