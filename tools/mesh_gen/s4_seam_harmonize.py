"""S4 rig_v2:被前方件遮住的「隱藏補圖區」做 Poisson 色調銜接,消除前件擺動時露出的補圖硬邊。
問題(chunk338 r4 目視):tails_mass 在 sash 後方的 bridge 補毛偏亮,與可見毛的交界是一條垂直硬邊,
另殘留 SAM 帶進來的披帛金/紅邊;sash 一擺就露出「白線」。setup 時被蓋住,AC1 量不到。
作法:hidden = 本件 alpha ∩ 前方件聯集(setup 不可見,改了不影響 AC1)
  1) hidden 內「披帛色殘留」(R-G>45 且 R>90 或 金色 R>150,G>110,B<90)→ TELEA inpaint
  2) seamlessClone(NORMAL) 以 hidden 為 mask,邊界值取自可見鄰域 → 保留補毛紋理梯度、整體亮度銜接
python tools/mesh_gen/s4_seam_harmonize.py [--parts tails_mass] → rig_v2/layers/(其餘件複製 rig_v1/layers)
"""
import json, cv2, numpy as np, os, shutil, argparse
import scipy.sparse as sps, scipy.sparse.linalg as spl

def poisson_hidden(rgb, omega, dir_mask, eps=1e-3, noguide=None):
    """自寫 Poisson(cv2.seamlessClone 對此用法無效:toy 測試 step 完全保留)。
    Ω=hidden:引導梯度 = 補圖自身梯度(Ω 內鄰居之間);Dirichlet = 可見本件像素(值取原圖,跨界引導梯度設 0 → 階梯被攤平);
    透明鄰居 = Neumann(略過)。eps 正則讓無可見鄰接的孤島維持原值。"""
    H, W = omega.shape; ids = -np.ones((H, W), int); ys, xs = np.where(omega); n = len(ys); ids[ys, xs] = np.arange(n)
    g = rgb.astype(float); rows, cols, vals = [], [], []; diag = np.full(n, eps); b = eps * g[ys, xs]
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        qy, qx = ys + dy, xs + dx; ok = (qy >= 0) & (qy < H) & (qx >= 0) & (qx < W)
        qy = np.clip(qy, 0, H - 1); qx = np.clip(qx, 0, W - 1)
        inn = ok & omega[qy, qx]; dr = ok & dir_mask[qy, qx]
        diag += inn + dr
        r = np.flatnonzero(inn); rows += [r]; cols += [ids[qy[r], qx[r]]]; vals += [-np.ones(len(r))]
        gi = inn if noguide is None else inn & ~noguide[ys, xs] & ~noguide[qy, qx]  # band 內/跨 band 引導梯度 = 0
        b[gi] += g[ys[gi], xs[gi]] - g[qy[gi], qx[gi]]
        b[dr] += g[qy[dr], qx[dr]]
    A = sps.csr_matrix((np.r_[diag, np.concatenate(vals)], (np.r_[np.arange(n), np.concatenate(rows)], np.r_[np.arange(n), np.concatenate(cols)])), shape=(n, n))
    out = rgb.copy(); sol = np.stack([spl.spsolve(A.tocsc(), b[:, k]) for k in range(3)], 1)
    out[ys, xs] = np.clip(sol, 0, 255).astype(np.uint8); return out

ap = argparse.ArgumentParser(); ap.add_argument('--parts', default='tails_mass'); ap.add_argument('--band', type=int, default=3); a = ap.parse_args()
R = 'tools/mesh_gen/s4_data/chunk60/'; I = R + 'rig_v1/layers/'; O = R + 'rig_v2/layers/'
os.makedirs(O, exist_ok=True); m = json.load(open(I + 'manifest.json')); H, W = 898, 460
for f in os.listdir(I): shutil.copy(I + f, O + f)
full = {}
for p in m['parts']:
    im = cv2.imread(I + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H, W, 4), np.uint8); c[y:y + h, x:x + w] = im; full[p['id']] = c
rep = {}
for pid in a.parts.split(','):
    p = next(q for q in m['parts'] if q['id'] == pid); c = full[pid].copy(); al = c[:, :, 3] >= 128
    front = np.zeros((H, W), bool)
    for q in m['parts']:
        if q['z'] < p['z']: front |= full[q['id']][:, :, 3] >= 128
    hidden = al & front
    bgr = c[:, :, :3].astype(int); B, G, Rr = bgr[..., 0], bgr[..., 1], bgr[..., 2]
    rem = hidden & (((Rr - G > 45) & (Rr > 90)) | ((Rr > 150) & (G > 110) & (B < 90)))
    rem = cv2.dilate(rem.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; rem &= hidden
    rgb = c[:, :, :3].copy()
    # 透明區先外推填色,避免 Poisson 邊界吃到黑色
    rgb = cv2.inpaint(rgb, ((~al) | rem).astype(np.uint8), 5, cv2.INPAINT_TELEA)
    # 交界外 BAND px 是前件(披帛)的半透明描邊殘色,不當邊界值;解在 hidden∪band、只寫回 hidden
    band = (cv2.dilate(hidden.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.band + 1, 2 * a.band + 1))) > 0) & al & ~hidden
    cl = poisson_hidden(rgb, hidden | band, al & ~hidden & ~band, noguide=band)
    mk = hidden
    out = c.copy(); out[:, :, :3] = np.where(mk[..., None], cl, np.where(rem[..., None], rgb, c[:, :, :3]))
    # 寫回(同 offset/size)
    x, y = p['offset']; w, h = p['size']; cv2.imwrite(O + p['file'], out[y:y + h, x:x + w])
    vis = al & ~front
    rep[pid] = {'hidden_px': int(hidden.sum()), 'remnant_px': int(rem.sum()), 'visible_changed_px': int((np.abs(out[:, :, :3].astype(int) - c[:, :, :3]).sum(2)[vis] > 0).sum())}
json.dump(rep, open(O + 'harmonize_report.json', 'w'), indent=1); print(rep)
