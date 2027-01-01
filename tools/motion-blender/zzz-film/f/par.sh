# par.sh : crossings between the robots, three stretches at once
cd /tmp/claude-0/s/348376429559/scratchpad/z1/f;PY=../../v/bin/python;st=${1:-4};lo=${2:-90};hi=${3:-712};w=$(((hi-lo)/3))
for k in 0 1 2;do $PY dump.py "[$((lo+k*w)),$((lo+k*w+w)),$st]" d$k.json >/dev/null;done
for k in 0 1 2;do (DJ=d$k.json timeout 100 $PY ${4:-xchk.py} > x$k.txt)& done;wait;cat x0.txt x1.txt x2.txt|cut -c1-${5:-150}
