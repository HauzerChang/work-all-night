"""chunk441 (i2k) 離線 rescore:tier-1 AC5g 相對 REF 規則。python rescore.py <dir>(collect.sh 產物,base.json = REF)
excess = NEW 旗標 tile 中(REF 該 tile 非可判)或 dθ_new − dθ_REF ≥ D;rel 紅 = |excess| ≥ K 或 excess 群 ≥ G。
組合:AND = abs 紅 ∧ rel 紅。"""
import json, sys, glob, os
sys.path.insert(0, 'tools/mesh_gen'); import s4_orient_ghost as og
d = sys.argv[1]; T = 12
def tiles(r):
    t = r['parts']['tails_mass']; return {(q[0], q[1]): (q[5], q[6]) for q in t['all_tiles'] if q[2] == 'ok'}, t
REF, rt = tiles(json.load(open(f'{d}/base.json')))
cases = {}
for f in sorted(glob.glob(f'{d}/*.json')):
    n = os.path.basename(f)[:-5]
    if n == 'base': continue
    r = json.load(open(f)); N, t = tiles(r)
    cls = 'hist' if n in ('v71', 'v73') else 'same' if n == 'v74' else 'gneg' if n.startswith(('g.', 'h.g.')) else 'pos' if 'band' in n else 'rneg'
    cases[n] = (cls, N, t, not t['pass_'])
def rel(N, D):
    ex = [k for k, (dn, th) in N.items() if dn > th and (k not in REF or dn - REF[k][0] >= D)]
    return ex
def tab(D, K, G):
    out = {}
    for n, (cls, N, t, ab) in cases.items():
        ex = rel(N, D); cells = [(k[1] // T, k[0] // T) for k in ex]
        rr = len(ex) >= K or (og.groups(cells) >= G if cells else False)
        out[n] = (cls, ab, rr, len(ex))
    return out
def summ(o, mode):
    s = {}
    for n, (cls, ab, rr, ne) in o.items():
        red = ab if mode == 'abs' else rr if mode == 'rel' else (ab and rr)
        s.setdefault(cls, [0, 0])[0] += red; s[cls][1] += 1
    # n 別召回
    pos = {}
    for n, (cls, ab, rr, ne) in o.items():
        if cls != 'pos': continue
        red = ab if mode == 'abs' else rr if mode == 'rel' else (ab and rr)
        k = n.split('.')[0] + '.' + n.split('.')[1][-2:]; pos.setdefault(k, [0, 0])[0] += red; pos[k][1] += 1
    return s, pos
if __name__ == '__main__':
    o = tab(99, 999, 999); s, p = summ(o, 'abs'); print('abs', {k: f'{a}/{b}' for k, (a, b) in s.items()}, {k: f'{a}/{b}' for k, (a, b) in sorted(p.items())})
    for D in (0, 3, 5, 8, 12):
        for K in (1, 2, 3, 4):
            for G in (2, 3, 999):
                o = tab(D, K, G)
                for mode in ('rel', 'and'):
                    s, p = summ(o, mode)
                    print(f'D{D:2d} K{K} G{G:3d} {mode:3s}', ' '.join(f'{k}:{a}/{b}' for k, (a, b) in sorted(s.items())), '|', ' '.join(f'{k}:{a}/{b}' for k, (a, b) in sorted(p.items())))
