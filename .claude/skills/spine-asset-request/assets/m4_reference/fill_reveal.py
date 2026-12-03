"""補墊區在動畫中實際露出多少:把每層補墊塗成專屬色 → 建 spine → 渲染 → 逐幀數顏色。
python scripts/fill_reveal.py prep <layers> <labels.png> <seeds.json> <src.png> <out_layers>
python scripts/fill_reveal.py count <frames_dir> <out_dir>
"""
import sys, os, json, glob, shutil
import cv2, numpy as np

COL = {'head': (255, 0, 255), 'shell': (0, 255, 255), 'under': (0, 128, 255), 'L1': (255, 0, 0), 'L2': (0, 255, 0), 'L3': (0, 0, 255),
       'R1': (255, 255, 0), 'R2': (128, 0, 255), 'R3': (255, 128, 0)}   # BGR

if sys.argv[1] == 'prep':
    L, lab_p, seeds_p, src_p, out = sys.argv[2:7]
    os.makedirs(out, exist_ok=True)
    src = cv2.imread(src_p, -1); lab = cv2.imread(lab_p, -1)
    names = ['bg'] + [p['id'] for p in json.load(open(seeds_p, encoding='utf-8'))['parts']]
    man = json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8'))
    for p in man['parts']:
        im = cv2.imread(os.path.join(L, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
        if p['id'] in COL:
            own = (lab[y:y + h, x:x + w] == names.index(p['id'])) if p['id'] in names else np.zeros((h, w), bool)
            fill = (im[:, :, 3] > 0) & ~own
            im = im.copy(); im[fill, :3] = COL[p['id']]
        cv2.imwrite(os.path.join(out, p['file']), im)
    shutil.copy(os.path.join(L, 'manifest.json'), out)
    print('ok')
else:
    d, out = sys.argv[2:4]
    os.makedirs(out, exist_ok=True)
    fr = sorted(glob.glob(os.path.join(d, 'f*.png')))
    res = {k: [] for k in COL}
    peak = {}
    for i, f in enumerate(fr):
        im = cv2.imread(f, -1); vis = im[:, :, 3] > 128
        for k, c in COL.items():
            m = vis & (np.abs(im[:, :, :3].astype(int) - c).sum(2) < 40)
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
            res[k].append(int(m.sum()))
            if not k in peak or m.sum() > peak[k][0]: peak[k] = (int(m.sum()), i)
    json.dump(res, open(os.path.join(out, 'reveal.json'), 'w'), indent=0)
    print(json.dumps({k: {'max_px': max(v), 'frame': peak[k][1], 'frames_visible': sum(1 for x in v if x > 20)} for k, v in res.items()}))
    # 露出最多的 4 幀拼圖
    tot = [sum(res[k][i] for k in res) for i in range(len(fr))]
    idx = sorted(range(len(fr)), key=lambda i: -tot[i])[:4]
    tiles = []
    for i in sorted(idx):
        im = cv2.imread(fr[i], -1).astype(np.float32); a = im[:, :, 3:] / 255
        o = (im[:, :, :3] * a + np.array([122, 120, 96]) * (1 - a)).astype(np.uint8)
        o = o[50:720, 40:740]
        cv2.putText(o, f'f{i:02d}', (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        tiles.append(o)
    cv2.imwrite(os.path.join(out, 'reveal_sheet.png'), np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:4])]))
