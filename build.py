#!/usr/bin/env python3
"""Joins src/* (in file-name order) into ruin-city.html, the single file that is played and published.
Usage: python3 build.py            # rebuild ruin-city.html
       python3 build.py --check    # exit 1 if ruin-city.html is not what src/ builds"""
import os, sys, re, base64, zlib
# long base64 strings go into the page in 91 signs instead of 64 (read by txU8 in 01a-text-data.js): 13 bits in two signs
A = [chr(c) for c in range(33, 127) if c not in (34, 60, 92)]
P2 = [A[v % 91] + A[v // 91] for v in range(8192)]
def tx(m):
    b = base64.b64decode(m.group(2)); k = len(b); r = []
    if m.group(1): k = int(m.group(1)[1:-1])        # packed already, harder than here (tools/zop.py)
    else:
        c = zlib.compressobj(9, 8, -15, 9); z = c.compress(b) + c.flush()
        if len(z) < k * .95: b = z             # packed where it helps (V392); txU8 unpacks it
    n = len(b); h = '~%d' % n + (',%d' % k if n < k else '')
    for i in range(0, n, 13):
        v = int.from_bytes(b[i:i + 13], 'little')
        r.append(''.join([P2[v >> s & 8191] for s in range(0, 104, 13)]))
    return '"%s:%s"' % (h, ''.join(r))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
F = sorted(os.listdir(D)); out = ''
# all files share one scope: a second function of the same name would silently take the place of the first (V378 turned the city's buildings white that way)
seen = {}
for f in F:
    for n in re.findall(r'^(?:async )?function\*?\s*([\w$]+)', open(os.path.join(D, f), encoding='utf-8').read(), re.M):
        if n in seen: sys.exit('two functions are called %s: %s and %s' % (n, seen[n], f))
        seen[n] = f
for i, f in enumerate(F):
    # between two source files the page may draw and answer; every file ends at the top level of the game's async function
    if i > 1: out += 'await ldStep();\n'
    out += re.sub(r'"(z\d+:)?([A-Za-z0-9+/]{400,}={0,2})"', tx, open(os.path.join(D, f), encoding='utf-8').read())
    if not out.endswith('\n'): out += '\n'
T = os.path.join(os.path.dirname(D), 'ruin-city.html')
if '--check' in sys.argv:
    sys.exit(0 if open(T, encoding='utf-8').read() == out else 1)
open(T, 'w', encoding='utf-8').write(out)
print('built', T, len(out), 'bytes from', len(os.listdir(D)), 'files')
