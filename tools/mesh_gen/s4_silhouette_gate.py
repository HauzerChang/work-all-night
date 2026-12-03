"""S4 chunk344:輪廓直切閘 AC10 + 封閉 α 孔閘 AC9b(只量動畫中會被看見的隱藏區)。
python tools/mesh_gen/s4_silhouette_gate.py <layers> <exposure.npz> [--slot tails_mass] [--rgba override.png] [--calib] [--json out.json] [--png vis.png]
AC10:α≥128 輪廓沿線貪婪切「直線段」(點到弦距離 ≤ tol),段長 ≥ L 且段內 ≥50% 點鄰接曝光隱藏區 → 直切。
      門檻 L = 同件「setup 可見輪廓」段長 p99.5 與 max 取 max(天然毛邊最長直線)。AC10 pass:曝光直切段數 = 0。
AC9b:α<128 且不連通外部的封閉孔(面積 ≤ 600)中,與曝光隱藏區(膨脹 2px)相交者 → 渲染時是暗點/透底。
      pass:曝光封閉孔像素 ≤ 參考(setup 可見區內的封閉孔像素/可見面積 × 曝光面積 × 2,至少 5)。
--calib:負對照 = 原圖(可見區自身 → 0 直切);正對照 = 在曝光隱藏區最上緣切一條 40px 水平線 → 必 fail;
         正對照孔 = 曝光區內撒 20 個 3×3 孔 → 必 fail。"""
import json, os, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exp'); ap.add_argument('--slot', default='tails_mass')
ap.add_argument('--rgba'); ap.add_argument('--calib', action='store_true'); ap.add_argument('--json'); ap.add_argument('--png')
ap.add_argument('--tol', type=float, default=1.5)
a = ap.parse_args(); W0, H0 = 460, 898
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in m['parts'] if p['id'] == a.slot)
im = cv2.imread(a.rgba or os.path.join(a.layers, P['file']), -1); ox, oy = P['offset']; h, w = im.shape[:2]
E = np.load(a.exp); hid = E['hidden'][oy:oy + h, ox:ox + w]; exp = E['exposed'][oy:oy + h, ox:ox + w]
expd = cv2.dilate(exp.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0


def runs(alpha):
    """回傳 [(len, frac_exposed, frac_hidden, p0, p1)]"""
    m8 = (alpha >= 128).astype(np.uint8); out = []
    cs, _ = cv2.findContours(m8, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    for c in cs:
        c = c[:, 0, :]; n = len(c)
        if n < 8: continue
        i = 0
        while i < n - 1:
            j = i + 2
            while j < n:
                p0, p1 = c[i].astype(float), c[j].astype(float); d = p1 - p0; L = np.hypot(*d)
                if L < 1e-6: j += 1; continue
                seg = c[i:j + 1].astype(float); q = seg - p0; dist = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / L
                if dist.max() > a.tol: break
                j += 1
            j -= 1; seg = c[i:j + 1]; L = np.hypot(*(seg[-1] - seg[0]).astype(float))
            onb = ((seg[:, 0] == 0) | (seg[:, 1] == 0) | (seg[:, 0] == alpha.shape[1] - 1) | (seg[:, 1] == alpha.shape[0] - 1)).mean()
            if L >= 6 and onb < 0.5:  # 圖層 bbox 邊(原圖裁切邊)不算
                fe = expd[seg[:, 1], seg[:, 0]].mean(); fh = (cv2.dilate(hid.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)[seg[:, 1], seg[:, 0]].mean()
                out.append((float(L), float(fe), float(fh), seg[0].tolist(), seg[-1].tolist()))
            i = max(j, i + 1)
    return out


def holes(alpha):
    lo = (alpha < 128).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(lo, connectivity=4)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
    hm = np.zeros(lo.shape, bool)
    for k in range(1, n):
        if k in border or st[k, 4] > 600: continue
        hm |= lab == k
    return hm


def evaluate(rgba):
    al = rgba[:, :, 3]; R = runs(al)
    vis_runs = [r[0] for r in R if r[2] < 0.2]
    L = max(np.percentile(vis_runs, 99.5), max(vis_runs)) if vis_runs else 20.0
    bad = [r for r in R if r[1] >= 0.5 and r[0] > L]
    hm = holes(al); visarea = ((al >= 128) & ~hid).sum(); exparea = exp.sum()
    ref = hm[~hid].sum() / max(visarea, 1); hexp = int((hm & expd).sum())
    thr = max(5.0, 2 * ref * exparea)
    return dict(L_thr=round(float(L), 1), straight_n=len(bad), straight_len=round(sum(r[0] for r in bad), 1),
                straight_max=round(max([r[0] for r in bad], default=0), 1), segs=[(round(r[0], 1), r[3], r[4]) for r in sorted(bad, reverse=True)[:12]],
                holes_exp_px=hexp, holes_vis_px=int(hm[~hid].sum()), holes_thr=round(thr, 1),
                AC10=bool(len(bad) == 0), AC9b=bool(hexp <= thr)), hm, bad


res, hm, bad = evaluate(im); res['slot'] = a.slot
if a.calib:
    neg = im.copy(); ys, xs = np.nonzero(exp)
    # 正對照直切:取曝光區最上緣列,其上方 40px 寬清空 α(在可見像素之外)
    pos = im.copy(); y0 = int(np.percentile(ys, 10)); x0 = int(np.median(xs[np.abs(ys - y0) < 2]))
    pos[:y0, max(0, x0 - 20):x0 + 20, 3] = 0
    rp = evaluate(pos)[0]
    ph = im.copy(); rng = np.random.default_rng(0); sel = rng.choice(len(ys), 20, replace=False)
    for k in sel: ph[max(0, ys[k] - 1):ys[k] + 2, max(0, xs[k] - 1):xs[k] + 2, 3] = 0
    rh = evaluate(ph)[0]
    res['calib'] = dict(pos_cut=dict(AC10=rp['AC10'], n=rp['straight_n'], max=rp['straight_max']), pos_holes=dict(AC9b=rh['AC9b'], px=rh['holes_exp_px']),
                        ok=bool((not rp['AC10']) and (not rh['AC9b'])))
if a.png:
    al = im[:, :, 3:4] / 255.; v = (im[:, :, :3] * al + np.array([60, 40, 40]) * (1 - al)).astype(np.uint8)
    v[exp & (im[:, :, 3] >= 128)] = (v[exp & (im[:, :, 3] >= 128)] * 0.6 + np.array([0, 90, 90])).astype(np.uint8)
    v[hm] = (255, 0, 255)
    for r in bad: cv2.line(v, tuple(r[3]), tuple(r[4]), (0, 0, 255), 2)
    cv2.imwrite(a.png, cv2.resize(v, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
s = json.dumps(res, ensure_ascii=False); print(s)
if a.json: open(a.json, 'w').write(s)
