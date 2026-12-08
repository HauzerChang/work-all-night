"""S4 chunk375:AC5g 前件擺開曝光區「殘影/異色碎點」閘(tails_mass 隱藏補圖裡的袖紋拷貝:灰帶、紅臂環碎片、1–3px 藍灰點)。
python tools/mesh_gen/s4_ghost_gate.py <layers_dir> <exposure.npz> --front sleeve_left [--slot tails_mass] [--rgba X.png] [--calib] [--json J] [--png P]
zone Z = exposed(s4_exposed_hidden,chunk375 draw-order 修正版)∩ 前件 setup 足跡 ∩ slot α≥128。
16px tile(Z 內 ≥48px)特徵:
  fgn = Lab 到同件可見區 k-means(12) 最近中心距離 > 可見區 p98 的比例(異色:灰帶/紅臂環)
  spk = 碎點密度:Lab 到 5×5 中值 ΔE>25 的 1–6px 連通塊像素比例(藍灰點)
負對照 = 同件可見區(侵蝕 9px)tile 分佈 → 門檻 p98(各自);flag = fgn 或 spk 超標。
AC5g:Z tile flag 比例 ≤ 2 × 負對照自身 flag 比例。
--calib:可見區 25 個橢圓 → 正對照 A 貼前件 setup 像素(殘影拷貝)、B 注入 1px 藍灰點(密度 --speck-dens,預設 4%;2% 測不到 = 偵測下限 ≈ 天然密度 0.49% 的 8×),負對照原圖。"""
import json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exp'); ap.add_argument('--front', required=True)
ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--rgba'); ap.add_argument('--calib', action='store_true')
ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--minpx', type=int, default=48); ap.add_argument('--speck-dens', type=float, default=0.04)
a = ap.parse_args(); H, W, T = 898, 460, 16
m = json.load(open(a.layers.rstrip('/') + '/manifest.json'))
def full(pid, path=None):
    P = next(p for p in m['parts'] if p['id'] == pid); im = cv2.imread(path or (a.layers.rstrip('/') + '/' + P['file']), -1)
    x0, y0 = P['offset']; h, w = im.shape[:2]; c = np.zeros((H, W, 4), np.uint8); c[y0:y0 + h, x0:x0 + w] = im; return c
c = full(a.slot, a.rgba); bgr = np.ascontiguousarray(c[:, :, :3]); al = c[:, :, 3] >= 128
d = np.load(a.exp); ex = d['exposed']; hid = d['hidden']; vis = al & ~hid
F = full(a.front); fm = F[:, :, 3] >= 128
Z = ex & al & fm
ref = vis & (cv2.erode(al.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
lab_ref = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)[ref]
_, _, cent = cv2.kmeans(lab_ref[::5].copy(), 12, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
def dmin(lab): return np.sqrt(((lab[..., None, :] - cent) ** 2).sum(-1)).min(-1)
d98 = float(np.percentile(dmin(lab_ref[::3]), 98))
def feats(img):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    fg = dmin(lab) > d98
    med = cv2.cvtColor(cv2.medianBlur(img, 5), cv2.COLOR_BGR2LAB).astype(np.float32)
    s = (np.sqrt(((lab - med) ** 2).sum(-1)) > 25).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(s, connectivity=8); small = np.r_[False, st[1:, 4] <= 6]
    return fg, small[l]
def tiles(mask, fg, sp):
    out = []
    for y in range(0, H, T):
        for x in range(0, W, T):
            mm = mask[y:y + T, x:x + T]
            if mm.sum() < a.minpx: continue
            out.append((y, x, float(fg[y:y + T, x:x + T][mm].mean()), float(sp[y:y + T, x:x + T][mm].mean()), int(mm.sum())))
    return np.array(out).reshape(-1, 5)
fg0, sp0 = feats(bgr); neg = tiles(ref, fg0, sp0)
fhi, shi = np.percentile(neg[:, 2], 98), np.percentile(neg[:, 3], 98)
def flag(t): return (t[:, 2] > fhi) | (t[:, 3] > shi)
neg_rate = float(flag(neg).mean()); gate = 2 * neg_rate
res = {'slot': a.slot, 'front': a.front, 'zone_px': int(Z.sum()), 'thr': {'fgn': round(float(fhi), 4), 'spk': round(float(shi), 4), 'd98': round(d98, 2)},
       'neg_tiles': int(len(neg)), 'neg_rate': round(neg_rate, 3), 'gate': round(gate, 3)}
if a.calib:
    rng = np.random.default_rng(0); er = cv2.erode(vis.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0; ys, xs = np.nonzero(er)
    fys, fxs = np.nonzero(cv2.erode(fm.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0)
    A_ = bgr.copy(); B_ = bgr.copy(); hm = np.zeros((H, W), bool)
    for i in range(25):
        j = rng.integers(len(ys)); k = rng.integers(len(fys)); ax, ay = int(rng.integers(8, 16)), int(rng.integers(6, 12))
        e1 = np.zeros((H, W), np.uint8); cv2.ellipse(e1, (int(xs[j]), int(ys[j])), (ax, ay), 0, 0, 360, 1, -1); e1 = (e1 > 0) & vis
        dy, dx = int(fys[k]) - int(ys[j]), int(fxs[k]) - int(xs[j]); py, px = np.nonzero(e1)
        A_[py, px] = F[np.clip(py + dy, 0, H - 1), np.clip(px + dx, 0, W - 1), :3]; hm |= e1
    py, px = np.nonzero(hm); sel = rng.random(len(py)) < a.speck_dens
    B_[py[sel], px[sel]] = (150, 120, 110)  # BGR 藍灰
    for nm, img in (('neg_orig', bgr), ('pos_ghost', A_), ('pos_speck', B_)):
        f_, s_ = feats(img); t = tiles(hm, f_, s_); res['calib_' + nm] = round(float(flag(t).mean()), 3)
    res['calib_ok'] = res['calib_neg_orig'] <= gate < min(res['calib_pos_ghost'], res['calib_pos_speck'])
t = tiles(Z, fg0, sp0); f = flag(t)
res.update({'tiles': int(len(t)), 'flagged': int(f.sum()), 'rate': round(float(f.mean()), 3) if len(t) else 0.0,
            'n_fgn': int((t[:, 2] > fhi).sum()), 'n_spk': int((t[:, 3] > shi).sum()), 'flag_px': int(t[f][:, 4].sum()) if len(t) else 0})
res['AC5g'] = res['rate'] <= gate
if a.json: json.dump({**res, 'flag_tiles': t[f][:, :2].astype(int).tolist()}, open(a.json, 'w'))
if a.png:
    v = bgr.copy(); v[al & ~Z] = (v[al & ~Z] * 0.4).astype(np.uint8)
    for (y, x, fg_, sp_, n_), ff in zip(t, f):
        if ff: cv2.rectangle(v, (int(x), int(y)), (int(x) + T - 1, int(y) + T - 1), (0, 0, 255) if fg_ > fhi else (255, 0, 255), 1)
    ys, xs = np.nonzero(Z); cv2.imwrite(a.png, cv2.resize(v[max(ys.min() - 16, 0):ys.max() + 16, max(xs.min() - 16, 0):xs.max() + 16], None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
print(json.dumps(res))
