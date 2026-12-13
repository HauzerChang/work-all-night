#!/usr/bin/env python3
"""chunk409 (i):烤入遮擋物修補 —— s4_bake_census.py --mask-dir 的 foreign ∪ ghost 像素(皆 ⊂ setup 被 α≥opaque 前件蓋住的曝光 H)
以本件其餘像素 TELEA 補色(遮擋物色換成本件延伸色);只動被蓋像素 → setup 合成不變。

python tools/mesh_gen/s4_bake_fix.py <layers> <census_mask_dir> <out_layers> [--parts a,b] [--grow 1] [--radius 5] [--keys foreign,ghost]
  grow:目標在 baked 內膨脹 px(收抗鋸齒過渡);輸出 out_layers(其餘檔照抄)+ out_layers/bake_fix.json。
"""
import argparse, json, os, shutil, cv2, numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('mdir'); ap.add_argument('out')
ap.add_argument('--parts'); ap.add_argument('--grow', type=int, default=1); ap.add_argument('--radius', type=int, default=5)
ap.add_argument('--keys', default='foreign,ghost')
a = ap.parse_args(); W0, H0 = 460, 898
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); rep = {}
for p in m['parts']:
    f = os.path.join(a.mdir, p['id'] + '.npz')
    if not os.path.exists(f) or (a.parts and p['id'] not in a.parts.split(',')): continue
    d = np.load(f); M = np.zeros((H0, W0), bool)
    for k in a.keys.split(','): M |= d[k]
    if a.grow: M = (cv2.dilate(M.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0) & d['baked']
    if not M.any(): continue
    im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    Ml = M[y:y + h, x:x + w]; al = im[:, :, 3] >= 128
    bgr = np.ascontiguousarray(im[:, :, :3]); hole = (~al | Ml).astype(np.uint8)  # 透明區不當來源
    fill = cv2.inpaint(bgr, hole, a.radius, cv2.INPAINT_TELEA)
    new = im.copy(); new[Ml, :3] = fill[Ml]
    cv2.imwrite(os.path.join(a.out, p['file']), new)
    dd = np.abs(new[:, :, :3].astype(int) - im[:, :, :3].astype(int)).max(2)
    rep[p['id']] = dict(px=int(Ml.sum()), changed=int((dd > 0).sum()), mean_d=round(float(dd[Ml].mean()), 1))
    print(p['id'], rep[p['id']])
json.dump(rep, open(os.path.join(a.out, 'bake_fix.json'), 'w'), indent=1)
