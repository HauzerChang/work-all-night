"""S4 chunk377:α 裂縫全件普查(按「裂縫件|交界件」分組)+ setup 可見度。
python tools/mesh_gen/s4_alpha_crack_census.py <layers> --setup <fr/setup.png> [--src assets/jiuwei_yanlian_char_crop.png] [--k 7] [--dil 5] [--json out.json] [--mask-dir D]
crack(件 S)= close_k(α)−α>30 & close≥200 & α<128(同 s4_alpha_crack_close)。每個裂縫像素歸給距離 ≤dil 的最近其他件(manifest α≥128;無則 '-')。
可見度:setup.png 以 bg(40,30,36) 合成後與原圖 L1(RGB 平均)、setup α;'gain' = 該組像素若改成原圖色時 L1 的下降(= 修補上限)。
cover:同像素被其他件(draw order 在上、manifest α≥128)蓋住的比例(高 → setup 看不到,只在擺動時露)。"""
import json, os, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('--setup', required=True)
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--k', type=int, default=7); ap.add_argument('--dil', type=int, default=5)
ap.add_argument('--json'); ap.add_argument('--mask-dir'); ap.add_argument('--min', type=int, default=5)
a = ap.parse_args(); H, W = 898, 460
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); parts = [p for p in m['parts'] if '_under' not in p['id'] and not p['id'].endswith('_back')]
def full(P):
    im = cv2.imread(os.path.join(a.layers, P['file']), -1); x, y = P['offset']; c = np.zeros((H, W, 4), np.uint8)
    hh, ww = min(im.shape[0], H - y), min(im.shape[1], W - x); c[y:y + hh, x:x + ww] = im[:hh, :ww]; return c
A = {p['id']: full(p)[:, :, 3] for p in parts}; z = {p['id']: p['z'] for p in parts}
src = cv2.imread(a.src, -1)[:, :, :3].astype(np.float32); st = cv2.imread(a.setup, -1).astype(np.float32)
sa = st[:, :, 3:4] / 255; comp = st[:, :, :3] * sa + np.array([40, 30, 36], np.float32) * (1 - sa)
L1 = np.abs(comp - src).mean(2)
ids = list(A); op = np.stack([A[i] >= 128 for i in ids]); D = np.stack([cv2.distanceTransform((~o).astype(np.uint8), cv2.DIST_L2, 3) for o in op])
out = []
for si, s in enumerate(ids):
    Ac = cv2.morphologyEx(A[s], cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k)))
    crk = (Ac.astype(int) - A[s] > 30) & (Ac >= 200) & (A[s] < 128)
    if not crk.any(): continue
    Dm = D.copy(); Dm[si] = 1e9; near = Dm.argmin(0); dmin = Dm.min(0)
    above = np.zeros((H, W), bool)
    for j, t in enumerate(ids):
        if j != si and z[t] > z[s]: above |= op[j]
    for nb in set(near[crk & (dmin <= a.dil)].tolist()) | ({-1} if (crk & (dmin > a.dil)).any() else set()):
        g = crk & ((near == nb) & (dmin <= a.dil) if nb >= 0 else (dmin > a.dil))
        n = int(g.sum())
        if n < a.min: continue
        cov = float(above[g].mean()); vis = g & ~above
        r = {'slot': s, 'near': ids[nb] if nb >= 0 else '-', 'px': n, 'cover': round(cov, 3), 'vis_px': int(vis.sum()),
             'L1_vis': round(float(L1[vis].mean()), 1) if vis.any() else 0.0, 'setup_a_vis': round(float(sa[vis, 0].mean()), 3) if vis.any() else None,
             'src_dark_vis': round(float(src[vis].mean()), 1) if vis.any() else None}
        out.append(r)
        if a.mask_dir: os.makedirs(a.mask_dir, exist_ok=True); cv2.imwrite(os.path.join(a.mask_dir, f"{s}__{r['near']}.png"), g.astype(np.uint8) * 255)
out.sort(key=lambda r: -r['vis_px'] * r['L1_vis'])
res = {'total_px': sum(r['px'] for r in out), 'groups': out}
print(json.dumps({'total_px': res['total_px'], 'n_groups': len(out)}))
for r in out[:25]: print(json.dumps(r))
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
