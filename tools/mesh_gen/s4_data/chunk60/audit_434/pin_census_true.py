# chunk434 (p3):pin_census(chunk432)真畫序版 —— 用 s4_draw_order 真 slot 序 + rest_*(真渲染 setup_<slot>.png)判 setup 可見。
# python pin_census_true.py <layers> <spine.json> <setup_slots_dir> [--max 12] [--legacy]  (--legacy = 重現 chunk432 舊判定以對照)
import sys, os, json, argparse, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen')
from s4_ridge_ghost import canvas, W0, H0
from s4_draw_order import spine_order, legacy_order, spine_slots, comp_stack
ap = argparse.ArgumentParser(); ap.add_argument('L'); ap.add_argument('spine'); ap.add_argument('sdir')
ap.add_argument('--max', type=int, default=12); ap.add_argument('--min-cover', type=float, default=0.75); ap.add_argument('--legacy', action='store_true'); ap.add_argument('--json')
a = ap.parse_args()
man = json.load(open(os.path.join(a.L, 'manifest.json'))); sj = json.load(open(a.spine))
if a.legacy:
    stack = [(p['id'], canvas(a.L, p), p) for p in legacy_order(man)]
else:
    pid = {p['id']: p for p in man['parts']}; stack = []
    for n, att in spine_slots(sj):
        if not att: continue  # setup 無 attachment(hair_under3a–n)
        if n in pid: stack.append((n, canvas(a.L, pid[n]), pid[n]))
        else:
            im = cv2.imread(os.path.join(a.sdir, f'setup_{n}.png'), -1)
            if im is not None: stack.append((n, im, None))
top = np.full((H0, W0), -1, int)
for i, (n, c, _) in enumerate(stack): top[c[..., 3] >= 128] = i
ids = [s[0] for s in stack]
full = comp_stack(a.L, [s[2] for s in stack if s[2]], setup_dir=a.sdir, spine_json=None if a.legacy else sj)
if a.legacy: full = comp_stack(a.L, legacy_order(man))
fa = full[..., 3] >= 250
out = []
for i, (n, c, p) in enumerate(stack):
    if p is None: continue
    op = c[..., 3] >= 128; x0, y0 = p['offset']; h, w = cv2.imread(os.path.join(a.L, p['file']), -1).shape[:2]
    inb = np.zeros((H0, W0), bool); inb[y0:y0 + h, x0:x0 + w] = True
    k_, lb, st, _ = cv2.connectedComponentsWithStats(((~op) & inb).astype(np.uint8), connectivity=4)
    for k in range(1, k_):
        if st[k, 4] > a.max: continue
        xx, yy, ww, hh = st[k, :4]
        if xx == x0 or yy == y0 or xx + ww == x0 + w or yy + hh == y0 + h: continue
        m = lb == k; ring = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~m
        if op[ring].mean() < a.min_cover or not fa[m].all(): continue
        out.append(dict(part=n, xy=[int(xx), int(yy)], px=int(st[k, 4]), shows=sorted(set(ids[t] if t >= 0 else '-' for t in top[m])), covered_above=bool((top[m] > i).any())))
vis = [o for o in out if not o['covered_above']]
print('mode', 'legacy' if a.legacy else 'true', 'total', len(out), 'px', sum(o['px'] for o in out), '| setup-visible', len(vis), 'px', sum(o['px'] for o in vis))
for o in vis: print(' ', o)
if a.json: json.dump(dict(all=out, visible=vis), open(a.json, 'w'), indent=1)
