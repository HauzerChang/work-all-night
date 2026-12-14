#!/usr/bin/env python3
"""chunk413 (i7c):件外緣「亮色 matte 暈邊」去污(改色不改 α)。
切圖時件邊緣像素 = 本件色與原圖背後件(例:hair_main 底緣 ← tails 粉白毛)的混色 → 動畫中件移到別的底上時浮成 1px 亮/灰輪廓線。
python tools/mesh_gen/s4_fringe_decontam.py <layers> <out> --part hair_main [--bbox x,y,w,h 畫布] [--dl 25] [--win 7] [--band 1] [--json R]
  緣 = α>0 且距 α 外 ≤band px(distance transform);內 = 距外 ≥band+1;
  對每個緣像素:窗 win×win 內「內」像素 Lab 中位 m;若 L(緣) − L(m) > dl(8-bit Lab L)→ 換成 m 的 RGB(α 不動)。
  只動 L 偏亮者(暗邊/天然描線不動)。"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('out'); ap.add_argument('--part', default='hair_main')
ap.add_argument('--bbox'); ap.add_argument('--dl', type=float, default=25); ap.add_argument('--mode', default='median', help='median | clampL(只把 L 降到內側中位 L,保 ab)'); ap.add_argument('--win', type=int, default=7)
ap.add_argument('--band', type=int, default=1); ap.add_argument('--inner-max', type=float, default=99, help='內像素只取距外 ≤ 此值(貼近邊的內側色)'); ap.add_argument('--json'); ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
M = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in M['parts'] if p['id'] == a.part)
ox, oy = P['offset']; f = os.path.join(a.layers, P['file']); im = cv2.imread(f, -1); h, w = im.shape[:2]
al = (im[:, :, 3] > 0).astype(np.uint8)
dt = cv2.distanceTransform(np.pad(al, 1), cv2.DIST_L2, 3)[1:-1, 1:-1]
edge = (al > 0) & (dt <= a.band + 0.01); inner = (dt >= a.band + 1) & (dt <= a.inner_max)
if a.bbox:
    bx, by, bw, bh = map(int, a.bbox.split(',')); bb = np.zeros((h, w), bool)
    bb[max(by - oy, 0):max(by - oy + bh, 0), max(bx - ox, 0):max(bx - ox + bw, 0)] = True; edge &= bb
lab = cv2.cvtColor(im[:, :, :3], cv2.COLOR_BGR2LAB).astype(np.float32); r = a.win // 2
ys, xs = np.nonzero(edge); out = im.copy(); ch = []
for y, x in zip(ys, xs):
    y0, y1, x0, x1 = max(y - r, 0), y + r + 1, max(x - r, 0), x + r + 1
    m = inner[y0:y1, x0:x1]
    if m.sum() < 3: continue
    ml = np.median(lab[y0:y1, x0:x1][m], 0)
    if lab[y, x, 0] - ml[0] > a.dl:
        t = ml.copy() if a.mode == 'median' else np.array([ml[0], lab[y, x, 1], lab[y, x, 2]], np.float32)
        c = cv2.cvtColor(np.clip(t, 0, 255).reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_LAB2BGR)[0, 0]
        out[y, x, :3] = c; ch.append((int(x + ox), int(y + oy), float(lab[y, x, 0] - ml[0])))
print(a.part, 'edge px', int(edge.sum()), 'decontam', len(ch))
if not a.dry:
    if os.path.abspath(a.out) != os.path.abspath(a.layers): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
    cv2.imwrite(os.path.join(a.out, P['file']), out)
if a.json: json.dump({'part': a.part, 'edge': int(edge.sum()), 'changed': ch}, open(a.json, 'w'))
