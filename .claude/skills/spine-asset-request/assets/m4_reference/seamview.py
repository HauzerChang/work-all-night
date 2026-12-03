# 指定幀的接縫位置放大:python scripts/seamview.py <frames_dir> <out.png> idx...
import sys, glob, os, cv2, numpy as np
d, out = sys.argv[1], sys.argv[2]; idx = [int(x) for x in sys.argv[3:]]
su = cv2.imread(os.path.join(d, 'setup.png'), -1); sa = su[:, :, 3] >= 128
inner = cv2.erode(sa.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
tiles = []
for i in idx:
    f = cv2.imread(os.path.join(d, f'f{i:02d}.png'), -1)
    fa = (f[:, :, 3] >= 128).astype(np.uint8)
    closed = cv2.morphologyEx(fa, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    hm = inner & closed & (fa == 0)
    nat = np.zeros_like(hm)
    for q in glob.glob(os.path.join(d, 'slots', f'f{i:02d}_*.png')):
        qa = (cv2.imread(q, -1)[:, :, 3] >= 128).astype(np.uint8)
        nat |= (cv2.morphologyEx(qa, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0) & (qa == 0)
    sm = hm & ~nat
    core = np.zeros_like(hm)
    for nm in ('shell', 'head', 'under'):   # 鰲牙/腳都是獨立肢體:彼此分開不算裂縫;與頭的連接處仍在頭的外擴範圍內
        q = os.path.join(d, 'slots', f'f{i:02d}_{nm}.png')
        if os.path.exists(q): core |= cv2.imread(q, -1)[:, :, 3] >= 128
    sm &= cv2.dilate(core.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    al = f[:, :, 3:] / 255.; o = (f[:, :, :3] * al + np.array([200, 120, 240]) * (1 - al)).astype(np.uint8)
    ys, xs = np.nonzero(sm)
    o[cv2.dilate(sm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = (0, 255, 255)
    if len(xs):
        cx, cy = int(np.median(xs)), int(np.median(ys))
        x0, y0 = max(0, cx - 130), max(0, cy - 90)
        crop = o[y0:y0 + 180, x0:x0 + 260]
        crop = cv2.resize(crop, (crop.shape[1] * 2, crop.shape[0] * 2), interpolation=cv2.INTER_NEAREST)
        cv2.putText(crop, f'f{i} ({cx},{cy})', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        tiles.append(crop)
h = max(t.shape[0] for t in tiles)
cv2.imwrite(out, np.hstack([np.pad(t, ((0, h - t.shape[0]), (0, 4), (0, 0))) for t in tiles]))
