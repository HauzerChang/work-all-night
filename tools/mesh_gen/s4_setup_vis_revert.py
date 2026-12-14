#!/usr/bin/env python3
"""chunk413:改色類修補的 setup 保真收尾 —— 把 <new> 中 <part> 被改過、且 setup 時該件是最上層可見(合成 ≈ 該 slot 渲染)的像素還原 <ref>。
python tools/mesh_gen/s4_setup_vis_revert.py <ref_layers> <new_layers> <out> <setup_fr_dir(含 setup.png 與 slots/setup_<slot>.png)> --part hair_main [--tol 6] [--grow 1]
(setup 渲染與 layer 逐位元同、件內座標 = 畫布 − offset,chunk404 已驗。)"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('new'); ap.add_argument('out'); ap.add_argument('fr')
ap.add_argument('--part', default='hair_main'); ap.add_argument('--tol', type=int, default=6); ap.add_argument('--grow', type=int, default=1); a = ap.parse_args()
M = json.load(open(os.path.join(a.new, 'manifest.json'))); P = next(p for p in M['parts'] if p['id'] == a.part); ox, oy = P['offset']
R = cv2.imread(os.path.join(a.ref, P['file']), -1); N = cv2.imread(os.path.join(a.new, P['file']), -1); h, w = N.shape[:2]
c = cv2.imread(os.path.join(a.fr, 'setup.png'), -1); s = cv2.imread(os.path.join(a.fr, 'slots', f'setup_{a.part}.png'), -1)
vis = (s[:, :, 3] >= 128) & (np.abs(c[:, :, :3].astype(int) - s[:, :, :3].astype(int)).max(2) <= a.tol) & (np.abs(c[:, :, 3].astype(int) - s[:, :, 3].astype(int)) <= a.tol)
if a.grow: vis = cv2.dilate(vis.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0
V = vis[oy:oy + h, ox:ox + w]; ch = (R != N).any(2); rv = ch & V
if os.path.abspath(a.out) != os.path.abspath(a.new): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.new, a.out)
N[rv] = R[rv]; cv2.imwrite(os.path.join(a.out, P['file']), N)
print(a.part, 'changed', int(ch.sum()), 'setup-visible reverted', int(rv.sum()), 'kept', int((ch & ~V).sum()))
