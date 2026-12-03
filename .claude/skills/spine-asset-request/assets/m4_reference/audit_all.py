"""每一段部件交界都出放大圖,拼成總表供逐段目視。python scripts/audit_all.py <src.png> <labels.png> <seeds.json> <out_dir>"""
import sys, os, json
import cv2, numpy as np
src_p, lab_p, seeds_p, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
rgba = cv2.imread(src_p, cv2.IMREAD_UNCHANGED); H, W = rgba.shape[:2]; al = rgba[:, :, 3]
bgr = (rgba[:, :, :3].astype(np.float32) * (al[..., None] / 255.) + 255 * (1 - al[..., None] / 255.)).astype(np.uint8)
lab = cv2.imread(lab_p, cv2.IMREAD_UNCHANGED).astype(np.int32)
names = ['bg'] + [p['id'] for p in json.load(open(seeds_p, encoding='utf-8'))['parts']]
segs = []
for a in range(1, len(names)):
    for b in range(a + 1, len(names)):
        bd = (cv2.dilate((lab == a).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (lab == b) & (al > 100)
        if bd.sum() < 15: continue
        n, cc, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(bd.astype(np.uint8), np.ones((9, 9), np.uint8)))
        for j in range(1, n):
            seg = bd & (cc == j)
            if seg.sum() < 15: continue
            x, y, w, h, _ = st[j]
            # 長交界切成 ≤140px 的小段
            for sx in range(x, x + w, 140):
                for sy in range(y, y + h, 140):
                    sub = seg[sy:sy + 140, sx:sx + 140]
                    if sub.sum() < 10: continue
                    ys, xs = np.nonzero(sub)
                    segs.append((names[a], names[b], int(sx + xs.mean()), int(sy + ys.mean()), int(sub.sum())))
T = 150; S = 2
tiles = []
for i, (a, b, cx, cy, L) in enumerate(segs):
    x0, y0 = max(0, cx - T // 2), max(0, cy - T // 2); x1, y1 = min(W, x0 + T), min(H, y0 + T); x0, y0 = x1 - T, y1 - T
    c = bgr[y0:y1, x0:x1].copy(); l = lab[y0:y1, x0:x1]
    ia, ib = names.index(a), names.index(b)
    t = c.copy()
    t[l == ia] = (0.45 * np.array([0, 160, 255]) + 0.55 * c[l == ia]).astype(np.uint8)
    t[l == ib] = (0.45 * np.array([255, 80, 200]) + 0.55 * c[l == ib]).astype(np.uint8)
    e = (cv2.morphologyEx(l.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0) & (al[y0:y1, x0:x1] > 0)
    c2 = c.copy(); c2[e] = (0, 0, 255)
    row = np.hstack([cv2.resize(c2, None, fx=S, fy=S, interpolation=cv2.INTER_NEAREST), cv2.resize(t, None, fx=S, fy=S, interpolation=cv2.INTER_NEAREST)])
    lbl = f'{i:02d} {a}(orange)/{b}(pink) @{cx},{cy}'
    cv2.rectangle(row, (0, 0), (row.shape[1], 24), (0, 0, 0), -1)
    cv2.putText(row, lbl, (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    tiles.append(np.pad(row, ((0, 4), (0, 4), (0, 0)), constant_values=255))
per = 6
for s in range(0, len(tiles), per):
    grp = tiles[s:s + per]
    while len(grp) % 2: grp.append(np.full_like(tiles[0], 255))
    sheet = np.vstack([np.hstack(grp[k:k + 2]) for k in range(0, len(grp), 2)])
    cv2.imwrite(os.path.join(out, f'sheet_{s // per:02d}.png'), sheet)
json.dump(segs, open(os.path.join(out, 'segments.json'), 'w'), indent=0)
print(len(segs), 'segments ->', (len(tiles) + per - 1) // per, 'sheets')
