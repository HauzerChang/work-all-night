"""M4 部件分割:種子筆劃 + watershed(邊界貼齊部件間暗線)。
python scripts/segment.py <src.png> <seeds.json> <out_dir>
輸出 labels.png(每像素部件編號,0=背景)、overlay.png(色塊疊圖)、boundary.png(邊界線疊原圖)
"""
import sys, json, os
import cv2, numpy as np

src, seeds_p, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
rgba = cv2.imread(src, cv2.IMREAD_UNCHANGED)
H, W = rgba.shape[:2]
al = rgba[:, :, 3]
# 白底合成後輕微平滑,讓 watershed 跟著明暗邊界走
bgr = (rgba[:, :, :3].astype(np.float32) * (al[..., None] / 255.) + 255 * (1 - al[..., None] / 255.)).astype(np.uint8)
img = cv2.GaussianBlur(bgr, (3, 3), 0.8)
S = json.load(open(seeds_p, encoding='utf-8'))
parts = S['parts']
markers = np.zeros((H, W), np.int32)
BG = len(parts) + 1
markers[al < 8] = BG
for i, p in enumerate(parts, 1):
    m = np.zeros((H, W), np.uint8)
    for ln in p['lines']:
        pts = np.array(ln, np.int32)
        if len(pts) == 1:
            cv2.circle(m, tuple(pts[0]), p['width'] // 2, 1, -1)
        else:
            cv2.polylines(m, [pts], False, 1, p['width'])
    markers[(m > 0) & (al >= 8)] = i
cv2.watershed(img, markers)
lab = markers.copy()
lab[lab == BG] = 0
# 分水線(-1)指派給鄰近最多的部件
b = lab == -1
lab[b] = 0
for _ in range(3):
    if not b.any():
        break
    d = cv2.dilate(lab.astype(np.uint8), np.ones((3, 3), np.uint8))
    lab[b] = d[b]
    b = (lab == 0) & (al >= 8)
lab[al < 1] = 0
# 強制歸屬:watershed 沿高光邊切錯時,用多邊形把像素從指定部件改給目標部件
ids = {p['id']: i for i, p in enumerate(parts, 1)}
for fz in S.get('force', []):
    pm = np.zeros((H, W), np.uint8)
    cv2.fillPoly(pm, [np.array(fz['poly'], np.int32)], 1)
    src_ok = np.isin(lab, [ids[x] for x in fz['from']])
    lab[(pm > 0) & src_ok & (al >= 1)] = ids[fz['id']]
cv2.imwrite(os.path.join(out, 'labels.png'), lab.astype(np.uint8))
# 疊色
rng = np.random.default_rng(7)
cols = {i: tuple(int(c) for c in rng.integers(40, 255, 3)) for i in range(1, len(parts) + 1)}
ov = bgr.copy()
for i, c in cols.items():
    ov[lab == i] = (0.45 * np.array(c) + 0.55 * bgr[lab == i]).astype(np.uint8)
edge = cv2.morphologyEx(lab.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
ov[edge & (al > 0)] = (0, 0, 255)
for i, p in enumerate(parts, 1):
    ys, xs = np.nonzero(lab == i)
    if len(xs):
        cv2.putText(ov, p['id'], (int(np.median(xs)) - 20, int(np.median(ys))), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
        cv2.putText(ov, p['id'], (int(np.median(xs)) - 20, int(np.median(ys))), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
cv2.imwrite(os.path.join(out, 'overlay.png'), ov)
bd = bgr.copy(); bd[edge & (al > 0)] = (0, 0, 255)
cv2.imwrite(os.path.join(out, 'boundary.png'), bd)
print({p['id']: int((lab == i).sum()) for i, p in enumerate(parts, 1)})
