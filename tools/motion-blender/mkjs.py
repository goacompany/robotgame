# motion.json (bake.py) -> src/08i-motion-clips.js : clips packed as int16 (x1000) base64, decoded once at load
# python3 mkjs.py gun  -> only clips whose name starts with 'gun' are replaced, every other clip in the file stays bit for bit as it is
import json, os, re, sys, base64, struct, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'src', '08i-motion-clips.js')
M = json.load(open(os.path.join(HERE, 'motion.json')))
# tools/overlap/clear.json: small joint changes per frame that keep the robot parts from crossing (speed -> base, g -> base_g, mixer -> mixer)
CLR = os.path.join(HERE, '..', 'overlap', 'clear.json')
if os.path.exists(CLR):
    cl = json.load(open(CLR)); src = {'speed': 'base', 'mixer': 'mixer', 'g': 'base'}; out = {'base': {}, 'mixer': {}, 'base_g': {}}
    def fixed(c, fr):
        d = [list(r) for r in c['d']]
        for i, e in fr.items():
            for j, v in e.items(): d[int(i)][int(j)] += v
        return dict(c, d=d)
    out['base'] = {n: fixed(c, cl.get('speed', {}).get(n, {})) for n, c in M['base'].items()}
    out['mixer'] = {n: fixed(c, cl.get('mixer', {}).get(n, {})) for n, c in M['mixer'].items()}
    g0 = dict(M['base'], **M.get('base_g', {}))     # the mass-production units: every clip whose rows differ from Chugo's
    for n, c in g0.items():
        r = fixed(c, cl.get('g', {}).get(n, {}))
        if r['d'] != out['base'].get(n, {}).get('d'): out['base_g'][n] = r
    M = out
RM = os.path.join(HERE, '..', 'overlap', 'room.json'); ROOM = json.load(open(RM)) if os.path.exists(RM) else {}
def pack(b):
    """rows of 48 -> three words that say which channels move, the resting value of each of the others once, then the rows of the moving ones"""
    a = struct.unpack('<%dh' % (len(b) // 2), b); R = [a[i:i + 48] for i in range(0, len(a), 48)]
    mv = [j for j in range(48) if any(r[j] != R[0][j] for r in R)]; w = [sum(1 << (j % 16) for j in mv if j // 16 == q) for q in range(3)]
    o = [v - 65536 if v > 32767 else v for v in w] + [R[0][j] for j in range(48) if j not in mv] + [r[j] for r in R for j in mv]
    return struct.pack('<%dh' % len(o), *o)


meta = {}; blobs = []
for skel, cs in M.items():
    meta[skel] = {}
    for name, c in cs.items():
        vals = [v for row in c['d'] for v in row]
        b = struct.pack('<%dh' % len(vals), *[max(-32767, min(32767, int(round(v * 1000)))) for v in vals])
        m = {k: c[k] for k in ('dur', 'n', 'rate') if k in c}
        for k in ('loop', 'mirror', 'hold'):
            if c.get(k): m[k] = 1
        if 'stride' in c: m['stride'] = round(c['stride'], 4)
        for x in ('v', 'wall', 'grab', 'act', 'rt'):
            if x in c: m[x] = c[x]
        w = ROOM.get({'base': 'speed', 'base_g': 'g', 'mixer': 'mixer'}[skel], {}).get(name)     # room for the trunk's turn: two letters a frame (left, right), a = 0 ... w = 1.1
        if w: m['w'] = w
        m['p'] = base64.b64encode(pack(b)).decode()
        meta[skel][name] = m


def still(a):        # words before the moving channels of a packed clip, and how many move
    m = sum(bin(x & 65535).count('1') for x in a[:3]); return 51 - m, m


def squeeze(D):
    """all packed clips in one: moving channels as steps from sample to sample, channel by channel, low bytes, then high bytes, deflated. Same numbers, a third of the size"""
    o = []
    for c in (c for skel in D.values() for c in skel.values()):
        b = base64.b64decode(c['p']); a = struct.unpack('<%dh' % (len(b) // 2), b); h, m = still(a); o += a[:h]
        for j in range(m):
            p = 0
            for v in a[h + j::m]: d = (v - p + 32768) % 65536 - 32768; o.append(d); p = v
    b = struct.pack('<%dh' % len(o), *o); z = zlib.compressobj(9, zlib.DEFLATED, -15); return len(b), base64.b64encode(z.compress(b[::2] + b[1::2]) + z.flush()).decode()


def loosen(D, n, d):
    b = zlib.decompress(base64.b64decode(d), -15); h = n // 2; a = struct.unpack('<%dh' % h, bytes(x for i in range(h) for x in (b[i], b[h + i]))); at = 0
    for c in (c for skel in D.values() for c in skel.values()):
        q, m = still(a[at:at + 3]); r = list(a[at:at + q]); at += q; k = c['n']; w = [0] * (k * m)
        for j in range(m):
            p = 0
            for i in range(k): p = (p + a[at] + 32768) % 65536 - 32768; at += 1; w[i * m + j] = p
        c['p'] = base64.b64encode(struct.pack('<%dh' % (q + k * m), *r, *w)).decode()


if sys.argv[1:]:
    s = open(SRC).read(); old = json.JSONDecoder().raw_decode(s[s.index('const D=') + 8:])[0]
    z = re.search(r'Z=\{n:(\d+),d:"([^"]*)"\}', s)
    if z: loosen(old, int(z[1]), z[2])
    for skel in old: old[skel].update({n: c for n, c in meta[skel].items() if n.startswith(tuple(sys.argv[1:]))})
    for skel in old: old[skel] = {n: c for n, c in old[skel].items() if n in meta[skel] or not n.startswith(tuple(sys.argv[1:]))}   # a named clip that is no longer baked goes
    meta = old
N, Z = squeeze(meta)
for skel in meta.values():
    for c in skel.values(): del c['p']
js = """// ---------- motion clips (generated by tools/motion-blender/mkjs.py from the Blender bake; do not edit) ----------
// every clip was keyed on a Blender rig of the game skeleton (IK legs with planted feet, FK spine and arms, eased keys with
// overlapping joints) and sampled: per sample 15 joints x (x,y,z) game Euler + hips offset (x,y,z). Attack/hurt clips are
// authored for the lead side +1 and mirrored for -1.
const MCLIP=(()=>{const D=%s,Z={n:%d,d:"%s"};const z=SH_INFL(txU8(Z.d),new Uint8Array(Z.n)),h=Z.n>>1,W=i=>(z[i]|z[h+i]<<8)<<16>>16;let i=0;
  /* clip after clip: which channels move (3 words), the value of every still one, then each moving one as steps from sample to sample */
  for(const s in D)for(const n in D[s]){const c=D[s][n],f=new Float32Array(c.n*48),w=[W(i),W(i+1),W(i+2)],mv=j=>w[j>>4]>>(j&15)&1;i+=3;for(let j=0;j<48;j++)if(!mv(j)){const v=W(i++)/1000;for(let k=0;k<c.n;k++)f[k*48+j]=v}
    for(let j=0;j<48;j++)if(mv(j)){let v=0;for(let k=0;k<c.n;k++)f[k*48+j]=(v=(v+W(i++))<<16>>16)/1000}
    c.d=f;if(c.w)c.w=Float32Array.from(c.w,q=>(q.charCodeAt(0)-97)*.05)}
  return D})();
""" % (json.dumps(meta, separators=(',', ':')), N, Z)
open(SRC, 'w').write(js)
print('wrote', SRC, len(js))
