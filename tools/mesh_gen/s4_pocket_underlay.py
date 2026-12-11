#!/usr/bin/env python
"""chunk397 (a):動態口袋靜止底墊。
setup 渲染透明、但原圖有內容(L≥lmin)的口袋 R(例:袖|裙|腿 ~(215,452),128px),
加上四動畫任一幀透明且距 R ≤dist 的擴張帶 U → 底墊遮罩 M;
色:R 用原圖,U\\R 用 R 的 TELEA 外推(不取周邊件色,避免蓋件拷貝/幽靈)。
產物:新 layers 目錄(原件全拷)+ <NN>_<name>.png + manifest part;綁 bone 由 cfg underlay 指定(插在 below 之下 = 最底)。
用法:python s4_pocket_underlay.py <layers> <out_layers> --src <src.png> --setup <Idle/fr/f00.png> --frames <fr_dir>[,<fr_dir>...] --bbox x0,y0,x1,y1 [--name pocket_under] [--dist 30] [--lmin 13] [--dil 2]
"""
import argparse, json, os, shutil, glob
import cv2, numpy as np

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('out')
    ap.add_argument('--src', required=True); ap.add_argument('--setup', required=True)
    ap.add_argument('--frames', required=True); ap.add_argument('--bbox', required=True)
    ap.add_argument('--name', default='pocket_under'); ap.add_argument('--dist', type=float, default=30)
    ap.add_argument('--lmin', type=float, default=13); ap.add_argument('--dil', type=int, default=2)
    ap.add_argument('--min-seed', type=int, default=20); ap.add_argument('--mask-out')
    a = ap.parse_args()
    x0, y0, x1, y1 = map(int, a.bbox.split(','))
    src = cv2.imread(a.src)[..., :3]; H, W = src.shape[:2]
    L = cv2.cvtColor(src, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * (100.0 / 255.0)
    box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
    setup = cv2.imread(a.setup, -1)
    tr0 = (setup[..., 3] < 128) & box
    # 種子:setup 透明元件,元件內原圖 L 中位 ≥ lmin(件內真內容,非背景)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(tr0.astype(np.uint8), connectivity=8)
    R = np.zeros((H, W), bool); seeds = []
    for i in range(1, n):
        mk = lbl == i
        if st[i, 4] < a.min_seed: continue
        med = float(np.median(L[mk]))
        seeds.append({'bbox': [int(v) for v in st[i, :4]], 'px': int(st[i, 4]), 'srcL_med': round(med, 1), 'seed': med >= a.lmin})
        if med >= a.lmin: R |= mk
    U = np.zeros((H, W), bool); nfr = 0
    for d in a.frames.split(','):
        for f in sorted(glob.glob(os.path.join(d, 'f[0-9]*.png'))):
            im = cv2.imread(f, -1)
            if im is None or im.ndim != 3 or im.shape[2] != 4: continue
            U |= (im[..., 3] < 128) & box; nfr += 1
    dist = cv2.distanceTransform((~R).astype(np.uint8), cv2.DIST_L2, 5)
    # setup 透明且原圖暗(真背景)者不收
    bg = tr0 & ~R
    Uk = U & (dist <= a.dist) & ~bg
    # 只保留與 R 相連的元件
    n2, l2 = cv2.connectedComponents((Uk | R).astype(np.uint8), connectivity=8)
    keep = np.unique(l2[R]); keep = keep[keep > 0]
    M = np.isin(l2, keep)
    if a.dil > 0:
        M = cv2.dilate(M.astype(np.uint8), np.ones((2 * a.dil + 1,) * 2, np.uint8)).astype(bool) & box & ~bg
    # 色:R 原圖;其他 TELEA 只由 R 外推
    unk = (~R).astype(np.uint8) * 255
    sub = (slice(max(0, y0 - 8), min(H, y1 + 8)), slice(max(0, x0 - 8), min(W, x1 + 8)))
    col = src.copy()
    if R.any():
        col[sub] = cv2.inpaint(np.ascontiguousarray(src[sub]), np.ascontiguousarray(unk[sub]), 6, cv2.INPAINT_TELEA)
    ys, xs = np.nonzero(M)
    oy, ox = int(ys.min()), int(xs.min()); hh, ww = int(ys.max()) - oy + 1, int(xs.max()) - ox + 1
    out = np.zeros((hh, ww, 4), np.uint8)
    out[..., :3] = col[oy:oy + hh, ox:ox + ww]; out[..., 3] = M[oy:oy + hh, ox:ox + ww] * 255
    # 寫 layers
    if os.path.abspath(a.out) != os.path.abspath(a.layers):
        if os.path.exists(a.out): shutil.rmtree(a.out)
        shutil.copytree(a.layers, a.out)
    man = json.load(open(os.path.join(a.out, 'manifest.json')))
    man['parts'] = [p for p in man['parts'] if p['id'] != a.name]
    nn = max(int(p['file'].split('_')[0]) for p in man['parts'] if p['file'][:2].isdigit()) + 1
    fn = '%02d_%s.png' % (nn, a.name); cv2.imwrite(os.path.join(a.out, fn), out)
    rep = {'name': a.name, 'seeds': seeds, 'R_px': int(R.sum()), 'U_px': int(U.sum()), 'frames': nfr,
           'M_px': int(M.sum()), 'offset': [ox, oy], 'size': [ww, hh], 'args': vars(a)}
    man['parts'].append({'name': a.name, 'id': a.name, 'z': 0, 'opacity': 255, 'offset': [ox, oy], 'size': [ww, hh], 'file': fn,
                         'notes': 's4_pocket_underlay(chunk397):動態口袋靜止底墊 R=%d M=%d bbox=%s' % (rep['R_px'], rep['M_px'], a.bbox)})
    json.dump(man, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(rep, open(os.path.join(a.out, a.name + '_report.json'), 'w'), ensure_ascii=False, indent=1)
    if a.mask_out:
        vis = src.copy(); vis[M & ~R] = (vis[M & ~R] * 0.4 + np.array([255, 0, 255]) * 0.6).astype(np.uint8)
        vis[R] = (vis[R] * 0.4 + np.array([0, 255, 255]) * 0.6).astype(np.uint8)
        cv2.imwrite(a.mask_out, cv2.resize(vis[y0:y1, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
    print(json.dumps({k: rep[k] for k in ('R_px', 'U_px', 'M_px', 'frames', 'offset', 'size', 'seeds')}, ensure_ascii=False))

if __name__ == '__main__':
    main()
