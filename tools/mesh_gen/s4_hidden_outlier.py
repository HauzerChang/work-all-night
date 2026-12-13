#!/usr/bin/env python3
"""chunk406 (h):隱藏補圖區離群碎點清除 —— AC5t crack tile 目視 = tails_mass 隱藏補料上的粉色短劃、白碎點、暗點列(動作中曝光可見)。
只改「setup 不可見(被上層蓋)且某動畫曝光過」的像素 → setup 逐位元不變。
離群 = max_c |layer − median_k(layer)| > thr 的小連通塊(≤ max-area);以 median 值取代(只換離群像素,不平滑整區 → 不造平塊)。
用法: python tools/mesh_gen/s4_hidden_outlier.py <layers_dir> <out_layers_dir> --slot tails_mass --exp a.npz,b.npz,... [--k 7] [--thr 40]
        [--max-area 40] [--dilate 2] [--dry] [--json out.json]
  exp.npz = s4_exposed_hidden.py 產物(hidden = setup 被蓋、exposed = 某幀露出);--dilate:曝光聯集外擴(tile 特徵 9px 窗會吃到鄰點)。
"""
import argparse, json, os, shutil
import cv2, numpy as np
H, W = 898, 460
ap = argparse.ArgumentParser()
ap.add_argument('layers'); ap.add_argument('out'); ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--exp', required=True)
ap.add_argument('--k', type=int, default=7); ap.add_argument('--thr', type=int, default=40); ap.add_argument('--max-area', type=int, default=40)
ap.add_argument('--dilate', type=int, default=2); ap.add_argument('--dry', action='store_true'); ap.add_argument('--json')
ap.add_argument('--dark-only', action='store_true'); ap.add_argument('--fill-only', type=int, default=0, help='>0:只動 max_c|layer−原圖|>N 的像素(真補料);chunk406 r1 教訓:exp.npz hidden 內 74% 離群點 = 原圖天然毛尖,被換成 median 後離原圖 46'); ap.add_argument('--bbox', help='x0,y0,x1,y1 只處理此畫面框')
a = ap.parse_args()
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in m['parts'] if p['id'] == a.slot)
im = cv2.imread(os.path.join(a.layers, P['file']), -1); x0, y0 = P['offset']; h, w = im.shape[:2]
hid = np.zeros((H, W), bool); ex = np.zeros((H, W), bool)
for f in a.exp.split(','):
    d = np.load(f); hid |= d['hidden']; ex |= d['exposed']
if a.dilate: ex = cv2.dilate(ex.astype(np.uint8), np.ones((2 * a.dilate + 1,) * 2, np.uint8)) > 0
zone = (hid & ex)[y0:y0 + h, x0:x0 + w] & (im[:, :, 3] == 255)
if a.bbox:
    bx0, by0, bx1, by1 = map(int, a.bbox.split(',')); bb = np.zeros_like(zone); bb[max(0, by0 - y0):by1 - y0, max(0, bx0 - x0):bx1 - x0] = True; zone &= bb
rgb = im[:, :, :3].copy()
# median 只用件內像素:α<255 處以原值,避免把畫布黑拉進來
med = cv2.medianBlur(rgb, a.k)
dev = np.abs(rgb.astype(int) - med.astype(int)).max(2)
cand = zone & (dev > a.thr)
if a.fill_only:
    src = cv2.imread('assets/jiuwei_yanlian_char_crop.png')[y0:y0 + h, x0:x0 + w]
    cand &= np.abs(rgb.astype(int) - src.astype(int)).max(2) > a.fill_only
if a.dark_only: cand &= rgb.astype(int).sum(2) < med.astype(int).sum(2)
n, lab, st, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=8)
keep = np.zeros_like(cand); blobs = []
for i in range(1, n):
    if st[i, 4] <= a.max_area:
        keep |= lab == i; blobs.append([int(st[i, 0] + x0), int(st[i, 1] + y0), int(st[i, 2]), int(st[i, 3]), int(st[i, 4])])
res = {'slot': a.slot, 'zone_px': int(zone.sum()), 'cand_px': int(cand.sum()), 'fixed_px': int(keep.sum()), 'n_blobs': len(blobs),
       'big_skipped': int(sum(1 for i in range(1, n) if st[i, 4] > a.max_area)), 'blobs': blobs}
if not a.dry:
    if os.path.abspath(a.out) != os.path.abspath(a.layers):
        if os.path.exists(a.out): shutil.rmtree(a.out)
        shutil.copytree(a.layers, a.out)
    o = im.copy(); o[:, :, :3][keep] = med[keep]; cv2.imwrite(os.path.join(a.out, P['file']), o)
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'blobs'}))
