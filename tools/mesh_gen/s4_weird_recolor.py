#!/usr/bin/env python3
"""chunk429 (i2d3):AC5w 怪色塊「色域投影」重上色 —— 保留紋理(HF),只把 LP 色拉進本件附近可見(V)色域。

背景:chunk428 V/H 細縫重歸屬後,tails_mass 在 skirt 下 (241–260,337–375) 的 H 暗紫塗抹失去「縫上暗色 V」參照 → AC5w_p40 34→438。
TELEA(s4_mimic_fill)只降到 316:周邊 H 本身也偏暗,外推仍不在 V 色域;且 TELEA 抹平紋理(AC5p 風險)。
修法:R = dilate(曝光怪塊 ≥min-blob, d) ∩ H ∩ α≥128。每像素 Lab c → 環帶 V(距 R ≤ ring px 的本件 V)中 Lab 最近色 n(c),
位移 Δ = n(c) − c;Δ 以遮罩高斯 σ 平滑(避免色斑)、R 邊緣 feather;c' = c + Δ_s。迭代 it 次。只改 H → setup 合成不變。

python tools/mesh_gen/s4_weird_recolor.py <layers> <mask_dir> <out_layers> --slots tails_mass [--dilate 4] [--ring 60] [--sigma 2] [--it 2] [--min-blob 40]
  mask_dir = s4_weird_fill.py --mask-dir 產物(<slot>.png 曝光怪塊、<slot>_H.png 隱藏區;全畫布)。
"""
import argparse, json, os, shutil
import cv2, numpy as np
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('mask_dir'); ap.add_argument('out')
ap.add_argument('--slots', required=True); ap.add_argument('--dilate', type=int, default=4); ap.add_argument('--ring', type=int, default=60)
ap.add_argument('--sigma', type=float, default=2.0); ap.add_argument('--it', type=int, default=2); ap.add_argument('--min-blob', type=int, default=40)
ap.add_argument('--feather', type=int, default=3)
ap.add_argument('--gate-ring', type=int, default=0, help='>0:參照 = s4_weird_fill dring 同式每 24px tile 環帶(pad=此值;用 40 = 較嚴的 p40),取代固定 --ring')
a = ap.parse_args()
man = json.load(open(os.path.join(a.layers, 'manifest.json'))); parts = {p['id']: p for p in man['parts']}
if os.path.abspath(a.layers) != os.path.abspath(a.out):
    if os.path.exists(a.out): shutil.rmtree(a.out)
    shutil.copytree(a.layers, a.out)
rep = {}
for sid in a.slots.split(','):
    p = parts[sid]; f = os.path.join(a.out, p['file']); im = cv2.imread(f, -1); h, w = im.shape[:2]; x0, y0 = p['offset']
    rd = lambda k: cv2.imread(os.path.join(a.mask_dir, f'{sid}{k}.png'), 0)[y0:y0 + h, x0:x0 + w] > 0
    me, H = rd(''), rd('_H')
    n, lab, st, _ = cv2.connectedComponentsWithStats(me.astype(np.uint8), connectivity=8)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= a.min_blob])
    op = im[:, :, 3] >= 128
    R = (cv2.dilate(keep.astype(np.uint8), np.ones((2 * a.dilate + 1,) * 2, np.uint8)) > 0) & H & op
    if not R.any():
        rep[sid] = {'fixed_px': 0}; continue
    dist = cv2.distanceTransform((~R).astype(np.uint8), cv2.DIST_L2, 5)
    V = op & ~H & (dist <= a.ring)
    L = cv2.cvtColor(np.ascontiguousarray(im[:, :, :3]), cv2.COLOR_BGR2LAB).astype(np.float32)
    tree = cKDTree(L[V]); vcol = L[V]
    if a.gate_ring > 0:
        # 與 s4_weird_fill.dring 同式:tile 座標以全畫布對齊(件 offset),半徑 = tile 內全部 H 像素距 V 最大值 + 18 + pad
        Vall = op & ~H; dV = cv2.distanceTransform((~Vall).astype(np.uint8), cv2.DIST_L2, 5)
        vy, vx = np.nonzero(Vall); tv = cKDTree(np.column_stack([vx + x0, vy + y0])); T = 24
        hy, hx = np.nonzero(H & op); cy_, cx_ = hy + y0, hx + x0; tid_all = (cy_ // T) * 10000 + (cx_ // T)
        ry, rx = np.nonzero(R); tid_R = ((ry + y0) // T) * 10000 + ((rx + x0) // T)
        tile_tree = {}
        for t in np.unique(tid_R):
            sel = tid_all == t; ys, xs = hy[sel], hx[sel]
            r = float(dV[ys, xs].max()) + T * 0.75 + a.gate_ring
            idx = tv.query_ball_point([(xs + x0).mean(), (ys + y0).mean()], r)
            tile_tree[t] = (cKDTree(L[vy[idx], vx[idx]]), L[vy[idx], vx[idx]])
        class _TT:  # 逐 tile 查詢
            def query(self, q):
                dd = np.zeros(len(q)); ii = np.zeros((len(q), 3), np.float32)
                for t, (tr, cols) in tile_tree.items():
                    m = tid_R == t; d_, i_ = tr.query(q[m]); dd[m] = d_; ii[m] = cols[i_]
                return dd, ii
        tree = _TT(); vcol = None
    # feather 權重:R 內距邊界 ≥feather → 1
    din = cv2.distanceTransform(R.astype(np.uint8), cv2.DIST_L2, 5); wgt = np.clip(din / max(a.feather, 1), 0, 1)
    wgt = np.maximum(wgt, R * 0.34)
    Lc = L.copy(); d0 = None
    for _ in range(a.it):
        q = Lc[R]; dd, ii = tree.query(q); d0 = dd if d0 is None else d0
        D = np.zeros_like(L); D[R] = (vcol[ii] if vcol is not None else ii) - q
        k = int(4 * a.sigma) | 1
        num = cv2.GaussianBlur(D * R[..., None], (k, k), a.sigma); den = cv2.GaussianBlur(R.astype(np.float32), (k, k), a.sigma)
        Ds = num / np.maximum(den, 1e-3)[..., None]
        Lc[R] = Lc[R] + Ds[R] * wgt[R][:, None]
    d1, _ = tree.query(Lc[R])
    out = cv2.cvtColor(np.clip(Lc, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    im[R, :3] = out[R]; cv2.imwrite(f, im)
    rep[sid] = {'fixed_px': int(R.sum()), 'V_ref': int(V.sum()), 'dV_before_med_p95': [round(float(np.median(d0)), 1), round(float(np.percentile(d0, 95)), 1)],
                'dV_after_med_p95': [round(float(np.median(d1)), 1), round(float(np.percentile(d1, 95)), 1)]}
json.dump(rep, open(os.path.join(a.out, 'weird_recolor_report.json'), 'w'), indent=1); print(json.dumps(rep))
