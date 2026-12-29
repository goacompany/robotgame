# packs the long data strings of src/ harder than build.py does by itself: "<base64>" -> "z<bytes>:<base64 of the deflated bytes>", found by zopfli (pip install zopfli),
# where that saves more than a hundred bytes. The page unpacks them as any other string it deflated (txU8 in 01a). A file made again by its tool is plain base64 once more: run this again.
#   python3 tools/zop.py
import re, os, base64, zlib
from multiprocessing import Pool
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/')
def one(s):
    import zopfli.zlib as Z
    b = base64.b64decode(s); c = zlib.compressobj(9, 8, -15, 9); z = c.compress(b) + c.flush(); now = len(z) if len(z) < len(b) * .95 else len(b)
    if len(b) > 1e6 or len(z) > len(b) * .985: return None
    best = Z.compress(b, numiterations=15)[2:-4]; assert zlib.decompress(best, -15) == b
    return 'z%d:%s' % (len(b), base64.b64encode(best).decode()) if len(best) < now - 100 else None
if __name__ == '__main__':
    for f in sorted(os.listdir(D)):
        t = open(D + f, encoding='utf-8').read(); L = [m for m in re.finditer(r'"([A-Za-z0-9+/]{2000,}={0,2})"', t)]
        if not L: continue
        with Pool(4) as p: R = p.map(one, [m.group(1) for m in L], 1)
        o = ''; at = 0
        for m, r in zip(L, R):
            if r: o += t[at:m.start()] + '"' + r + '"'; at = m.end()
        if at: open(D + f, 'w', encoding='utf-8').write(o + t[at:]); print(f, sum(map(bool, R)), 'of', len(L))
