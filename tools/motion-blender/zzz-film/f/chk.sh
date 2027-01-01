# chk.sh f0 f1 step x|s|xs
cd /tmp/claude-0/s/348376429559/scratchpad/z1/f; PY=/tmp/claude-0/s/348376429559/scratchpad/v/bin/python
time $PY dump.py "[$1,$2,$3]"; case $4 in *x*) timeout 100 $PY xchk.py > x.txt; awk '{print}' x.txt | cut -c1-170;; esac; case $4 in *s*) timeout 110 $PY self.py > self.txt; cut -c1-200 self.txt;; esac
