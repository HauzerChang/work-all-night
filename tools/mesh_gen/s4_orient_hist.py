"""chunk439 (i2i) s4_orient_hist —— 只報告:HF 方向直方圖(多峰)距離 —— 不需 tile 單一主方向(lowcoh 也可判)。
tile 直方圖 = |∇L| 加權倍角方向 NB 桶(正規化);參照 = 高斯 σ 加權的 ref tile 直方圖平均,排除 d<dex;
距離 = 1 − Σmin(h, h_ref)(直方圖交集);null = V tile vs 同一 ref(排除 d<dex)→ thr = p95。
python tools/mesh_gen/s4_orient_hist.py <layers> <maskdir> [--part tails_mass] [--ref v|all] [--dex 30] [--nb 12] [--json out]
輸出 flag tile [x,y,dist,thr,status_base] 供 blockrec。"""
import argparse, json, os, sys, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen'); import s4_orient_ghost as og
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('mi')
ap.add_argument('--part', default='tails_mass'); ap.add_argument('--ref', default='all'); ap.add_argument('--dex', type=float, default=30.0)
ap.add_argument('--sigma', type=float, default=24); ap.add_argument('--nb', type=int, default=12); ap.add_argument('--T', type=int, default=12)
ap.add_argument('--minpx', type=int, default=60); ap.add_argument('--q', type=float, default=95); ap.add_argument('--json')
ap.add_argument('--grids', default='0', help='chunk440 (i2j):格網偏移(px)逗號分隔,如 0,6;每格網各自 null/thr,旗標聯集(x,y 為絕對像素)。預設 0 = 439 bit-exact')
ap.add_argument('--all-tiles', action='store_true', help='chunk440:json 另存首格網全部 H tile [x,y,d](tile 級 delta 用)')
ap.add_argument('--support-q', type=float, default=None, help='chunk440:非首格網旗標須有重疊的首格網 tile d > 首格網 null 的此百分位(支撐),壓雜訊')
a = ap.parse_args(); T = a.T
man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == a.part)
C = og.canvas(a.layers, P); mk = dict(np.load(os.path.join(a.mi, a.part + '.npz')))
al = C[..., 3] >= 128; ale = cv2.erode(al.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
front = mk['front']; ex = mk['exposed']; ex = ex > 0 if ex.dtype != bool else ex
V = ale & ~front; Ht = ale & front & ex
Lc = cv2.cvtColor(np.ascontiguousarray(C[..., :3]), cv2.COLOR_BGR2Lab)[..., 0].astype(np.float32)
Lc = cv2.GaussianBlur(Lc, (0, 0), 1.0)
gx = cv2.Sobel(Lc, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Lc, cv2.CV_32F, 0, 1, ksize=3)
mag = np.sqrt(gx * gx + gy * gy); th2 = (np.arctan2(2 * gx * gy, gx * gx - gy * gy) % (2 * np.pi))
bn = np.minimum((th2 / (2 * np.pi) * a.nb).astype(int), a.nb - 1)
def run(OF):
    def hists(mask):
        out = {}
        for ty in range(OF, og.H0, T):
            for tx in range(OF, og.W0, T):
                s = mask[ty:ty + T, tx:tx + T]
                if s.sum() < a.minpx: continue
                w = mag[ty:ty + T, tx:tx + T][s]; b = bn[ty:ty + T, tx:tx + T][s]
                h = np.bincount(b, w, a.nb); S = h.sum()
                if S < 1e-3: continue
                out[(ty, tx)] = h / S
        return out
    hv = hists(V); ht = hists(Ht); hr = hv if a.ref == 'v' else hists(ale)
    RK = list(hr); RP = np.array([[k[0] + T / 2, k[1] + T / 2] for k in RK], np.float32); RH = np.array([hr[k] for k in RK])
    def ref_at(y, x):
        d2 = (RP[:, 0] - y) ** 2 + (RP[:, 1] - x) ** 2; w = np.exp(-d2 / (2 * a.sigma ** 2)) * (d2 >= a.dex ** 2)
        if w.sum() < 0.5: return None
        return (w[:, None] * RH).sum(0) / w.sum()
    def dist(h, r): return float(1 - np.minimum(h, r).sum())
    nd = []
    for k, h in hv.items():
        r = ref_at(k[0] + T / 2, k[1] + T / 2)
        if r is not None: nd.append(dist(h, r))
    thr = float(np.percentile(nd, a.q)); flags = []; n_ok = 0; dm = {}
    for k, h in ht.items():
        r = ref_at(k[0] + T / 2, k[1] + T / 2)
        if r is None: continue
        n_ok += 1; d = dist(h, r); dm[k] = d
        if d > thr: flags.append([k[1], k[0], round(d, 3), round(thr, 3)])
    return nd, thr, ht, n_ok, flags, dm
GR = [int(g) for g in a.grids.split(',')]; R = [run(g) for g in GR]
nd, thr, ht, n_ok, flags, dm0 = R[0]
if len(GR) > 1:
    if a.support_q is not None:
        sthr = float(np.percentile(nd, a.support_q))
        def sup(f):  # 重疊(|dx|,|dy| < T)的首格網 tile 中有 d > sthr
            return any(d > sthr for (ty, tx), d in dm0.items() if abs(ty - f[1]) < T and abs(tx - f[0]) < T)
        for r in R[1:]: r[4][:] = [f for f in r[4] if sup(f)]
    flags = [f for r in R for f in r[4]]; n_ok = sum(r[3] for r in R)
    ht = [k for r in R for k in r[2]]
o = dict(part=a.part, ref=a.ref, dex=a.dex, nb=a.nb, **({'grids': GR, 'thr_grid': [round(r[1], 3) for r in R], 'flag_grid': [len(r[4]) for r in R], 'support_q': a.support_q} if len(GR) > 1 else {}), n_null=len(nd), thr=round(thr, 3), n_test=len(ht), n_ok=n_ok, flag=len(flags), rate=round(len(flags) / max(1, n_ok), 3), flag_tiles=flags)
if a.all_tiles: o['tiles'] = [[k[1], k[0], round(d, 4)] for k, d in dm0.items()]
if a.json: json.dump(o, open(a.json, 'w'))
o.pop('tiles', None)
print(json.dumps({k: v for k, v in o.items() if k != 'flag_tiles'}))
