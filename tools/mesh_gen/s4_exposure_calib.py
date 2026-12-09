#!/usr/bin/env python3
"""chunk381 AC5x 校準:在曝光 H 區放合成方塊 → 正對照(方塊 = 原圖色 = 擬態)、負對照(方塊 = 以本件自身像素 TELEA 外推)。
python tools/mesh_gen/s4_exposure_calib.py <layers> <src.png> <work> <out_dir> --slots a,b [--n 6 --size 15 --seed 0]
產 <out_dir>/pos、<out_dir>/neg 兩份 layers + squares.json;之後用 s4_exposure_census.py --mask-dir 量 recall / 誤報。"""
import argparse, json, os, shutil, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s4_exposure_census as C

ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('src'); ap.add_argument('work'); ap.add_argument('out')
ap.add_argument('--slots', required=True); ap.add_argument('--n', type=int, default=6); ap.add_argument('--size', type=int, default=15)
ap.add_argument('--seed', type=int, default=0); a = ap.parse_args()
rng = np.random.default_rng(a.seed); man = json.load(open(os.path.join(a.layers, 'manifest.json')))
src = cv2.imread(a.src); srcL = C.lab(src)
for k in ('pos', 'neg'):
    if os.path.exists(os.path.join(a.out, k)): shutil.rmtree(os.path.join(a.out, k))
    shutil.copytree(a.layers, os.path.join(a.out, k))
sq = {}; tmp = os.path.join(a.out, 'tmp'); os.makedirs(tmp, exist_ok=True)
for sid in a.slots.split(','):
    p = next(q for q in man['parts'] if q['id'] == sid); im = cv2.imread(os.path.join(a.layers, p['file']), -1)
    x0, y0 = p['offset']; h, w = im.shape[:2]
    Cv = np.zeros((C.H0, C.W0, 4), np.uint8); Cv[y0:y0 + h, x0:x0 + w] = im
    front, cnt = C.exposure(a.layers, a.work, C_anims := ['Idle', 'Head_Tilt', 'Arm_Sway', 'Tail_Swish'], sid, tmp)
    al = Cv[:, :, 3] >= 128; hid = al & front; V = al & ~hid
    ref, ok = C.own_ref(C.lab(np.ascontiguousarray(Cv[:, :, :3])), V)
    diff = np.linalg.norm(srcL - ref, axis=2)
    r = a.size // 2; ex = (cnt * hid) > 0
    cand = ex & ok & (diff > 30)
    full = cv2.erode(cand.astype(np.uint8), np.ones((a.size, a.size), np.uint8)) > 0   # 方塊完全落在候選內
    ys, xs = np.nonzero(full); pick = []
    for i in rng.permutation(len(ys)):
        cy, cx = ys[i], xs[i]
        if all(abs(cy - py) > a.size * 2 or abs(cx - px) > a.size * 2 for py, px in pick): pick.append((int(cy), int(cx)))
        if len(pick) >= a.n: break
    sq[sid] = pick
    for k in ('pos', 'neg'):
        f = os.path.join(a.out, k, p['file']); L = cv2.imread(f, -1)
        msk = np.zeros((h, w), np.uint8)
        for cy, cx in pick: msk[cy - r - y0:cy + r + 1 - y0, cx - r - x0:cx + r + 1 - x0] = 255
        if k == 'pos': L[:, :, :3][msk > 0] = src[y0:y0 + h, x0:x0 + w][msk > 0]
        else: L[:, :, :3] = cv2.inpaint(np.ascontiguousarray(L[:, :, :3]), msk, 5, cv2.INPAINT_TELEA)
        cv2.imwrite(f, L)
json.dump(sq, open(os.path.join(a.out, 'squares.json'), 'w')); print(json.dumps({k: len(v) for k, v in sq.items()}))
