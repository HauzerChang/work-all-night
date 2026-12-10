#!/usr/bin/env python3
"""chunk386 (l):方塊硬接縫柔化(只改 H,配 s4_hidden_merge → setup 逐位元同)。

python tools/mesh_gen/s4_seam_soften.py <layers> <slot> <step_mask.png(全畫布,s4_lp_step --mask-dir 的 <slot>.png)> <out.png(全畫布 RGBA)>
    [--mode poisson|telea] [--grow 6] [--hid hid.npz] [--cut 1]
poisson:Ω = dilate(step, grow) ∩ α≥128 ∩ hidden(若給 --hid);導引場 = 原圖相鄰差,但「兩端都在 dilate(step,1) 內」的相鄰對(接縫跨越對)設 0;
         Dirichlet 邊界 = Ω 外原值 → 解 Δf = div g(每通道 sparse)。效果:接縫處的色階被攤平到 Ω 內(紋理保留)。
telea  :band = dilate(step,1) ∩ hidden → cv2.inpaint TELEA r3(對照組)。
"""
import argparse, json, os, sys
import cv2, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402


def poisson(img, omega, cut):
    H, W = omega.shape; ys, xs = np.nonzero(omega); n = len(ys)
    idx = -np.ones((H, W), np.int64); idx[ys, xs] = np.arange(n)
    rows, cols, vals = [], [], []; b = np.zeros((n, img.shape[2]), np.float64); f = img.astype(np.float64)
    diag = np.zeros(n)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        qy, qx = ys + dy, xs + dx; inb = (qy >= 0) & (qy < H) & (qx >= 0) & (qx < W)
        qy2, qx2 = np.clip(qy, 0, H - 1), np.clip(qx, 0, W - 1)
        g = f[ys, xs] - f[qy2, qx2]                                     # 導引:p − q
        g[(cut[ys, xs] & cut[qy2, qx2])] = 0                             # 接縫跨越對 → 0
        g[~inb] = 0
        diag += inb; b += g
        inside = inb & omega[qy2, qx2]
        rows.append(np.nonzero(inside)[0]); cols.append(idx[qy2[inside], qx2[inside]]); vals.append(-np.ones(inside.sum()))
        out = inb & ~omega[qy2, qx2]
        b[out] += f[qy2[out], qx2[out]]                                  # Dirichlet
    rows = np.concatenate([np.arange(n)] + rows); cols = np.concatenate([np.arange(n)] + cols); vals = np.concatenate([diag] + vals)
    A = coo_matrix((vals, (rows, cols)), shape=(n, n)).tocsc()
    res = img.copy().astype(np.float64)
    sol = spsolve(A, b)
    res[ys, xs] = sol.reshape(n, -1)
    return np.clip(res, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('slot'); ap.add_argument('mask'); ap.add_argument('out')
    ap.add_argument('--mode', default='poisson'); ap.add_argument('--grow', type=int, default=6); ap.add_argument('--hid')
    ap.add_argument('--cut', type=int, default=1, help='接縫跨越帶半徑(chunk387:軟邊用 3)')
    a = ap.parse_args()
    m = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in m['parts'] if p['id'] == a.slot)
    C = wf.load_part(a.layers, P); al = C[:, :, 3] >= 128
    st = cv2.imread(a.mask, 0) > 0
    hid = np.load(a.hid)['hidden'] if a.hid else np.ones_like(al)
    st &= hid
    bgr = np.ascontiguousarray(C[:, :, :3])
    if a.mode == 'telea':
        band = (cv2.dilate(st.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & hid & al
        out = cv2.inpaint(bgr, band.astype(np.uint8), 3, cv2.INPAINT_TELEA); ch = band
    else:
        cut = cv2.dilate(st.astype(np.uint8), np.ones((2 * a.cut + 1,) * 2, np.uint8)) > 0
        om = (cv2.dilate(st.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.grow + 1,) * 2)) > 0) & al & hid
        out = poisson(bgr, om, cut); ch = om
    R = C.copy(); R[:, :, :3] = out; cv2.imwrite(a.out, R)
    d = np.abs(out.astype(int) - bgr.astype(int)).max(2)
    print(json.dumps({'slot': a.slot, 'mode': a.mode, 'seam_px': int(st.sum()), 'region_px': int(ch.sum()), 'changed_px': int((d > 0).sum()), 'max_delta': int(d.max())}))


if __name__ == '__main__':
    main()
