"""S4 chunk343:exemplar(Criminisi 式)patch 補圖 —— 取代 TELEA 拉絲/殘留身體像素。
python tools/mesh_gen/s4_patch_fill.py <layers_in> <exposure.npz> <gate.json> <out_png> [--slot tails_mass] [--patch 9] [--win 70] [--grow 2]
目標區 = gate 標旗的 16px tile ∩ hidden(外擴 grow px 仍 ∩ hidden)—— 絕不動可見像素、不動 alpha。
來源 = 同件可見區(α≥128、未被前件蓋)中完整落在可見區的 patch 中心(步距 2,限 target ±win)。
順序 = 優先度 conf×(1+data);data = 邊界法向 · 等照線(Criminisi 2004)。每步 SSD(已知像素、Lab)最小者整塊貼上未知像素。
另存 <out_png>.json:補了多少 px、步數。"""
import json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exp'); ap.add_argument('gate'); ap.add_argument('out')
ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--patch', type=int, default=9); ap.add_argument('--win', type=int, default=70)
ap.add_argument('--grow', type=int, default=2); ap.add_argument('--tile', type=int, default=16)
ap.add_argument('--smooth', type=int, default=0, help='目標區形態學 close+open 圓核直徑(去方塊形)')
ap.add_argument('--foreign', type=float, default=0, help='>0:曝光隱藏區中顏色離同件可見區 k-means 中心 > 該分位(可見區自身 p98×此倍數)的像素加入目標')
ap.add_argument('--residue', type=int, default=0, help='>0:可見區內距前件邊界 ≤N px 的細暗線 + 曝光隱藏區內全部細暗線(black-hat>45)加入目標(切件殘留接觸線,動起來變裂線)')
ap.add_argument('--alpha_close', type=int, default=0, help='>0:隱藏區半透明裂縫(close_k(α)−α>30)→ α=close 值並加入補圖目標(chunk343:舊髮界 α 136–182 → 擺出時透底成暗線)')
ap.add_argument('--em', type=int, default=0, help='Wexler 2007 EM 迭代次數(密集 patch NN + 高斯加權投票)')
ap.add_argument('--em_step', type=int, default=3)
ap.add_argument('--target_mask', help='chunk350:額外目標區(全畫布灰階 png,>0)∩ hidden —— 例 s4_zone_gate 的 zone(手擺開曝光區)')
ap.add_argument('--src_clean', type=int, default=0, help='chunk350:>0 → patch 來源排除任何前件 α>此值的像素(半透明袖下的異物不當來源)')
ap.add_argument('--src_box', help='chunk350:x0,y0,x1,y1 → patch 來源限此框(全畫布座標;避開手/大腿間暗楔+袖口橘線)')
ap.add_argument('--ring', type=int, default=0, help='chunk350:>0 → target_mask 範圍內、前件不透明區外緣 N px 的後件像素也補(切件殘留亮框;會改 setup 這圈像素)')
ap.add_argument('--zone_alpha_k', type=int, default=11, help='zone_alpha 的 close 核徑(大核會把天然 BG 楔(手/腿間)也封起來 → 大擺幅時成真縫,chunk350 r6)')
ap.add_argument('--zone_alpha', type=int, default=0, help='chunk350:>0 → target_mask 外擴此 px 內 α 裂縫(close 11 − α>30)補 α=255 並加入目標(手緣透底白邊)')
ap.add_argument('--poisson', action='store_true', help='補完後梯度域混合(Jacobi),邊界取周圍已知像素')
a = ap.parse_args(); H, W = 898, 460; r = a.patch // 2
m = json.load(open(a.layers.rstrip('/') + '/manifest.json')); P = next(p for p in m['parts'] if p['id'] == a.slot)
im = cv2.imread(a.layers.rstrip('/') + '/' + P['file'], -1); x0, y0 = P['offset']; h, w = im.shape[:2]
c = np.zeros((H, W, 4), np.uint8); c[y0:y0 + h, x0:x0 + w] = im
d = np.load(a.exp); hid = d['hidden']; al = c[:, :, 3] >= 128; vis = al & ~hid
g = json.load(open(a.gate)); tgt = np.zeros((H, W), bool)
for y, x in g['flag_tiles']: tgt[y:y + a.tile, x:x + a.tile] = True
tgt = cv2.dilate(tgt.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8))
if a.smooth:
    K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.smooth, a.smooth))
    tgt = cv2.morphologyEx(cv2.morphologyEx(tgt, cv2.MORPH_CLOSE, K), cv2.MORPH_OPEN, K)
tgt = (tgt > 0) & hid
if a.target_mask: tgt |= (cv2.imread(a.target_mask, 0) > 0) & hid
lab0 = cv2.cvtColor(np.ascontiguousarray(c[:, :, :3]), cv2.COLOR_BGR2LAB).astype(np.float32); info = {}
if a.foreign:
    ref = vis & (cv2.erode(al.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0); X = lab0[ref][::7]
    _, _, C = cv2.kmeans(X, 12, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    dist = lambda Z: np.sqrt(((Z[:, None, :] - C[None]) ** 2).sum(2)).min(1)
    thr = np.percentile(dist(X), 98) * a.foreign
    fm = np.zeros((H, W), bool); ys_, xs_ = np.nonzero(d['exposed']); fm[ys_, xs_] = dist(lab0[ys_, xs_]) > thr
    fm = cv2.morphologyEx(fm.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    fm = (cv2.dilate(fm, np.ones((5, 5), np.uint8)) > 0) & hid; info['foreign_px'] = int(fm.sum()); info['foreign_thr'] = round(float(thr), 1); tgt |= fm
if a.residue:
    fr_al = np.zeros((H, W), bool)
    for q in m['parts']:
        if q['z'] < P['z']:
            qi = cv2.imread(a.layers.rstrip('/') + '/' + q['file'], -1); qx, qy = q['offset']; qh, qw = qi.shape[:2]
            t_ = np.zeros((H, W), bool); t_[qy:qy + qh, qx:qx + qw] = qi[:, :, 3] >= 128; fr_al |= t_
    edge = cv2.dilate(fr_al.astype(np.uint8), np.ones((2 * a.residue + 1,) * 2, np.uint8)) > 0
    Yr = cv2.cvtColor(np.ascontiguousarray(c[:, :, :3]), cv2.COLOR_BGR2GRAY).astype(np.float32)
    clo = cv2.morphologyEx(Yr, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    rl = (clo - Yr > 45) & (clo > 120) & al & ((edge & ~hid) | d['exposed'])  # 曝光隱藏區內的細暗線不論距離皆納入
    rl = cv2.dilate(rl.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    info['residue_px'] = int((rl & al & ~hid).sum()); info['residue_hidden_px'] = int((rl & hid).sum()); tgt |= rl & al
if a.alpha_close:
    A = c[:, :, 3]; Ac = cv2.morphologyEx(A, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.alpha_close, a.alpha_close)))
    FR = np.zeros((H, W), bool)  # setup 時前件覆蓋(只改看不到的像素;r4 教訓:~vis 不夠,α<128 的可見縫會被誤補 → AC3b)
    for q in m['parts']:
        if q['z'] < P['z']:
            qi = cv2.imread(a.layers.rstrip('/') + '/' + q['file'], -1); qx, qy = q['offset']; qh, qw = qi.shape[:2]
            t_ = np.zeros((H, W), bool); t_[qy:qy + qh, qx:qx + qw] = qi[:, :, 3] >= 128; FR |= t_
    ac = (Ac.astype(int) - A > 30) & (Ac >= 200) & FR
    info['alpha_crack_px'] = int(ac.sum()); c[:, :, 3][ac] = Ac[ac]; al = c[:, :, 3] >= 128; tgt |= ac
if a.target_mask and a.zone_alpha:
    A = c[:, :, 3]; Ac = cv2.morphologyEx(A, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.zone_alpha_k, a.zone_alpha_k)))
    zm = cv2.dilate((cv2.imread(a.target_mask, 0) > 0).astype(np.uint8), np.ones((2 * a.zone_alpha + 1,) * 2, np.uint8)) > 0
    zc_ = (Ac.astype(int) - A > 8) & (Ac >= 200) & zm   # 淺 α 凹陷(192–250)也算:擺開後成亮輪廓線(chunk350 r4)
    info['zone_alpha_px'] = int(zc_.sum()); c[:, :, 3][zc_] = Ac[zc_]; al = c[:, :, 3] >= 128; tgt |= zc_; hid = hid | zc_
if a.target_mask and a.ring:
    fa = np.zeros((H, W), np.uint8)
    for q in m['parts']:
        if q['z'] < P['z']:
            qi = cv2.imread(a.layers.rstrip('/') + '/' + q['file'], -1); qx, qy = q['offset']; qh, qw = qi.shape[:2]
            t_ = np.zeros((H, W), np.uint8); t_[qy:qy + qh, qx:qx + qw] = qi[:, :, 3]; fa = np.maximum(fa, t_)
    zm = cv2.dilate((cv2.imread(a.target_mask, 0) > 0).astype(np.uint8), np.ones((2 * a.ring + 1,) * 2, np.uint8)) > 0
    fb = cv2.dilate((fa >= 128).astype(np.uint8), np.ones((2 * a.ring + 1,) * 2, np.uint8)) > 0
    rg = zm & al & fb & (fa < 128)  # 前件外緣 ring px(前件 α 二值 → 殘留亮框落在後件可見側)
    info['ring_px'] = int(rg.sum()); tgt |= rg
orig = c.copy()
lab = cv2.cvtColor(np.ascontiguousarray(c[:, :, :3]), cv2.COLOR_BGR2LAB).astype(np.float32)
known = al & ~tgt; conf = known.astype(np.float32)
srcm = vis & ~tgt
if a.src_clean:
    for q in m['parts']:
        if q['z'] < P['z']:
            qi = cv2.imread(a.layers.rstrip('/') + '/' + q['file'], -1); qx, qy = q['offset']; qh, qw = qi.shape[:2]
            t_ = np.zeros((H, W), bool); t_[qy:qy + qh, qx:qx + qw] = qi[:, :, 3] > a.src_clean; srcm &= ~t_
if a.src_box:
    bx = [int(v) for v in a.src_box.split(',')]; bm = np.zeros((H, W), bool); bm[bx[1]:bx[3], bx[0]:bx[2]] = True; srcm &= bm
src_ok = cv2.erode(srcm.astype(np.uint8), np.ones((a.patch, a.patch), np.uint8)) > 0
sy, sx = np.nonzero(src_ok); keep = (sy % 2 == 0) & (sx % 2 == 0); sy, sx = sy[keep], sx[keep]
pad = lambda A: np.pad(A, ((r, r), (r, r)) + ((0, 0),) * (A.ndim - 2))
labp = pad(lab); off = np.arange(-r, r + 1)
SRC = np.stack([labp[sy + r + dy, sx + r + dx] for dy in off for dx in off], 1)  # (n, p*p, 3)
todo = tgt.copy(); steps = 0; filled = int(tgt.sum())
Yg = cv2.cvtColor(np.ascontiguousarray(c[:, :, :3]), cv2.COLOR_BGR2GRAY).astype(np.float32)
while todo.any():
    kn = (al & ~todo)
    front = todo & (cv2.dilate(kn.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
    fy, fx = np.nonzero(front)
    if len(fy) == 0: fy, fx = np.nonzero(todo)
    cf = cv2.boxFilter(conf * kn, -1, (a.patch, a.patch), normalize=True)
    gx = cv2.Sobel(Yg * kn, cv2.CV_32F, 1, 0); gy = cv2.Sobel(Yg * kn, cv2.CV_32F, 0, 1)
    nx = cv2.Sobel(kn.astype(np.float32), cv2.CV_32F, 1, 0); ny = cv2.Sobel(kn.astype(np.float32), cv2.CV_32F, 0, 1)
    data = np.abs(-gy * nx + gx * ny) / (255.0 * 4 + 1e-3)
    pr = cf[fy, fx] * (1 + data[fy, fx]); k = int(np.argmax(pr)); py, px = int(fy[k]), int(fx[k])
    tp = np.stack([labp[py + r + dy, px + r + dx] for dy in off for dx in off], 0)
    kp = np.stack([np.pad(kn, r)[py + r + dy, px + r + dx] for dy in off for dx in off], 0).astype(np.float32)
    near = (np.abs(sy - py) <= a.win) & (np.abs(sx - px) <= a.win)
    if near.sum() < 50: near = np.ones(len(sy), bool)
    S = SRC[near]; ssd = (((S - tp[None]) ** 2).sum(2) * kp[None]).sum(1) / max(kp.sum(), 1)
    j = int(np.argmin(ssd)); qy, qx = int(sy[near][j]), int(sx[near][j])
    for dy in off:
        for dx in off:
            yy, xx = py + dy, px + dx
            if 0 <= yy < H and 0 <= xx < W and todo[yy, xx]:
                c[yy, xx, :3] = c[qy + dy, qx + dx, :3]; lab[yy, xx] = lab[qy + dy, qx + dx]; labp[yy + r, xx + r] = lab[yy, xx]
                Yg[yy, xx] = cv2.cvtColor(c[yy:yy + 1, xx:xx + 1, :3], cv2.COLOR_BGR2GRAY)[0, 0]
                todo[yy, xx] = False; conf[yy, xx] = cf[py, px]
    steps += 1
if a.em:
    # 密集 NN:目標區附近 patch 中心(步距 em_step)→ 可見區來源 patch(SRC 子取樣)最小 L2;投票 = 高斯權重平均
    ty, tx = np.nonzero(cv2.dilate(tgt.astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8)) > 0)
    sel = (ty % a.em_step == 0) & (tx % a.em_step == 0); ty, tx = ty[sel], tx[sel]
    sub = np.arange(0, len(sy), 2); S2 = SRC[sub].reshape(len(sub), -1); S2n = (S2 ** 2).sum(1); sy2, sx2 = sy[sub], sx[sub]
    gk = np.exp(-(off[:, None] ** 2 + off[None, :] ** 2) / (2 * (r / 1.5) ** 2)).ravel()
    for it in range(a.em):
        labp = pad(lab)
        TP = np.stack([labp[ty + r + dy, tx + r + dx] for dy in off for dx in off], 1).reshape(len(ty), -1)
        best = np.empty(len(ty), int)
        for b0_ in range(0, len(ty), 512):
            D = S2n[None] - 2 * TP[b0_:b0_ + 512] @ S2.T
            best[b0_:b0_ + 512] = np.argmin(D, 1)
        acc = np.zeros((H, W, 3), np.float64); wsum = np.zeros((H, W))
        for k_, (dy, dx) in enumerate([(dy, dx) for dy in off for dx in off]):
            yy, xx = ty + dy, tx + dx; ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
            v = SRC[sub][best, k_]
            np.add.at(acc, (yy[ok], xx[ok]), v[ok] * gk[k_]); np.add.at(wsum, (yy[ok], xx[ok]), gk[k_])
        upd = tgt & (wsum > 0); lab[upd] = (acc[upd] / wsum[upd][:, None]).astype(np.float32)
    c[:, :, :3][tgt] = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)[tgt]
def bstep(img, mask, seen=None):
    seen = (al if seen is None else seen)
    # 目標區邊界兩側 3px 亮度(7x7 平均)差 p90 —— 方塊/色差硬邊量測
    Y = cv2.blur(cv2.cvtColor(np.ascontiguousarray(img[:, :, :3]), cv2.COLOR_BGR2GRAY).astype(np.float32), (7, 7))
    din = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 3); dout = cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 3)
    gy, gx = np.gradient(dout - din); ys, xs = np.nonzero((dout > 0) & (dout <= 1.5) & seen); o = []
    for y, x in zip(ys[::2], xs[::2]):
        n = np.array([gy[y, x], gx[y, x]]); nn = np.linalg.norm(n)
        if nn < 1e-6: continue
        n /= nn; p = (int(round(y + 3 * n[0])), int(round(x + 3 * n[1]))); q = (int(round(y - 4 * n[0])), int(round(x - 4 * n[1])))
        if 0 <= p[0] < H and 0 <= q[0] < H and 0 <= p[1] < W and 0 <= q[1] < W and al[p] and mask[q]: o.append(abs(Y[p] - Y[q]))
    return round(float(np.percentile(o, 90)), 2) if o else 0.0
if a.poisson:
    # 梯度域:解 Δf = Δ(patch 結果) in tgt,邊界 = 周圍像素(Jacobi + 多尺度初值 = patch 結果)
    f = c[:, :, :3].astype(np.float32); g0 = f.copy(); ys, xs = np.nonzero(tgt)
    lapg = 4 * g0[ys, xs] - g0[ys - 1, xs] - g0[ys + 1, xs] - g0[ys, xs - 1] - g0[ys, xs + 1]
    # 只用 tgt 內部梯度(跨邊界那條梯度不用 → 邊界色差被吸收)
    for it in range(600):
        nb = f[ys - 1, xs] + f[ys + 1, xs] + f[ys, xs - 1] + f[ys, xs + 1]
        inner = [tgt[ys - 1, xs], tgt[ys + 1, xs], tgt[ys, xs - 1], tgt[ys, xs + 1]]
        gsum = sum((g0[ys, xs] - g0[yy, xx]) * t[:, None] for (yy, xx), t in zip([(ys - 1, xs), (ys + 1, xs), (ys, xs - 1), (ys, xs + 1)], inner))
        f[ys, xs] = (nb + gsum) / 4
    c[:, :, :3] = np.clip(f, 0, 255).astype(np.uint8)
SEEN = vis | d['exposed']  # 只量會被看見的外側(未曝光的隱藏像素永遠看不到)
b0 = bstep(orig, tgt, SEEN); b1 = bstep(c, tgt, SEEN)
# 天然基線:可見區內同形狀(目標區平移到可見區)不可得 → 用可見區隨機圓洞邊界的同指標
rng = np.random.default_rng(1); vv = cv2.erode(vis.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0; yy, xx = np.nonzero(vv); hm = np.zeros((H, W), np.uint8)
for i in range(30): j = rng.integers(len(yy)); cv2.circle(hm, (int(xx[j]), int(yy[j])), int(rng.integers(6, 14)), 1, -1)
al_s = al; base = bstep(orig, (hm > 0) & vis)
cv2.imwrite(a.out, c[y0:y0 + h, x0:x0 + w])
R = {**info, 'filled_px': filled, 'steps': steps, 'bstep_before': b0, 'bstep_after': b1, 'bstep_base': base, 'AC5b': b1 <= 1.5 * base}
json.dump(R, open(a.out + '.json', 'w')); print(json.dumps(R))
