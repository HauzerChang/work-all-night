"""把 bridge 產出貼回零件圖層。
python scripts/bridge_apply.py <record_dir> <task> <gpt_out.png> <layers_in> <layers_out> [--feather 3]
1. 讀 GPT 輸出,尺寸不同就等比縮到任務尺寸
2. 對位:在「遮罩外、零件內」的已知區域,用 ECC(平移+縮放)把輸出對齊到輸入,量出漂移
3. 反變換回原圖座標,只取遮罩內的 RGB;交界做 3px 羽化,另用 Poisson(只解遮罩內)攤平色階
4. 零件 alpha 不變(補墊區 alpha 本來就有);寫入 layers_out(其餘零件原樣複製)
輸出 <record_dir>/<task>_apply.json(漂移量、交界色差)與 <task>_apply_preview.png(前後對照)
"""
import sys, os, json, shutil, argparse
import cv2, numpy as np
import scipy.sparse as sps, scipy.sparse.linalg as spl

ap = argparse.ArgumentParser()
ap.add_argument('rec'); ap.add_argument('task'); ap.add_argument('gpt'); ap.add_argument('lin'); ap.add_argument('lout')
ap.add_argument('--feather', type=int, default=3)
a = ap.parse_args()
R = json.load(open(os.path.join(a.rec, f'm4_{a.task}.json')))
tw, th = R['size']; M = np.array(R['M'], np.float32)
inp = cv2.imread(os.path.join(a.rec, f'm4_{a.task}_input.png'))
mk = cv2.imread(os.path.join(a.rec, f'm4_{a.task}_mask.png'), 0) > 127
out = cv2.imread(a.gpt, cv2.IMREAD_COLOR)
raw_size = out.shape[1::-1]
if raw_size != (tw, th):
    out = cv2.resize(out, (tw, th), interpolation=cv2.INTER_AREA if out.shape[1] > tw else cv2.INTER_CUBIC)

# 2. 對位:已知區域 = 非洋紅 且 遮罩外(再內縮,避開交界)
mag = (np.abs(inp.astype(int) - [255, 0, 255]).sum(2) < 60)
known = (~mag) & ~(cv2.dilate(mk.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0)
known = cv2.erode(known.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
g_in = cv2.cvtColor(inp, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
g_out = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
warp = np.eye(2, 3, dtype=np.float32)
drift = None
try:
    cc, warp = cv2.findTransformECC(g_in, g_out, warp, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), known.astype(np.uint8), 5)
    drift = {'ecc': round(float(cc), 4), 'dx': round(float(warp[0, 2]), 2), 'dy': round(float(warp[1, 2]), 2),
             'sx': round(float(warp[0, 0]), 4), 'sy': round(float(warp[1, 1]), 4)}
except cv2.error as e:
    drift = {'ecc': None, 'err': str(e)[:80]}
# 輸出 → 對齊到輸入座標(warp 把輸入座標映到輸出座標)
aligned = cv2.warpAffine(out, warp, (tw, th), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
diff_known = float(np.abs(aligned.astype(int) - inp.astype(int)).mean(2)[known].mean())

# 3. 反變換回原圖座標
man = json.load(open(os.path.join(a.lin, 'manifest.json'), encoding='utf-8'))
P = {p['id']: p for p in man['parts']}
part = P[R['part']]
lay = cv2.imread(os.path.join(a.lin, part['file']), -1)
ox, oy = part['offset']; h, w = lay.shape[:2]
Mi = cv2.invertAffineTransform(M)
Mi_local = Mi.copy(); Mi_local[:, 2] -= [ox, oy]     # 任務座標 → 零件局部座標
new_rgb = cv2.warpAffine(aligned, Mi_local, (w, h), flags=cv2.INTER_AREA if M[0, 0] > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
mfull = np.load(os.path.join(a.rec, f'm4_{a.task}_mask_full.npy'))
m = mfull[oy:oy + h, ox:ox + w] & (lay[:, :, 3] > 0)
# 遮罩內若有殘留洋紅(GPT 沒畫到),不採用
# 洋紅範圍跟著一起縮放:混到 >2% 洋紅的像素(縮圖時被洋紅染到的紫邊)一律不採用
mag_task = (np.abs(aligned.astype(int) - [255, 0, 255]).sum(2) < 150).astype(np.float32)
mag_task = cv2.dilate(mag_task, np.ones((3, 3), np.uint8))
magf = cv2.warpAffine(mag_task, Mi_local, (w, h), flags=cv2.INTER_AREA if M[0, 0] > 1 else cv2.INTER_LINEAR, borderValue=1.0)
resid_mag = (magf > 0.02) & m
m_use = m & ~resid_mag
old = lay[:, :, :3].astype(np.float32); new = new_rgb.astype(np.float32)
# 去洋紅溢色(12/03 加):GPT 在洋紅底上的反鋸齒邊會帶紫色(R、B 都明顯高於 G),
# 偏暗不會被上面的洋紅判定抓到 → R、B 各自壓回 G+12 以內(中性灰、青玉色不受影響:青玉 G≥B)
Bn, Gn, Rn = new[:, :, 0], new[:, :, 1], new[:, :, 2]
spill = (Rn - Gn > 25) & (Bn - Gn > 25)
new[:, :, 0] = np.where(spill, np.minimum(Bn, Gn + 12), Bn)
new[:, :, 2] = np.where(spill, np.minimum(Rn, Gn + 12), Rn)

# Poisson:遮罩內用新圖梯度,邊界值取舊圖(遮罩外)→ 交界色階攤平
def poisson(src, omega, bnd_vals, skip):
    """skip:不可當邊界、也不取梯度的鄰居(GPT 留空的洋紅、零件外的透明)→ Neumann。
    12/03 修:原本把洋紅鄰居的梯度也算進去,解出反向的亮綠色。"""
    Hh, Ww = omega.shape; ids = -np.ones((Hh, Ww), int); ys, xs = np.where(omega); n = len(ys); ids[ys, xs] = np.arange(n)
    rows, cols, vals = [], [], []; diag = np.full(n, 1e-4); b = 1e-4 * src[ys, xs].astype(float)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        qy, qx = ys + dy, xs + dx; ok = (qy >= 0) & (qy < Hh) & (qx >= 0) & (qx < Ww)
        qy = np.clip(qy, 0, Hh - 1); qx = np.clip(qx, 0, Ww - 1)
        ok &= ~skip[qy, qx]
        inn = ok & omega[qy, qx]; out_ = ok & ~omega[qy, qx]
        diag += ok
        r = np.flatnonzero(inn); rows.append(r); cols.append(ids[qy[r], qx[r]]); vals.append(-np.ones(len(r)))
        b[ok] += src[ys[ok], xs[ok]] - src[qy[ok], qx[ok]]
        b[out_] += bnd_vals[qy[out_], qx[out_]]
    A = sps.csr_matrix((np.r_[diag, np.concatenate(vals)], (np.r_[np.arange(n), np.concatenate(rows)], np.r_[np.arange(n), np.concatenate(cols)])), shape=(n, n)).tocsc()
    lu = spl.splu(A)
    res = bnd_vals.copy(); res[ys, xs] = np.stack([lu.solve(b[:, k]) for k in range(3)], 1)
    return res

blend = new.copy()
if m_use.sum() > 0 and m_use.sum() < 400000:
    skip = (resid_mag | (lay[:, :, 3] == 0)) & ~m_use
    blend = poisson(new, m_use, np.where(m_use[..., None], new, old), skip)
blend = np.clip(blend, 0, 255)
fe = cv2.GaussianBlur(m_use.astype(np.float32), (0, 0), max(0.5, a.feather / 2.0))
fe = np.clip(fe * 2 - 0.0, 0, 1) * m_use
res = old * (1 - fe[..., None]) + blend * fe[..., None]
lay2 = lay.copy(); lay2[:, :, :3] = np.clip(res + 0.5, 0, 255).astype(np.uint8)
# 交界色差(遮罩內 2px 帶 vs 遮罩外 2px 帶)
inner = m_use & ~(cv2.erode(m_use.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
outer = (cv2.dilate(m_use.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~m_use & (lay[:, :, 3] > 128)
tone = float(abs(lay2[:, :, :3][inner].astype(float).mean() - lay2[:, :, :3][outer].astype(float).mean())) if inner.any() and outer.any() else None

os.makedirs(a.lout, exist_ok=True)
if os.path.abspath(a.lin) != os.path.abspath(a.lout):
    for f in os.listdir(a.lin):
        if f.endswith('.png') or f.endswith('.json'): shutil.copy(os.path.join(a.lin, f), os.path.join(a.lout, f))
cv2.imwrite(os.path.join(a.lout, part['file']), lay2)
rep = {'task': a.task, 'part': R['part'], 'gpt_size': list(raw_size), 'drift': drift, 'known_diff_after_align': round(diff_known, 2),
       'mask_px': int(m.sum()), 'used_px': int(m_use.sum()), 'residual_magenta_px': int(resid_mag.sum()), 'seam_tone_gap': None if tone is None else round(tone, 2)}
json.dump(rep, open(os.path.join(a.rec, f'{a.task}_apply.json'), 'w'), indent=1)
# 前後對照(零件局部,洋紅底)
def onmag(x):
    al = x[:, :, 3:] / 255.; return (x[:, :, :3] * al + np.array([255, 0, 255]) * (1 - al)).astype(np.uint8)
ys, xs = np.nonzero(m)
y0, y1, x0, x1 = max(0, ys.min() - 40), min(h, ys.max() + 40), max(0, xs.min() - 40), min(w, xs.max() + 40)
pv = np.hstack([onmag(lay)[y0:y1, x0:x1], np.zeros((y1 - y0, 4, 3), np.uint8), onmag(lay2)[y0:y1, x0:x1]])
sc = min(2.0, 1400 / pv.shape[1])
cv2.imwrite(os.path.join(a.rec, f'{a.task}_apply_preview.png'), cv2.resize(pv, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA))
print(json.dumps(rep, ensure_ascii=False))
