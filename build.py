#!/usr/bin/env python3
"""Joins src/* (in file-name order) into ruin-city.html. The long data of a source file (40 kB of base64 and more) goes into a file of its own,
data/<name>-<hash>.js, which the page fetches beside itself, and so does the code (data/game-<hash>.js): the page itself stays small. Publish the page with all of data/.
Usage: python3 build.py                  # rebuild ruin-city.html and data/
       python3 build.py --check          # exit 1 if they are not what src/ builds
       python3 build.py --single x.html  # everything in one file, for tests from another folder"""
import os, sys, re, base64, zlib, hashlib
SINGLE = sys.argv[sys.argv.index('--single') + 1] if '--single' in sys.argv else None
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
F = sorted(os.listdir(D)); out = ''; DATA = {}; LONG = re.compile(r'"(z\d+:)?([A-Za-z0-9+/]{400,}={0,2})"')
# all files share one scope: a second function of the same name would silently take the place of the first (V378 turned the city's buildings white that way)
seen = {}
for f in F:
    for n in re.findall(r'^(?:async )?function\*?\s*([\w$]+)', open(os.path.join(D, f), encoding='utf-8').read(), re.M):
        if n in seen: sys.exit('two functions are called %s: %s and %s' % (n, seen[n], f))
        seen[n] = f
for i, f in enumerate(F):
    # between two source files the page may draw and answer; every file ends at the top level of the game's async function
    if i > 1: out += 'await ldStep();\n'
    t = open(os.path.join(D, f), encoding='utf-8').read()
    if not SINGLE and sum(len(m.group(0)) for m in LONG.finditer(t)) >= 40000:
        # a data file sets RD[k] = [strings]; the page waits for it (RDP, 00-page-head) right before the source file that reads it and lets go of it after
        k = f.split('.')[0]; L = []
        def ref(m): L.append(tx(m)); return 'RD["%s"][%d]' % (k, len(L) - 1)
        t = LONG.sub(ref, t); c = 'RD["%s"]=[\n%s];\n' % (k, ',\n'.join(L))
        DATA[k] = ('%s-%s.js' % (k, hashlib.sha256(c.encode()).hexdigest()[:8]), c)
        t = 'await RDP["%s"];\n%s\ndelete RD["%s"];\n' % (k, t.rstrip('\n'), k)
    else: t = LONG.sub(tx, t)
    out += t
    if not out.endswith('\n'): out += '\n'
# the game's own script too, so that the menu is on the screen before the browser has to read it
G0 = '<script>\n// the whole game is one async function'
if not SINGLE:
    a = out.index(G0) + 9; b = out.index('</script>', a); c = 'RD.game=1;\n' + out[a:b]
    DATA = {'game': ('game-%s.js' % hashlib.sha256(c.encode()).hexdigest()[:8], c), **DATA}; out = out[:a - 9] + out[b + 10:]
assert out.count('/*DATA*/[]') == 1; out = out.replace('/*DATA*/[]', '[' + ','.join('["%s","data/%s"]' % (k, n) for k, (n, c) in DATA.items()) + ']')
R = os.path.dirname(D); T = os.path.join(R, 'ruin-city.html'); DD = os.path.join(R, 'data'); W = {n: c for n, c in DATA.values()}
if SINGLE: open(SINGLE, 'w', encoding='utf-8').write(out); print('built', SINGLE, len(out), 'bytes'); sys.exit()
old = set(os.listdir(DD)) if os.path.isdir(DD) else set()
rd = lambda p: open(p, encoding='utf-8').read()
if '--check' in sys.argv: sys.exit(0 if rd(T) == out and old == set(W) and all(rd(os.path.join(DD, n)) == c for n, c in W.items()) else 1)
os.makedirs(DD, exist_ok=True)
for n in old - set(W):
    if re.fullmatch(r'[\w-]+-[0-9a-f]{8}\.js', n): os.remove(os.path.join(DD, n))
for n, c in W.items(): open(os.path.join(DD, n), 'w', encoding='utf-8').write(c)
open(T, 'w', encoding='utf-8').write(out); m = lambda b: '%.2f MB' % (b / 1048576)
size = len(out.encode()); print('built', T, m(size), 'of 16 MB from', len(F), 'files;', len(W), 'data files', m(sum(len(c.encode()) for c in W.values())))
