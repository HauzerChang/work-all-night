#!/usr/bin/env python3
"""chunk413 (i7):異件碎屑孤島「改歸屬」—— 把 <src> 件的小島 RGB 寫進 <dst> 件同畫布位置(dst 該處須 α==255),src 清 α。
setup:dst 在 src 底下且全墊 → 合成逐位元同(chunk413 驗 0px);動畫:島改跟 dst 走,不再懸浮在背景口袋上。
python tools/mesh_gen/s4_island_reassign.py <layers> <out> --src hair_main --dst tails_mass --ids 4,5,6
  ids = src α≥128 的 8 連通標號(scipy.ndimage.label 次序)。
驗收:`s4_debris_hole_check.py`(新破洞須全落在島足跡 +1px 內)、setup.png 逐位元同、AC5t_r 不升。"""
import argparse, json, os, shutil, cv2, numpy as np
from scipy import ndimage as nd
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('out'); ap.add_argument('--src', default='hair_main'); ap.add_argument('--dst', default='tails_mass')
ap.add_argument('--ids', default='4,5,6'); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
man = {p['id']: p for p in json.load(open(os.path.join(a.out, 'manifest.json')))['parts']}
S, T = man[a.src], man[a.dst]; fs, ft = os.path.join(a.out, S['file']), os.path.join(a.out, T['file'])
h = cv2.imread(fs, -1); t = cv2.imread(ft, -1)
lab, n = nd.label(h[..., 3] >= 128, np.ones((3, 3))); m = np.isin(lab, [int(i) for i in a.ids.split(',')]); ys, xs = np.nonzero(m)
(hx, hy), (tx, ty) = S['offset'], T['offset']; yy, xx = ys + hy - ty, xs + hx - tx
assert (yy >= 0).all() and (xx >= 0).all() and (yy < t.shape[0]).all() and (xx < t.shape[1]).all() and (t[yy, xx, 3] == 255).all(), 'dst not fully opaque under island'
t[yy, xx, :3] = h[ys, xs, :3]; h[m] = 0; cv2.imwrite(fs, h); cv2.imwrite(ft, t); print('reassigned', int(m.sum()), a.src, '->', a.dst)
