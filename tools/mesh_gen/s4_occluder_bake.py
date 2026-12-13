"""S4 chunk408:件圖層中「烤進來的遮擋物像素」偵測(例:tails_mass 緣帶留有原圖的 hair_main 髮絲/髮間暗底)。
python tools/mesh_gen/s4_occluder_bake.py <layers> <exp.npz,...> --slot tails_mass --occ hair_main [--k 7] [--margin 1.0] [--out-mask m.png] [--png vis.png] [--json r.json]
色票:原圖中本件可見區(本件 α≥128 且不在 hidden)與遮擋件可見區(遮擋件 layer α≥128 且 = 原圖)的 Lab(L/2,a,b)像素抽樣。
候選 = 本件 α≥128 ∩ setup 被蓋(hidden)∩ 任一動畫曝光 ∩ layer = 原圖(max_c ≤20;補料不算,這裡只抓切圖時留下的原圖遮擋物)。
判定:kNN 到遮擋色票距離 × margin < 到本件色票距離 → bake。開閉 1px 去雜點,連通塊 <min-px 丟棄。
--calib:本件可見區(侵蝕 4)抽 2000 px 當負對照(應 ≈0),遮擋件可見區抽 2000 px 當正對照(應 ≈1)。"""
import json, sys, argparse, cv2, numpy as np
from scipy.spatial import cKDTree
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exps'); ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--occ', default='hair_main')
ap.add_argument('--k', type=int, default=7); ap.add_argument('--margin', type=float, default=1.0); ap.add_argument('--min-px', type=int, default=4)
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--out-mask'); ap.add_argument('--png'); ap.add_argument('--json'); ap.add_argument('--calib', action='store_true')
a = ap.parse_args(); H, W = 898, 460
man = json.load(open(a.layers.rstrip('/') + '/manifest.json'))
def canvas(pid):
    P = next(p for p in man['parts'] if p['id'] == pid); im = cv2.imread(a.layers.rstrip('/') + '/' + P['file'], -1); x0, y0 = P['offset']; h, w = im.shape[:2]
    c = np.zeros((H, W, 4), np.uint8); c[y0:y0 + h, x0:x0 + w] = im; return c
c = canvas(a.slot); o = canvas(a.occ); src = cv2.imread(a.src)[:, :, :3]; al = c[:, :, 3] >= 128
ex = np.zeros((H, W), bool); hid = None
for e in a.exps.split(','): d = np.load(e); ex |= d['exposed']; hid = d['hidden']
def labf(img): l = cv2.cvtColor(np.ascontiguousarray(img), cv2.COLOR_BGR2Lab).astype(np.float32); l[:, :, 0] *= 0.5; return l
Ls = labf(src); Lc = labf(c[:, :, :3])
diff = np.abs(c[:, :, :3].astype(int) - src.astype(int)).max(2); dO = np.abs(o[:, :, :3].astype(int) - src.astype(int)).max(2)
own = al & ~hid & (cv2.erode(al.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0); occ = (o[:, :, 3] >= 128) & (dO <= 20) & ~al
rng = np.random.default_rng(0)
def samp(mask, n=6000): ys, xs = np.nonzero(mask); j = rng.choice(len(ys), min(n, len(ys)), replace=False); return Ls[ys[j], xs[j]], (ys[j], xs[j])
So, io = samp(own); Sc, ic = samp(occ); To = cKDTree(So); Tc = cKDTree(Sc)
def isbake(X, excl_own=None):
    do = To.query(X, a.k)[0].mean(1); dc = Tc.query(X, a.k)[0].mean(1); return dc * a.margin < do, do, dc
cand = al & hid & ex & (diff <= 20)
ys, xs = np.nonzero(cand); b, do, dc = isbake(Lc[ys, xs]); M = np.zeros((H, W), np.uint8); M[ys[b], xs[b]] = 1
M = cv2.morphologyEx(M, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(M, 8)
for i in range(1, n):
    if st[i, 4] < a.min_px: M[lab == i] = 0
M = (M > 0) & cand
res = {'slot': a.slot, 'occ': a.occ, 'n_own': int(len(So)), 'n_occ': int(len(Sc)), 'cand': int(cand.sum()), 'bake_px': int(M.sum()), 'bake_blobs': int(cv2.connectedComponents(M.astype(np.uint8), 8)[0] - 1)}
if a.calib:  # 留出:另抽不在樹內的像素
    for nm, mask in (('neg_own', own), ('pos_occ', occ)):
        X, _ = samp(mask, 2000); res['calib_' + nm] = round(float(isbake(X)[0].mean()), 3)
if a.out_mask: cv2.imwrite(a.out_mask, M.astype(np.uint8) * 255)
if a.png:
    v = c[:, :, :3].copy(); v[~al] = (255, 0, 255); v[al & ~ex] = (v[al & ~ex] * 0.45).astype(np.uint8); v[M] = (0, 255, 0)
    cv2.imwrite(a.png, v)
if a.json: json.dump(res, open(a.json, 'w'))
print(json.dumps(res))
