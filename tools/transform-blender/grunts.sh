# all five mass-production cars at once, then the data file       bash grunts.sh /path/to/python-with-bpy
cd "$(dirname "$0")"; for g in g1 g2 g3 g4 g5; do ${1:-python3} grunt.py $g > out/$g.log 2>&1 & done; wait; tail -qn1 out/g?.log | cut -c1-${W:-220}; python3 mkjs.py
