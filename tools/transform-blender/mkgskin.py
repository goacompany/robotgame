# the paint of the mass-production cars' panels as grunt_kit.py wants it: python3 mkgskin.py answer-of-gskin.js.json grunt-skin.npz
import json, sys, numpy as np
d = json.load(open(sys.argv[1])); o = {k.split('|')[0]: np.array(v, np.int16).reshape(-1, 3, 3) for k, v in d.items() if k.endswith('|paint')}
np.savez_compressed(sys.argv[2], **o); print(len(o), 'panels', sum(len(v) for v in o.values()), 'triangles')
