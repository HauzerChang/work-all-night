#!/usr/bin/env python3
"""chunk379:修「上層件的隱藏補料蓋住下層件可見內容」(AC1b 錯色塊的成因)。

用法: python tools/mesh_gen/s4_wrong_top_fix.py <layers_in> <fr_dir> <layers_out> [--src ...] [--margin 15]
        [--thr 40] [--min-area 40] [--grow 2] [--only head,leg_left] [--skip ...] [--mask-out m.png] [--keep-edge 0]
  fr_dir = PER_SLOT setup 渲染(setup.png + slots/setup_<slot>.png + ../spine/jiuwei.json)。
對 s4_setup_blob 找到的每個錯色塊(膨脹 grow px):逐像素取最上層可見件 P(draw order 最後、α≥128)與
其下 α≥250 的件 Q;若 min_Q d(src,Q) < d(src,P) − margin(Q 比 P 更像原圖)→ 在 P 的 layer 把該像素 α 清 0
(露出 Q)。只改 manifest 內的件(rest_* 不改)。setup pose 下 layer 與畫布 1:1(offset 平移)。
"""
import argparse, json, os, shutil, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from s4_setup_blob import blobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('fr'); ap.add_argument('out')
    ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
    ap.add_argument('--margin', type=int, default=15)
    ap.add_argument('--thr', type=int, default=40)
    ap.add_argument('--min-area', type=int, default=40)
    ap.add_argument('--grow', type=int, default=2)
    ap.add_argument('--tie', type=int, default=8)
    ap.add_argument('--only', default='')
    ap.add_argument('--skip', default='')
    ap.add_argument('--mask-out')
    a = ap.parse_args()
    only = set(filter(None, a.only.split(','))); skip = set(filter(None, a.skip.split(',')))
    src = cv2.imread(a.src).astype(np.int16)
    st = cv2.imread(os.path.join(a.fr, 'setup.png'), -1)
    order = [s['name'] for s in json.load(open(os.path.join(a.fr, '..', 'spine', 'jiuwei.json')))['slots']]
    H, W = st.shape[:2]
    sl = {}
    for s in order:
        f = os.path.join(a.fr, 'slots', f'setup_{s}.png')
        if os.path.exists(f):
            sl[s] = cv2.imread(f, -1)
    bl, _ = blobs(src.astype(np.uint8), st[:, :, :3], st[:, :, 3], a.thr, a.min_area)
    region = np.zeros((H, W), np.uint8)
    for b in bl:
        region[b['_sel']] = 1
    region = cv2.dilate(region, np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0
    # per-pixel top slot & best lower match
    top = np.full((H, W), -1, np.int16)
    for i, s in enumerate(order):
        if s in sl:
            top[sl[s][:, :, 3] >= 128] = i
    dist = {s: np.abs(src - sl[s][:, :, :3].astype(np.int16)).max(2) for s in sl}
    erase = {}
    ys, xs = np.where(region & (top >= 0))
    nq = 0
    for y, x in zip(ys, xs):
        ti = top[y, x]
        # chunk379 r2:多層 —— Q = 與原圖最近(容差 tie)的最上層不透明件;Q 之上所有 α>0 且比 Q 差 margin 的件都清
        cand = [(dist[order[j]][y, x], j) for j in range(ti + 1) if order[j] in sl and sl[order[j]][y, x, 3] >= 250]
        if not cand:
            continue
        dmin = min(c[0] for c in cand)
        qj = max(j for d, j in cand if d <= dmin + a.tie)
        if qj >= ti or dist[order[ti]][y, x] < dmin + a.margin:
            continue
        nq += 1
        for j in range(qj + 1, ti + 1):
            P = order[j]
            if P not in sl or sl[P][y, x, 3] == 0 or (only and P not in only) or P in skip:
                continue
            if dist[P][y, x] >= dmin + a.margin or sl[P][y, x, 3] < 250:
                erase.setdefault(P, np.zeros((H, W), np.uint8))[y, x] = 1
    if os.path.exists(a.out):
        shutil.rmtree(a.out)
    shutil.copytree(a.layers, a.out)
    man = json.load(open(os.path.join(a.out, 'manifest.json')))
    parts = {p['id']: p for p in man['parts']}
    rep = {}
    allm = np.zeros((H, W), np.uint8)
    for P, m in erase.items():
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        if P not in parts:
            rep[P] = {'skipped': 'not in manifest', 'px': int(m.sum())}; continue
        p = parts[P]; f = os.path.join(a.out, p['file']); im = cv2.imread(f, -1); ox, oy = p['offset']
        h, w = im.shape[:2]
        sub = m[oy:oy + h, ox:ox + w].astype(bool)
        before = int((im[:, :, 3][sub] > 0).sum())
        im[:, :, 3][sub] = 0
        cv2.imwrite(f, im)
        allm[m > 0] = 255
        rep[P] = {'erased_px': before}
    man.setdefault('notes_chunk379', []).append({'wrong_top_fix': rep, 'args': vars(a)})
    json.dump(man, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(rep, open(os.path.join(a.out, 'wrong_top_report.json'), 'w'), indent=1)
    if a.mask_out:
        cv2.imwrite(a.mask_out, allm)
    print(json.dumps({'blobs': len(bl), 'erase': rep}))


if __name__ == '__main__':
    main()
