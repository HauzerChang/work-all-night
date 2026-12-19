"""chunk440 r6:tile 級 delta 規則離線重評(g0,需 --all-tiles 產的 oh_g0.json)。
規則 tolK  = 新旗標離 base 任何旗標 > K px(439 = tol12)
規則 dD    = 新旗標(d>thr)且同一 tile d_new − d_base ≥ D(base 無此 tile → 算)
self 一律 s4_self_delta tol12(439 同)。
輸出:n8 塊召回(舊聯集 t1∪self → +oh)、rig 級 n1–3 負紅/救回、全件無害擾動 g.* 紅數(+ tier-1 AC5g 自己翻紅數)。"""
import json, os, sys, cv2, numpy as np
from collections import defaultdict
sys.path.insert(0, 'tools/mesh_gen'); import s4_self_delta as sd
R = sys.argv[1]; T = 12; P = 'tails_mass'; REF = json.load(open('/tmp/q85/base_s18.json'))
def og(r, k):
    p = r['parts'][P]; L = p['flag_tiles'] if k == 't1' else p.get('self', {}).get('flag_tiles', [])
    return {(q[0], q[1]) for q in L}
OGB = {k: og(REF, k) for k in ('t1', 'self')}
HB = json.load(open(os.path.join(R, 'ohb_g0.json'))); BF = [(q[0], q[1]) for q in HB['flag_tiles']]; BD = {(q[0], q[1]): q[2] for q in HB['tiles']}
def ohnew(hi, rule):
    k, v = rule; out = set()
    for q in hi['flag_tiles']:
        t = (q[0], q[1])
        if k == 'tol' and not any(max(abs(t[0] - b[0]), abs(t[1] - b[1])) <= v for b in BF): out.add(t)
        if k == 'd' and q[2] - BD.get(t, -1) >= v: out.add(t)
    return out
RULES = [('tol', 12), ('tol', 0), ('d', .02), ('d', .03), ('d', .05), ('d', .08)]
rec = defaultdict(lambda: defaultdict(float)); rig = defaultdict(lambda: defaultdict(int)); gl = defaultdict(lambda: defaultdict(int)); glw = defaultdict(list)
for c in sorted(os.listdir(R)):
    W = os.path.join(R, c)
    if not os.path.exists(os.path.join(W, 'oh_g0.json')): continue
    new = json.load(open(os.path.join(W, 'og.json'))); hi = json.load(open(os.path.join(W, 'oh_g0.json')))
    sdn = sd.delta(REF, new, 12, 1, 0)['sum_new']
    if c.startswith('g.'):
        for r in RULES:
            n = len(ohnew(hi, r)); g = gl[r]; g['n'] += 1; g['red'] += (sdn >= 1 or n >= 1); g['oh_red'] += n >= 1; g['t1red'] += not new['AC5g']
            if n: glw[r].append(c)
        continue
    n, mode, s = c.split('.'); pos = mode.startswith('band')
    sel = cv2.imread(os.path.join(W, 'sel.png'), 0) > 0; nb, lab = cv2.connectedComponents(sel.astype(np.uint8))
    old = (og(new, 't1') - OGB['t1']) | (og(new, 'self') - OGB['self'])
    hit = lambda S: len([i for i in range(1, nb) if any((lab[y:y + T, x:x + T] == i).any() for x, y in S)])
    out = lambda S: sum(1 for x, y in S if not sel[y:y + T, x:x + T].any())
    for r in RULES:
        oh = ohnew(hi, r)
        if n == 'n8':
            k = (r, mode); rec[k]['B'] += nb - 1; rec[k]['n'] += 1; rec[k]['new'] += hit(old | oh); rec[k]['out'] += out(oh)
        else:
            red = sdn >= 1 or len(oh) >= 1; g = rig[r]
            if not pos: g['neg'] += 1; g['neg_red'] += red
            elif new['AC5g']: g['t1g'] += 1; g['rescue'] += red
for r in RULES:
    L = [f"{r[0]}{r[1]}:"]
    for m in ('bandrot90', 'bandrot45', 'bandrot30', 'noisesigma3', 'noisesigma6', 'none'):
        k = (r, m)
        if rec[k]['B']: L.append(f"{m.replace('band','').replace('noisesigma','σ')} {rec[k]['new']/rec[k]['B']:.2f}/o{rec[k]['out']/rec[k]['n']:.1f}")
    g = rig[r]; G = gl[r]
    L.append(f"| rig neg {g['neg_red']}/{g['neg']} rescue {g['rescue']}/{g['t1g']} | global red {G['red']}/{G['n']} (oh {G['oh_red']}; t1 itself {G['t1red']}) {glw[r]}")
    print(' '.join(L))
