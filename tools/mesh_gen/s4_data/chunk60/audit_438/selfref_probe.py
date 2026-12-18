"""chunk438 (i2g) r1:tier-2 參照候選的預測力探針(V tile null p95 越小越好)+ v85 曝光 H 不可判 tile 的旗標率。
候選:self(本件 V∪H 全 α 的 tile 場,環帶排除 d<dex)、shape(α 距離場梯度方向 = 毛流沿剪影的先驗)。
python selfref_probe.py <layers> <maskdir> <part> [dex...]"""
import json, os, sys, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen'); import s4_orient_ghost as og
L, MD, pid = sys.argv[1:4]; dexs = [float(x) for x in sys.argv[4:]] or [18, 24, 30, 36]
T, minpx, cmin, rmin, sigma = 12, 60, .35, .5, 24
man = json.load(open(os.path.join(L, 'manifest.json'))); P = {p['id']: p for p in man['parts']}
C = og.canvas(L, P[pid]); mk = dict(np.load(os.path.join(MD, pid + '.npz')))
al = C[..., 3] >= 128; ale = cv2.erode(al.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
J = og.tensor(C); V = ale & ~mk['front']
vt = og.tile_feats(V, J, T, minpx); at = og.tile_feats(ale, J, T, minpx); tt = og.tile_feats(mk['exposed'] & ale & mk['front'], J, T, minpx)
ref1 = og.Ref(vt, T, sigma, 18, cmin)
def cen(k): return k[0] * T + T / 2, k[1] * T + T / 2
blind = [k for k, v in tt.items() if np.hypot(*v) >= cmin and ((lambda m: m[0] is None or m[1] < rmin)(ref1.at(*cen(k))))]
out = {'n_test': len(tt), 'n_blind_coh': len(blind)}
# shape prior:α 距離場(全件)σ=8 平滑後梯度 → 倍角向量
dt = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5); dt = cv2.GaussianBlur(dt, (0, 0), 8)
gx = cv2.Sobel(dt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(dt, cv2.CV_32F, 0, 1, ksize=3)
sh = og.tile_feats(ale, (gx * gx - gy * gy, 2 * gx * gy, gx * gx + gy * gy), T, minpx)
nd = [og.dang(og.ang(v), og.ang(sh[k])) for k, v in vt.items() if np.hypot(*v) >= cmin and k in sh and np.hypot(*sh[k]) > .3]
out['shape'] = {'null_n': len(nd), 'p50': round(float(np.median(nd)), 1), 'p95': round(float(np.percentile(nd, 95)), 1)}
for dex in dexs:
    r2 = og.Ref(at, T, sigma, dex, cmin); nd = []
    for k, v in vt.items():
        if np.hypot(*v) < cmin: continue
        m, R = r2.at(*cen(k))
        if m is None or R < rmin: continue
        nd.append(og.dang(og.ang(v), og.ang(m)))
    thr = max(20, float(np.percentile(nd, 95))); nrate = float((np.array(nd) > thr).mean())
    ok = fl = 0; hd = []
    for k in blind:
        m, R = r2.at(*cen(k))
        if m is None or R < rmin: continue
        ok += 1; d = og.dang(og.ang(tt[k]), og.ang(m)); hd.append(d); fl += int(d > thr)
    out[f'self_dex{int(dex)}'] = {'null_n': len(nd), 'p50': round(float(np.median(nd)), 1), 'thr': round(thr, 1), 'null_rate': round(nrate, 3),
                                  'blind_judged': ok, 'blind_flag': fl, 'blind_p50': round(float(np.median(hd)), 1) if hd else None}
print(json.dumps(out, indent=1))
