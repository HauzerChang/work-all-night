"""切件邊界盤點:找出可能的歸屬錯誤。
python scripts/audit_seg.py <src.png> <labels.png> <seeds.json> <out_dir>
檢查兩件事:
 1. 碎塊:每個部件除了最大連通塊以外的小塊(>=15px) —— 常是被分錯的像素
 2. 弱邊界:兩部件交界處,若附近沒有明顯的暗線或強邊(原圖本來的部件分界都有描邊/陰影),
    代表切線可能切在同一個部件的平面上(例:R1 圓柱被沿高光切開)
輸出 report.json、每個可疑處的放大圖(原圖 | 部件上色 | 交界標示)、總覽圖
"""
import sys, os, json
import cv2, numpy as np

src_p, lab_p, seeds_p, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
rgba = cv2.imread(src_p, cv2.IMREAD_UNCHANGED)
H, W = rgba.shape[:2]
al = rgba[:, :, 3]
bgr = (rgba[:, :, :3].astype(np.float32) * (al[..., None] / 255.) + 255 * (1 - al[..., None] / 255.)).astype(np.uint8)
lab = cv2.imread(lab_p, cv2.IMREAD_UNCHANGED).astype(np.int32)
names = ['bg'] + [p['id'] for p in json.load(open(seeds_p, encoding='utf-8'))['parts']]
rng = np.random.default_rng(11)
COL = {i: tuple(int(c) for c in rng.integers(40, 255, 3)) for i in range(1, len(names))}

gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
grad = np.hypot(gx, gy)
# 暗線:比周圍 7px 平均暗 18 以上
dark_line = (cv2.blur(gray, (7, 7)) - gray) > 18
support = (cv2.dilate(((grad > 90) | dark_line).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)


def tile(x0, y0, x1, y1, scale=3, mark=None):
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    c = bgr[y0:y1, x0:x1].copy(); l = lab[y0:y1, x0:x1]
    t = c.copy()
    for k, col in COL.items():
        m = l == k
        t[m] = (0.5 * np.array(col) + 0.5 * c[m]).astype(np.uint8)
    e = cv2.morphologyEx(l.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    e &= al[y0:y1, x0:x1] > 0
    t2 = c.copy(); t2[e] = (0, 0, 255)
    if mark is not None:
        mm = mark[y0:y1, x0:x1]; t2[mm] = (0, 255, 255)
    big = lambda x: cv2.resize(x, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    row = np.hstack([big(c), big(t), big(t2)])
    return row


rep = {'fragments': [], 'weak_boundaries': []}
# 1. 碎塊
for k in range(1, len(names)):
    m = (lab == k).astype(np.uint8)
    n, cc, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n <= 2: continue
    main = 1 + int(np.argmax(st[1:, 4]))
    for j in range(1, n):
        if j == main or st[j, 4] < 15: continue
        x, y, w, h, a = st[j]
        nb = cv2.dilate((cc == j).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        others = np.unique(lab[nb & (cc != j)]); others = [names[o] for o in others if o not in (0, k)]
        rep['fragments'].append({'part': names[k], 'px': int(a), 'bbox': [int(x), int(y), int(x + w), int(y + h)], 'touches': others})
# 2. 弱邊界:相鄰兩部件的交界像素,沿交界分段(連通塊)統計有支撐的比例
for a in range(1, len(names)):
    for b in range(a + 1, len(names)):
        ma = (lab == a).astype(np.uint8); mb = (lab == b).astype(np.uint8)
        bd = (cv2.dilate(ma, np.ones((3, 3), np.uint8)) > 0) & (mb > 0) & (al > 200)
        if bd.sum() < 20: continue
        n, cc, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(bd.astype(np.uint8), np.ones((5, 5), np.uint8)))
        for j in range(1, n):
            seg = bd & (cc == j)
            L = int(seg.sum())
            if L < 25: continue
            sup = float(support[seg].mean())
            if sup < 0.75:
                x, y, w, h, _ = st[j]
                rep['weak_boundaries'].append({'pair': [names[a], names[b]], 'len': L, 'support': round(sup, 2),
                                               'bbox': [int(x), int(y), int(x + w), int(y + h)], '_mask': seg})
rep['weak_boundaries'].sort(key=lambda r: (r['support'], -r['len']))
# 3. 圖層碎片(12/03 加):切件＋補墊後,任何不連在本體上的小塊(補墊碎片會在前件移開時浮在空中)
layers_dir = os.path.join(os.path.dirname(os.path.abspath(lab_p)), '..', '..', 'layers')
man_p = os.path.join(layers_dir, 'manifest.json')
rep['layer_islands'] = {}
if os.path.exists(man_p):
    for p in json.load(open(man_p, encoding='utf-8'))['parts']:
        im = cv2.imread(os.path.join(layers_dir, p['file']), cv2.IMREAD_UNCHANGED)
        a = (im[:, :, 3] > 40).astype(np.uint8)
        n, cc, st, cen = cv2.connectedComponentsWithStats(a, connectivity=4)
        if n <= 2: continue
        main = 1 + int(np.argmax(st[1:, 4]))
        isl = [(int(st[k, 4]), [int(cen[k][0] + p['offset'][0]), int(cen[k][1] + p['offset'][1])]) for k in range(1, n) if k != main and st[k, 4] >= 5]
        if isl: rep['layer_islands'][p['id']] = isl
# 圖
items = [('frag', f) for f in rep['fragments']] + [('weak', w) for w in rep['weak_boundaries']]
for idx, (kind, it) in enumerate(items):
    x0, y0, x1, y1 = it['bbox']; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    hw, hh = max(60, (x1 - x0) // 2 + 30), max(45, (y1 - y0) // 2 + 30)
    mark = it.get('_mask')
    if kind == 'frag':
        mark = np.zeros((H, W), bool); mark[y0:y1, x0:x1] = lab[y0:y1, x0:x1] == names.index(it['part'])
    img = tile(cx - hw, cy - hh, cx + hw, cy + hh, scale=2 if max(hw, hh) > 120 else 3, mark=mark)
    label = f"{idx:02d} {kind} " + (it['part'] if kind == 'frag' else '/'.join(it['pair']) + f" sup={it['support']}")
    cv2.putText(img, label, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 3)
    cv2.putText(img, label, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.imwrite(os.path.join(out, f'{idx:02d}_{kind}.png'), img)
    it['img'] = f'{idx:02d}_{kind}.png'
for w in rep['weak_boundaries']: w.pop('_mask', None)
# 總覽:所有交界,支撐弱的段落標黃
allb = cv2.morphologyEx(lab.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
allb &= al > 0
ov = bgr.copy(); ov[allb] = (0, 0, 255); ov[allb & ~support & (al > 200)] = (0, 255, 255)
for k in range(1, len(names)):
    ys, xs = np.nonzero(lab == k)
    if len(xs):
        p = (int(np.median(xs)) - 20, int(np.median(ys)))
        cv2.putText(ov, names[k], p, cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 4); cv2.putText(ov, names[k], p, cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
cv2.imwrite(os.path.join(out, 'overview.png'), ov)
json.dump(rep, open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'fragments': [(f['part'], f['px'], f['bbox'], f['touches']) for f in rep['fragments']],
                  'weak': [(w['pair'], w['len'], w['support'], w['bbox']) for w in rep['weak_boundaries']],
                  'layer_islands': rep['layer_islands']}, ensure_ascii=False))
