#!/usr/bin/env python3
"""chunk413:清 α / 改歸屬後的「破洞」分類 —— s4_hole_restore 的洞若全落在被移走島的渲染足跡(+grow px)內,
= 碎屑原本懸浮在背景口袋上被移除(修好),不是破洞。足跡由 tag 渲染(s4_island_recolor tag,島 RGB 換座標碼)與 base 渲染的 slot 圖差得到。
python tools/mesh_gen/s4_debris_hole_check.py <ref_q> <new_q> <tag_q> --slot hair_main [--grow 1] [--thr 16]
輸出每動畫 (holes px·幀, 島足跡外 px·幀);足跡外須 = 0。"""
import argparse, glob, json, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('rq'); ap.add_argument('nq'); ap.add_argument('tq'); ap.add_argument('--slot', default='hair_main')
ap.add_argument('--grow', type=int, default=1); ap.add_argument('--thr', type=int, default=16); a = ap.parse_args(); out = {}
for A in sorted(os.listdir(a.rq)):
    fs = sorted(glob.glob(os.path.join(a.rq, A, 'fr', 'f[0-9]*.png')))
    if not fs: continue
    h = e = 0
    for f in fs:
        k = os.path.basename(f)[:-4]; r = cv2.imread(f, -1); n = cv2.imread(os.path.join(a.nq, A, 'fr', k + '.png'), -1)
        H = (r[..., 3].astype(int) - n[..., 3].astype(int)) > a.thr
        s = cv2.imread(os.path.join(a.tq, A, 'fr', 'slots', f'{k}_{a.slot}.png'), -1); s0 = cv2.imread(os.path.join(a.rq, A, 'fr', 'slots', f'{k}_{a.slot}.png'), -1)
        isl = (np.abs(s[..., :3].astype(int) - s0[..., :3].astype(int)).max(2) > 8) & (s[..., 3] > 0)
        if a.grow: isl = cv2.dilate(isl.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0
        h += int(H.sum()); e += int((H & ~isl).sum())
    out[A] = {'holes': h, 'outside_island': e}
print(json.dumps(out))
