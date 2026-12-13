"""S4 chunk343:AC5t 紋理閘 —「真的會被看見的隱藏補圖區」紋理是否像同件可見區。
python tools/mesh_gen/s4_texture_gate.py <layers_dir> <exposure.npz> [--slot tails_mass] [--calib] [--png out.png] [--json out.json]
特徵(16px tile,只取 mask 內像素):
  Er  = 高頻能量中位數 / 參考中位數;hp = Y − Gauss(σ1.5),E = sqrt(box9(hp²))
  coh = 結構張量一致性(15px 窗)中位數(長直拉絲 → 高)
參考(neg)= 同件可見區(α≥128 且未被前件蓋,侵蝕 9px)tile 分佈;門檻取 neg 的 p2/p98(Er)與 p98(coh)
  → dead(Er<lo,TELEA 糊)、crack(Er>hi,裂線/硬邊)、streak(coh>hi)。
AC5t:exposed tile 被 flag 比例 ≤ 2 × neg 自身 flag 比例(neg 依定義 ~4–6%)。
--ref-src SRC(chunk406):neg 參照改由原圖同件可見區算(門檻不被 layer 可見區補料/提亮污染;chunk405 r4 教訓)。
--shift S(chunk406):tile 格點做 (16/S)² 種偏移(S=4 → 16 格)取樣,neg 與曝光 tile 都用;p2/p98 由 ~16× 樣本估,
  單一 16px 區域改動對 Er_hi 影響 ~7× 小(213 tile 時 p98≈第 5 大值,一個淡點 1.823→1.788)。預設關 = 舊行為逐位元同。
--rim-strat(chunk408):依 tile 的「離件 alpha 邊 ≤--rim-px 像素佔比」分層(邊界 --rim-bins,預設 0.25,0.5)。
  層 0(內部)= 舊參照(侵蝕 9px 可見區)與舊門檻;層 1+(緣帶)參照 = 同件原圖可見區(不侵蝕)中同層 tile,各自 p2/p98。
  動機:chunk407 剩 39 個「幾乎全是原圖」的 flag tile 全部碰緣;原圖可見緣帶 tile 天然 Er p98 2.1/3.5(內部 1.8)。
  --neg-shift N:緣帶 neg 用較細格點偏移擴增樣本(預設同 --shift)。--calib 另加緣帶正/負對照(calib_rim_*)。
--edge-pad(chunk408):算特徵前把件 alpha 外像素換成最近的件內像素(原圖與 layer 同法)→ 高頻能量只量紋理,
  不量剪影邊對背景的對比(緣帶 tile Er 不再被邊界主導)。
--calib:在可見區挖 25 個橢圓洞 → 正對照 TELEA 填 / 裂線注入(洞內畫 1px 暗線),負對照原圖;印各自 flag 率(正必須 > 門檻、負必須 ≤ 門檻)。"""
import json, sys, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exp'); ap.add_argument('--slot', default='tails_mass')
ap.add_argument('--calib', action='store_true'); ap.add_argument('--png'); ap.add_argument('--json'); ap.add_argument('--rgba', help='覆寫:改量這張圖層 png(同 offset)')
ap.add_argument('--ref-src'); ap.add_argument('--shift', type=int, default=0); ap.add_argument('--key', default='AC5t')
ap.add_argument('--rim-strat', action='store_true'); ap.add_argument('--rim-px', type=float, default=8); ap.add_argument('--rim-bins', default='0.25,0.5'); ap.add_argument('--neg-shift', type=int, default=0); ap.add_argument('--edge-pad', action='store_true')
a = ap.parse_args(); H, W, T = 898, 460, 16
m = json.load(open(a.layers.rstrip('/') + '/manifest.json')); P = next(p for p in m['parts'] if p['id'] == a.slot)
im = cv2.imread(a.rgba or (a.layers.rstrip('/') + '/' + P['file']), -1); x0, y0 = P['offset']; h, w = im.shape[:2]
c = np.zeros((H, W, 4), np.uint8); c[y0:y0 + h, x0:x0 + w] = im
d = np.load(a.exp); ex = d['exposed']; hid = d['hidden']; al = c[:, :, 3] >= 128; vis = al & ~hid
def feats(bgr):
    Y = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = cv2.Sobel(Y, cv2.CV_32F, 1, 0); gy = cv2.Sobel(Y, cv2.CV_32F, 0, 1); k = (15, 15)
    Jxx = cv2.blur(gx * gx, k); Jyy = cv2.blur(gy * gy, k); Jxy = cv2.blur(gx * gy, k)
    coh = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) / (Jxx + Jyy + 1e-3)
    hp = Y - cv2.GaussianBlur(Y, (0, 0), 1.5); e = np.sqrt(np.maximum(cv2.blur(hp * hp, (9, 9)), 0)); return coh, e
OFFS = [(oy, ox) for oy in range(0, T, a.shift) for ox in range(0, T, a.shift)] if a.shift else [(0, 0)]
dist = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5); rim = dist <= a.rim_px
def tiles(mask, coh, e, Eref, minpx=96, offs=None):
    out = []
    for oy, ox in (offs or OFFS):
      for y in range(oy, H, T):
        for x in range(ox, W, T):
            mm = mask[y:y + T, x:x + T]
            if mm.sum() < minpx: continue
            out.append((y, x, float(np.median(e[y:y + T, x:x + T][mm]) / Eref), float(np.median(coh[y:y + T, x:x + T][mm])), float(rim[y:y + T, x:x + T][mm].mean())))
    return np.array(out).reshape(-1, 5)
if a.edge_pad:
    from scipy.ndimage import distance_transform_edt
    _, (IY, IX) = distance_transform_edt(~al, return_indices=True)
    def pad(img): return np.ascontiguousarray(img[IY, IX])
else:
    def pad(img): return img
_feats = feats
def feats(img): return _feats(pad(img))
bgr = np.ascontiguousarray(c[:, :, :3]); coh, e = feats(bgr)
ref = vis & (cv2.erode(al.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
sbgr = np.ascontiguousarray(cv2.imread(a.ref_src)[:, :, :3]) if a.ref_src else bgr
cs, es = feats(sbgr) if a.ref_src else (coh, e)
Eref = float(np.median(es[ref])); neg = tiles(ref, cs, es, Eref); lo, hi = np.percentile(neg[:, 2], [2, 98]); chi = np.percentile(neg[:, 3], 98)
BINS = [float(b) for b in a.rim_bins.split(',')] if a.rim_strat else []
def stratum(t): return np.searchsorted(np.array(BINS), t[:, 4], side='right') if BINS else np.zeros(len(t), int)
STH = [(lo, hi, chi)]
if BINS:  # 緣帶層參照:原圖可見區(不侵蝕),細格點
    ns = a.neg_shift or a.shift or 4; offs2 = [(oy, ox) for oy in range(0, T, ns) for ox in range(0, T, ns)]
    nv = tiles(vis, cs, es, Eref, offs=offs2); sv = stratum(nv); negs = [neg[stratum(neg) == 0]]
    for k in range(1, len(BINS) + 1):
        nk = nv[sv == k]; negs.append(nk); l2, h2 = np.percentile(nk[:, 2], [2, 98]); STH.append((l2, h2, np.percentile(nk[:, 3], 98)))
    neg = np.concatenate(negs)
def flag(t):
    s_ = stratum(t); L_ = np.array([STH[k][0] for k in s_]).reshape(-1); H_ = np.array([STH[k][1] for k in s_]).reshape(-1); C_ = np.array([STH[k][2] for k in s_]).reshape(-1)
    return (t[:, 2] < L_) | (t[:, 2] > H_) | (t[:, 3] > C_)
def lohi(t):
    s_ = stratum(t); return np.array([STH[k][0] for k in s_]).reshape(-1), np.array([STH[k][1] for k in s_]).reshape(-1), np.array([STH[k][2] for k in s_]).reshape(-1)
neg_rate = float(flag(neg).mean()); thr = 2 * neg_rate
res = {'slot': a.slot, 'ref_src': bool(a.ref_src), 'shift': a.shift, 'n_neg': int(len(neg)), 'thr': {'Er_lo': round(lo, 3), 'Er_hi': round(hi, 3), 'coh_hi': round(chi, 3)}, 'neg_rate': round(neg_rate, 3), 'gate': round(thr, 3)}
if BINS:
    sn = stratum(neg); res['rim'] = {'px': a.rim_px, 'bins': BINS, 'strata': [{'n_neg': int((sn == k).sum()), 'Er_lo': round(float(STH[k][0]), 3), 'Er_hi': round(float(STH[k][1]), 3), 'coh_hi': round(float(STH[k][2]), 3), 'neg_rate': round(float(flag(neg[sn == k]).mean()), 3)} for k in range(len(STH))]}
if a.calib:
    rng = np.random.default_rng(0); er = cv2.erode(vis.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0; ys, xs = np.nonzero(er)
    holes = np.zeros((H, W), np.uint8)
    for i in range(25):
        j = rng.integers(len(ys)); cv2.ellipse(holes, (int(xs[j]), int(ys[j])), (int(rng.integers(8, 20)), int(rng.integers(5, 14))), float(rng.integers(0, 180)), 0, 360, 1, -1)
    hm = (holes > 0) & vis
    tel = cv2.inpaint(sbgr, hm.astype(np.uint8), 5, cv2.INPAINT_TELEA)
    crk = sbgr.copy(); ly, lx = np.nonzero(hm)
    for i in range(0, len(ly), 40):  # 洞內暗裂線
        cv2.line(crk, (int(lx[i]) - 6, int(ly[i])), (int(lx[i]) + 6, int(ly[i]) + 1), (20, 20, 25), 1)
    crk[~hm] = sbgr[~hm]
    for nm, img in (('neg_orig', sbgr), ('pos_telea', tel), ('pos_crack', crk)):
        cc, ee = feats(img); t = tiles(hm, cc, ee, Eref); res['calib_' + nm] = round(float(flag(t).mean()), 3)
    res['calib_ok'] = res['calib_neg_orig'] <= thr < min(res['calib_pos_telea'], res['calib_pos_crack'])
    if BINS:  # 緣帶對照:洞心在可見區、離 alpha 邊 2–7px
        ys2, xs2 = np.nonzero(vis & (dist >= 2) & (dist <= 7)); holes2 = np.zeros((H, W), np.uint8)
        for i in range(60):
            j = rng.integers(len(ys2)); cv2.ellipse(holes2, (int(xs2[j]), int(ys2[j])), (int(rng.integers(8, 16)), int(rng.integers(5, 10))), float(rng.integers(0, 180)), 0, 360, 1, -1)
        hm2 = (holes2 > 0) & vis
        tel2 = cv2.inpaint(sbgr, hm2.astype(np.uint8), 5, cv2.INPAINT_TELEA); crk2 = sbgr.copy(); ly, lx = np.nonzero(hm2)
        for i in range(0, len(ly), 40): cv2.line(crk2, (int(lx[i]) - 6, int(ly[i])), (int(lx[i]) + 6, int(ly[i]) + 1), (20, 20, 25), 1)
        crk2[~hm2] = sbgr[~hm2]
        for nm, img in (('neg_orig', sbgr), ('pos_telea', tel2), ('pos_crack', crk2)):
            cc, ee = feats(img); t2 = tiles(hm2, cc, ee, Eref, minpx=48); f2 = flag(t2); res['calib_rim_' + nm] = round(float(f2.mean()), 3); res['calib_rim_' + nm + '_n'] = int(len(t2))
        res['calib_rim_ok'] = res['calib_rim_neg_orig'] <= thr < min(res['calib_rim_pos_telea'], res['calib_rim_pos_crack'])
t = tiles(ex, coh, e, Eref); f = flag(t)
L_, H_, C_ = lohi(t)
res.update({'tiles': int(len(t)), 'flagged': int(f.sum()), 'rate': round(float(f.mean()), 3) if len(t) else 0.0,
            'dead': int((t[:, 2] < L_).sum()), 'crack': int((t[:, 2] > H_).sum()), 'streak': int((t[:, 3] > C_).sum())})
if BINS: st = stratum(t); res['rim']['exp'] = [{'tiles': int((st == k).sum()), 'flagged': int(f[st == k].sum())} for k in range(len(STH))]
res[a.key] = res['rate'] <= thr
if a.json: json.dump({**res, 'flag_tiles': t[f][:, :2].astype(int).tolist()}, open(a.json, 'w'))
if a.png:
    v = bgr.copy(); v[al & ~ex] = (v[al & ~ex] * 0.45).astype(np.uint8)
    for (y, x, r_, ch, _rf), ff, hh, ll in zip(t, f, H_, L_):
        if ff: cv2.rectangle(v, (int(x), int(y)), (int(x) + T - 1, int(y) + T - 1), (0, 0, 255) if r_ > hh else (0, 255, 0) if r_ < ll else (255, 0, 255), 1)
    cv2.imwrite(a.png, v)
print(json.dumps(res))
