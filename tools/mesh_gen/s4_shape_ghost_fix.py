#!/usr/bin/env python3
"""chunk427 (i2d):AC5h 形狀幽靈修補 —— 把「貼內部 Γ 且與 Γ 平行」的曝光 H 剪影(E∩par)往 front 內外擴 k px,
新像素 RGB 以 TELEA 從本件 α 內延伸(只動 front = setup 被 α≥250 前件蓋住處 → setup 合成不變)。

python tools/mesh_gen/s4_shape_ghost_fix.py <layers_in> <layers_out> --mask-dir <bc> --parts a,b [--k 4] [--near 6]
  新 α 範圍 = front ∩ dilate(α, k) ∩ dilate(E∩par, near)(只在旗標邊附近擴,不全件膨脹)。
"""
import argparse, json, os, shutil, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4_ridge_ghost import canvas
from s4_shape_ghost import measure


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('lin'); ap.add_argument('lout'); ap.add_argument('--mask-dir', required=True)
    ap.add_argument('--parts', required=True); ap.add_argument('--k', type=int, default=4); ap.add_argument('--near', type=int, default=6)
    ap.add_argument('--dmax', type=float, default=6); ap.add_argument('--cos', type=float, default=0.95)
    ap.add_argument('--edil', type=int, default=1); ap.add_argument('--gi', type=int, default=2)
    a = ap.parse_args(); a.unweighted = False; a.interior = True
    if os.path.abspath(a.lin) != os.path.abspath(a.lout):
        shutil.rmtree(a.lout, ignore_errors=True); shutil.copytree(a.lin, a.lout)
    man = json.load(open(os.path.join(a.lin, 'manifest.json'))); P = {p['id']: p for p in man['parts']}; log = {}
    for pid in a.parts.split(','):
        p = P[pid]; mk = dict(np.load(os.path.join(a.mask_dir, f'{pid}.npz'))); C = canvas(a.lin, p); al = C[..., 3] >= 128
        r, E, par, *_ = measure(al, mk, a)
        seed = cv2.dilate((E & par).astype(np.uint8), np.ones((2 * a.near + 1,) * 2, np.uint8)) > 0
        grow = mk['front'] & seed & ~al & (cv2.dilate(al.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.k + 1,) * 2)) > 0)
        # 新像素必須在 layer 畫布內
        x, y = p['offset']; im = cv2.imread(os.path.join(a.lin, p['file']), -1); h, w = im.shape[:2]
        inb = np.zeros(al.shape, bool); inb[y:y + h, x:x + w] = True; grow &= inb
        rgb = np.ascontiguousarray(C[..., :3]); hole = (~al).astype(np.uint8)
        fill = cv2.inpaint(rgb, hole, 5, cv2.INPAINT_TELEA)
        C2 = C.copy(); C2[grow, :3] = fill[grow]; C2[grow, 3] = 255
        cv2.imwrite(os.path.join(a.lout, p['file']), C2[y:y + h, x:x + w])
        r2 = measure(C2[..., 3] >= 128, mk, a)[0]
        log[pid] = dict(grow=int(grow.sum()), before=r, after=r2); print(pid, 'grow', int(grow.sum()), 'E', r['E'], '->', r2['E'], 'test', r['test'], '->', r2['test'])
    json.dump(log, open(os.path.join(a.lout, 'shape_ghost_fix.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
