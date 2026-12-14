#!/usr/bin/env python3
"""chunk413:件外緣「暈邊線」量測(AC5h,報告)。渲染幀上,某 slot 的 α 邊帶像素若比「往內 2px」與「往外 2px」的合成色都亮(或都暗)> thr → halo。
python tools/mesh_gen/s4_halo_gate.py <q_tag_dir> --slot hair_main [--thr 12] [--d 2] [--bbox x,y,w,h] [--json R]
  邊帶 = slot 圖 α∈[64,250) 且合成中該 slot 在最上層近似(合成 α≥250);法向 = slot α 的 Sobel 梯度。
  輸出每動畫 halo_light / halo_dark 的 px·幀(越少越好)。"""
import argparse, glob, json, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('q'); ap.add_argument('--slot', default='hair_main'); ap.add_argument('--thr', type=float, default=12)
ap.add_argument('--d', type=float, default=2); ap.add_argument('--bbox'); ap.add_argument('--json'); a = ap.parse_args()
res = {}
for A in sorted(os.listdir(a.q)):
    fs = sorted(glob.glob(os.path.join(a.q, A, 'fr', 'f[0-9]*.png')))
    if not fs: continue
    nl = nd = ne = 0
    for f in fs:
        k = os.path.basename(f)[:-4]; s = cv2.imread(os.path.join(a.q, A, 'fr', 'slots', f'{k}_{a.slot}.png'), -1); c = cv2.imread(f, -1)
        if s is None: continue
        sa = s[:, :, 3].astype(np.float32); H, W = sa.shape
        band = (sa >= 64) & (sa < 250) & (c[:, :, 3] >= 250)
        # slot 像素須與合成一致(未被前件蓋):slot RGB ≈ 合成 RGB 在 slot α 高處無法判斷,改以 slot 內側點一致性檢查
        if a.bbox:
            bx, by, bw, bh = map(int, a.bbox.split(',')); bb = np.zeros_like(band); bb[by:by + bh, bx:bx + bw] = True; band &= bb
        gx = cv2.Sobel(sa, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(sa, cv2.CV_32F, 0, 1, ksize=3)
        ys, xs = np.nonzero(band)
        if not len(ys): continue
        g = np.stack([gx[ys, xs], gy[ys, xs]], 1); n = np.linalg.norm(g, axis=1) + 1e-6; g /= n[:, None]
        L = cv2.cvtColor(c[:, :, :3], cv2.COLOR_BGR2LAB)[:, :, 0].astype(np.float32)
        xi = np.clip(np.round(xs + g[:, 0] * a.d).astype(int), 0, W - 1); yi = np.clip(np.round(ys + g[:, 1] * a.d).astype(int), 0, H - 1)
        xo = np.clip(np.round(xs - g[:, 0] * a.d).astype(int), 0, W - 1); yo = np.clip(np.round(ys - g[:, 1] * a.d).astype(int), 0, H - 1)
        ok = (sa[yi, xi] >= 250) & (sa[yo, xo] < 16) & (c[yo, xo, 3] >= 250) & (np.abs(s[yi, xi, :3].astype(int) - c[yi, xi, :3].astype(int)).max(1) <= 6)
        le, li, lo = L[ys, xs], L[yi, xi], L[yo, xo]
        nl += int((ok & (le > np.maximum(li, lo) + a.thr)).sum()); nd += int((ok & (le < np.minimum(li, lo) - a.thr)).sum()); ne += int(ok.sum())
    res[A] = {'light': nl, 'dark': nd, 'n': ne}
res['all'] = {k: sum(v[k] for v in res.values()) for k in ('light', 'dark', 'n')}
print(json.dumps(res))
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
