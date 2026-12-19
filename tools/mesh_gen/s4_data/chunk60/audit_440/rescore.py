"""chunk440 r4:離線重評 /tmp/c440k 每案(calib_keep.sh 產)。
oh 新旗標規則 = 格網 g ∈ {g0,g06} × tol(Chebyshev px,離 base 任何旗標 > tol 才算新)× dmargin(d − thr ≥ dm)。
n8 → 塊召回(t1∪self 舊聯集 + oh);n1–3 → rig 級:負對照(noise/none)紅數、tier-1 綠正對照救回數(self_new 或 oh_new ≥1)。
python rescore.py /tmp/c440k"""
import json, os, sys, cv2, numpy as np
from collections import defaultdict
sys.path.insert(0, 'tools/mesh_gen'); import s4_self_delta as sd
R = sys.argv[1]; T = 12; P = 'tails_mass'
REF = json.load(open('/tmp/q85/base_s18.json'))
def og(f, k):
    r = json.load(open(f))['parts'][P]; L = r['flag_tiles'] if k == 't1' else r.get('self', {}).get('flag_tiles', [])
    return {(q[0], q[1]) for q in L}
OGB = {k: og('/tmp/q85/base_s18.json', k) for k in ('t1', 'self')}
def ohnew(base, inj, tol, dm):
    B = [(q[0], q[1]) for q in json.load(open(base))['flag_tiles']]
    return {(q[0], q[1]) for q in json.load(open(inj))['flag_tiles'] if q[2] - q[3] >= dm and not any(max(abs(q[0] - b[0]), abs(q[1] - b[1])) <= tol for b in B)}
RULES = [(g, tol, dm) for g in ('g0', 'g06') for tol in (0, 12) for dm in (0, .01, .02)]
cases = sorted(d for d in os.listdir(R) if os.path.isdir(os.path.join(R, d)) and os.path.exists(os.path.join(R, d, 'oh_g06.json')))
rec = defaultdict(lambda: defaultdict(float)); rig = defaultdict(lambda: defaultdict(int))
for c in cases:
    W = os.path.join(R, c); n, mode, s = c.split('.'); pos = mode.startswith('band')
    sel = cv2.imread(os.path.join(W, 'sel.png'), 0) > 0; nb, lab = cv2.connectedComponents(sel.astype(np.uint8))
    new = json.load(open(os.path.join(W, 'og.json')))
    old = (og(os.path.join(W, 'og.json'), 't1') - OGB['t1']) | (og(os.path.join(W, 'og.json'), 'self') - OGB['self'])
    hit = lambda S: len([i for i in range(1, nb) if any((lab[y:y + T, x:x + T] == i).any() for x, y in S)])
    out = lambda S: sum(1 for x, y in S if not sel[y:y + T, x:x + T].any())
    sdn = sd.delta(REF, new, 12, 1, 0)['sum_new']
    for r in RULES:
        oh = ohnew(os.path.join(R, 'ohb_' + r[0] + '.json'), os.path.join(W, 'oh_' + r[0] + '.json'), r[1], r[2])
        if n == 'n8':
            k = (r, mode); rec[k]['B'] += nb - 1; rec[k]['n'] += 1; rec[k]['old'] += hit(old); rec[k]['new'] += hit(old | oh)
            rec[k]['oh'] += hit(oh); rec[k]['out'] += out(oh)
        else:
            red = sdn >= 1 or len(oh) >= 1; g = rig[r]
            if not pos: g['neg'] += 1; g['neg_red'] += red
            elif new['AC5g']: g['t1green'] += 1; g['rescue'] += red; g['rescue_self'] += sdn >= 1
for r in RULES:
    line = [str(r)]
    for m in ('bandrot90', 'bandrot45', 'bandrot30', 'noisesigma3', 'noisesigma6', 'none'):
        k = (r, m)
        if rec[k]['B']: line.append(f"{m[-5:]} {rec[k]['new']/rec[k]['B']:.2f}(oh{rec[k]['oh']/rec[k]['B']:.2f},out{rec[k]['out']/rec[k]['n']:.1f})")
    g = rig[r]
    if g: line.append(f"| rig neg {g['neg_red']}/{g['neg']} rescue {g['rescue']}/{g['t1green']} (self {g['rescue_self']})")
    print(' '.join(line))
