#!/usr/bin/env python3
"""chunk381:擬態補料重補(AC5x)。隱藏補料取了原圖 = 上層蓋件的顏色(例 boot_right 在白尾毛下補成灰白條),
動作中露出像蓋件殘影黏在本件上 → 以「本件自身非擬態像素」TELEA 外推重補。只改 H 區(setup 被蓋)→ setup 渲染不變。

python tools/mesh_gen/s4_mimic_fill.py <layers> <mask_dir> <out_layers> --slots a,b [--dilate 2] [--radius 5] [--min-blob 40]
  mask_dir = s4_exposure_census.py --mask-dir 產物(<slot>.png 曝光擬態塊、<slot>_all.png 全擬態、<slot>_H.png 隱藏區;全畫布)。
  修補區 = 曝光擬態塊中 ≥ min-blob 的連通塊,外擴 dilate px,限 H 且 α≥128;TELEA 已知像素 = 件內不透明、非修補、非任何擬態。
"""
import argparse, json, os, shutil
import cv2, numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('mask_dir'); ap.add_argument('out')
ap.add_argument('--slots', required=True); ap.add_argument('--dilate', type=int, default=2); ap.add_argument('--radius', type=int, default=5)
ap.add_argument('--min-blob', type=int, default=40)
a = ap.parse_args()
man = json.load(open(os.path.join(a.layers, 'manifest.json'))); parts = {p['id']: p for p in man['parts']}
if os.path.abspath(a.layers) != os.path.abspath(a.out):
    if os.path.exists(a.out): shutil.rmtree(a.out)
    shutil.copytree(a.layers, a.out)
rep = {}
for sid in a.slots.split(','):
    p = parts[sid]; f = os.path.join(a.out, p['file']); im = cv2.imread(f, -1); h, w = im.shape[:2]; x0, y0 = p['offset']
    rd = lambda k: cv2.imread(os.path.join(a.mask_dir, f'{sid}{k}.png'), 0)[y0:y0 + h, x0:x0 + w] > 0
    me, mall, H = rd(''), rd('_all'), rd('_H')
    n, lab, st, _ = cv2.connectedComponentsWithStats(me.astype(np.uint8), connectivity=8)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= a.min_blob])
    op = im[:, :, 3] >= 128
    mask = (cv2.dilate(keep.astype(np.uint8), np.ones((2 * a.dilate + 1,) * 2, np.uint8)) > 0) & H & op
    rep[sid] = {'blobs': sorted([int(st[i, 4]) for i in range(1, n) if st[i, 4] >= a.min_blob], reverse=True), 'fixed_px': int(mask.sum())}
    if not mask.any(): continue
    inm = (mask | mall | ~op).astype(np.uint8) * 255
    fill = cv2.inpaint(np.ascontiguousarray(im[:, :, :3]), inm, a.radius, cv2.INPAINT_TELEA)
    im[mask, :3] = fill[mask]; cv2.imwrite(f, im)
json.dump(rep, open(os.path.join(a.out, 'mimic_fill_report.json'), 'w'), indent=1); print(json.dumps(rep))
