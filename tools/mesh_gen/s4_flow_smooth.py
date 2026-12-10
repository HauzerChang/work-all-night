#!/usr/bin/env python3
"""chunk388 (o):AC5o 相干崩塌區的「沿流向」平滑(LIC 式)—— 讓 mosaic 碎塊連成毛束。

r2 負結果:大塊搬移(s4_coh_refill,cell 32–64、Poisson/膜/方向 SSD)只把 low tile 從 51 降到 44–50:
搬來的相干片與周圍方向相衝,接縫 tile 變新 low(36 清掉、35 新生)。
本法不搬東西:以大尺度(ρ_big)結構張量取「毛束流向」場(大尺度把碎塊平均掉,得到周圍真實流向),
沿流向做 1D 高斯取樣平均(σ_along,±L px;逐步沿局部方向走 = 流線),垂直方向不模糊 → 保留跨毛束的明暗(HF),
在目標內以羽化權重混合。只改 hidden。
python tools/mesh_gen/s4_flow_smooth.py <layers> <slot> <low_mask.png> <hid.npz> <out.png> [--rho 10] [--sa 3] [--L 8] [--close 13] [--grow 4] [--feather 4] [--iters 1]
"""
import argparse, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_lp_step as lp  # noqa: E402


def flow(bgr, rho, sg=1.0):
    L = cv2.GaussianBlur(lp.to_lab(bgr)[:, :, 0].astype(np.float32), (0, 0), sg)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3)
    Jxx, Jyy, Jxy = [cv2.GaussianBlur(j, (0, 0), rho) for j in (gx * gx, gy * gy, gx * gy)]
    th = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy) + np.pi / 2  # 毛束(等照線)方向
    return np.cos(th).astype(np.float32), np.sin(th).astype(np.float32)


def lic(img, tx, ty, sa, Lh):
    H, W = img.shape[:2]; f = img.astype(np.float32); acc = f.copy(); wsum = np.ones((H, W, 1), np.float32)
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    for sgn in (1, -1):
        px, py = gx.copy(), gy.copy(); dx, dy = tx * sgn, ty * sgn
        for k in range(1, Lh + 1):
            # 沿局部方向走一步(流線);方向號誌保持連續(與上一步同向)
            ix = np.clip(px.round().astype(int), 0, W - 1); iy = np.clip(py.round().astype(int), 0, H - 1)
            ntx, nty = tx[iy, ix], ty[iy, ix]; s = np.sign(ntx * dx + nty * dy); s[s == 0] = 1
            dx, dy = ntx * s, nty * s; px = px + dx; py = py + dy
            w = np.float32(np.exp(-k * k / (2 * sa * sa)))
            r = cv2.remap(f, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            acc += w * (r[..., None] if r.ndim < f.ndim else r); wsum += w
    return acc / wsum


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('slot'); ap.add_argument('mask'); ap.add_argument('hid'); ap.add_argument('out')
    ap.add_argument('--rho', type=float, default=10); ap.add_argument('--sa', type=float, default=3); ap.add_argument('--L', type=int, default=8)
    ap.add_argument('--close', type=int, default=13); ap.add_argument('--grow', type=int, default=4); ap.add_argument('--feather', type=int, default=4)
    ap.add_argument('--iters', type=int, default=1)
    ap.add_argument('--hf', type=float, default=0, help='>0:沿流向 LIC 白噪聲(= 毛束紋)高通後注入,幅度 = 同件 V 的 HF 標準差 × 此倍數(補回 LIC 抹掉的高頻,避免 AC5p 平塊)'); ap.add_argument('--seed', type=int, default=388)
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == a.slot)
    C = wf.load_part(a.layers, P); al = C[:, :, 3] >= 128; hid = np.load(a.hid)['hidden'] & al
    K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.close, a.close))
    m = cv2.morphologyEx((cv2.imread(a.mask, 0) > 0).astype(np.uint8), cv2.MORPH_CLOSE, K)
    tgt = (cv2.dilate(m, np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0) & hid
    w = np.minimum(1, cv2.distanceTransform(tgt.astype(np.uint8), cv2.DIST_L2, 3) / max(a.feather, 1))[..., None] if a.feather else tgt[..., None].astype(np.float32)
    bgr = np.ascontiguousarray(C[:, :, :3]).copy()
    for _ in range(a.iters):
        tx, ty = flow(bgr, a.rho); sm = lic(bgr, tx, ty, a.sa, a.L)
        bgr = np.clip(bgr * (1 - w) + sm * w, 0, 255).astype(np.uint8)
    if a.hf:
        V = al & ~hid; f0 = np.ascontiguousarray(C[:, :, :3]).astype(np.float32)
        hfV = (f0 - cv2.GaussianBlur(f0, (0, 0), 2.5)).mean(2); amp = float(hfV[cv2.erode(V.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0].std())
        tx, ty = flow(bgr, a.rho); rng = np.random.default_rng(a.seed)
        nz = rng.standard_normal(al.shape).astype(np.float32)
        nl = lic(nz[..., None], tx, ty, a.sa * 1.5, a.L + 4)[..., 0]; nh = nl - cv2.GaussianBlur(nl, (0, 0), 2.5)
        nh /= max(float(nh[tgt].std()), 1e-6)
        bgr = np.clip(bgr.astype(np.float32) + (a.hf * amp * nh)[..., None] * w, 0, 255).astype(np.uint8)
        print(f'hf amp {amp:.2f}')
    o = C.copy(); o[:, :, :3] = bgr; o[~tgt, :3] = C[~tgt, :3]
    cv2.imwrite(a.out, o); print(f'target {int(tgt.sum())} changed {int((o != C).any(2).sum())}')


if __name__ == '__main__':
    main()
