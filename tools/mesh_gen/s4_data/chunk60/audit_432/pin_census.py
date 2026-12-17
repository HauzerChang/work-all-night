# chunk432:逐針孔歸因 —— 針孔所在件、其畫序、setup 該像素的頂層件(誰透出來)、頂層色 vs 針孔件環帶色 dE
# python pin_census.py <layers> [--max 12]
import sys, os, json, argparse, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen')
from s4_ridge_ghost import canvas, W0, H0
from s4_crack_reown_fix import order, comp_upto
ap = argparse.ArgumentParser(); ap.add_argument('L'); ap.add_argument('--max', type=int, default=12); ap.add_argument('--min-cover', type=float, default=0.75); a = ap.parse_args()
man = json.load(open(os.path.join(a.L, 'manifest.json'))); parts = order(man)
ids = [p['id'] for p in parts]  # 由後到前?
C = {p['id']: canvas(a.L, p) for p in parts}
# 頂層件:從前到後第一個 α>=128
top = np.full((H0, W0), -1, int)
for i, p in enumerate(parts):  # parts 是畫序(先畫在後)
    top[C[p['id']][..., 3] >= 128] = i
full = comp_upto(a.L, parts, None); fa = full[..., 3] >= 250
lab = lambda c: cv2.cvtColor(np.uint8([[c]]), cv2.COLOR_BGR2Lab)[0, 0].astype(float) * [100 / 255, 1, 1] - [0, 128, 128]
out = []
for i, p in enumerate(parts):
    c = C[p['id']]; op = c[..., 3] >= 128; x0, y0 = p['offset']; h, w = cv2.imread(os.path.join(a.L, p['file']), -1).shape[:2]
    inb = np.zeros((H0, W0), bool); inb[y0:y0 + h, x0:x0 + w] = True
    n, lb, st, _ = cv2.connectedComponentsWithStats(((~op) & inb).astype(np.uint8), connectivity=4)
    for k in range(1, n):
        if st[k, 4] > a.max: continue
        xx, yy, ww, hh = st[k, :4]
        if xx == x0 or yy == y0 or xx + ww == x0 + w or yy + hh == y0 + h: continue
        m = lb == k; ring = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~m
        if op[ring].mean() < a.min_cover or not fa[m].all(): continue
        tt = top[m]; tops = sorted(set(ids[t] if t >= 0 else '-' for t in tt))
        # 針孔是否在 setup 可見:針孔件之上的件是否蓋住
        above = any(top[m] > i)
        fr = full[m][:, :3].mean(0); rr = c[ring][:, :3].mean(0)
        dE = float(np.linalg.norm(lab(fr) - lab(rr)))
        out.append(dict(part=p['id'], z=i, xy=[int(xx), int(yy)], px=int(st[k, 4]), shows=tops, covered_above=bool(above), dE_vs_ring=round(dE, 1)))
for o in out: print(o)
vis = [o for o in out if not o['covered_above']]
print('total', len(out), 'px', sum(o['px'] for o in out), '| setup-visible', len(vis), 'px', sum(o['px'] for o in vis), 'dE>10', sum(o['dE_vs_ring'] > 10 for o in vis))
