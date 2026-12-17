# chunk432 (i8 偵查):setup 真渲染 vs 原圖,各件「內部邊界帶」(setup 頂層 = 本件、距他件頂層 ≤1px、合成 α=255)ΔL*
# python edge_lift.py <layers> <setup.png> [pma]
import sys, os, json, cv2, numpy as np; sys.path.insert(0, 'tools/mesh_gen')
from s4_ridge_ghost import canvas, W0, H0
from s4_crack_reown_fix import order, comp_upto
L, S = sys.argv[1:3]; pma = len(sys.argv) > 3
parts = order(json.load(open(L + '/manifest.json')))
top = np.full((H0, W0), -1, int)
for i, p in enumerate(parts): top[canvas(L, p)[..., 3] >= 128] = i
full = comp_upto(L, parts, None)[..., 3] >= 250
o = cv2.imread('assets/jiuwei_yanlian_char_crop.png'); r = cv2.imread(S, -1).astype(float)
rc = r[..., :3] if pma else r[..., :3] * r[..., 3:] / 255
rc = rc + 0 * r[..., 3:]  # 背景不參與(只看 full 內)
Lo = cv2.cvtColor(o, cv2.COLOR_BGR2Lab)[..., 0] * 100 / 255; Lr = cv2.cvtColor(rc.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2Lab)[..., 0] * 100 / 255
dL = Lr - Lo.astype(float); k = np.ones((3, 3), np.uint8)
print('global full-interior |dL| mean %.2f' % np.abs(dL[cv2.erode(full.astype(np.uint8), k, iterations=2) > 0]).mean())
rows = []
for i, p in enumerate(parts):
    me = (top == i).astype(np.uint8); oth = ((top != i) & (top >= 0)).astype(np.uint8)
    band = (me > 0) & (cv2.dilate(oth, k) > 0) & full; band = cv2.erode(full.astype(np.uint8), k) > 0 if False else band
    beh = (oth > 0) & (cv2.dilate(me, k) > 0) & full  # 他件側 1px
    inner = (me > 0) & (cv2.erode(me, k, iterations=3) > 0) & full
    if band.sum() < 30: continue
    rows.append((p['id'], int(band.sum()), dL[band].mean(), (dL[band] > 10).mean(), dL[beh].mean(), dL[inner].mean()))
print('part n_band dL_band frac>+10 dL_otherside dL_interior')
for r_ in sorted(rows, key=lambda t: -t[3]): print('%-16s %5d %+6.2f %.3f %+6.2f %+6.2f' % r_)
