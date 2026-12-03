# 縫元件 → 位置(原圖座標)+ 周圍是哪些 slot(S4 s4_rig_hole_probe 同法;基準剪影跟著 body 變換)
# python scripts/hole_probe.py <frames_dir> idx... [--crop out.png]
import sys, glob, os, json, cv2, numpy as np
args = sys.argv[1:]; crop_out = None
if '--crop' in args:
    k = args.index('--crop'); crop_out = args[k + 1]; args = args[:k] + args[k + 2:]
d = args[0]; frames = [int(x) for x in args[1:]]
M = json.load(open(os.path.join(d, 'measure.json'))); rs = M['rs']; HALF = 786
su = cv2.imread(os.path.join(d, 'setup.png'), -1); sa = su[:, :, 3] >= 128; H, W = sa.shape
tiles = []
for i in frames:
    b0, bt = M['frames'][0]['bones']['body'], M['frames'][i]['bones']['body']
    A0 = np.array([[b0[4], b0[5]], [b0[6], b0[7]]]); At = np.array([[bt[4], bt[5]], [bt[6], bt[7]]])
    L = At @ np.linalg.inv(A0); tw = np.array([bt[0], bt[1]]) - L @ np.array([b0[0], b0[1]])
    S_ = np.diag([1 / rs, -1 / rs]); o_ = np.array([-HALF, HALF])
    Lp = np.linalg.inv(S_) @ L @ S_; tp = np.linalg.inv(S_) @ (L @ o_ + tw - o_)
    sa_t = cv2.warpAffine(sa.astype(np.uint8), np.hstack([Lp, tp[:, None]]).astype(np.float32), (W, H), flags=cv2.INTER_NEAREST)
    inner = cv2.erode(sa_t, np.ones((7, 7), np.uint8)) > 0
    f = cv2.imread(os.path.join(d, f'f{i:02d}.png'), -1); fa = (f[:, :, 3] >= 128).astype(np.uint8)
    closed = cv2.morphologyEx(fa, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    hm = inner & closed & (fa == 0)
    sl = {}; nat = np.zeros_like(hm)
    for q in glob.glob(os.path.join(d, 'slots', f'f{i:02d}_*.png')):
        nm = os.path.basename(q)[4:-4]; qa = (cv2.imread(q, -1)[:, :, 3] >= 128).astype(np.uint8); sl[nm] = qa > 0
        nat |= (cv2.morphologyEx(qa, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0) & (qa == 0)
    core = np.zeros_like(hm)
    for nm in ('shell', 'head', 'under'):
        core |= sl.get(nm, np.zeros_like(hm))
    sm = hm & ~nat & (cv2.dilate(core.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0)
    dep = cv2.distanceTransform(closed.astype(np.uint8), cv2.DIST_L2, 3)
    n, lab, st, cen = cv2.connectedComponentsWithStats(sm.astype(np.uint8))
    out = []
    for k in range(1, n):
        if dep[lab == k].max() <= 5.0: continue
        ring = (cv2.dilate((lab == k).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
        nb = sorted(nm for nm, m in sl.items() if (m & ring).any())
        cx, cy = cen[k]
        out.append((int(st[k, 4]), [round(cx / rs - HALF + 554), round(cy / rs - HALF + 488)], nb, (int(cx), int(cy))))
    out.sort(key=lambda x: -x[0])
    print(f'f{i}', [o[:3] for o in out[:5]])
    if crop_out and out:
        cx, cy = out[0][3]
        al = f[:, :, 3:] / 255.; o = (f[:, :, :3] * al + np.array([200, 120, 240]) * (1 - al)).astype(np.uint8)
        o[cv2.dilate((sm & ~(dep <= 0)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = (0, 255, 255)
        c = o[max(0, cy - 45):cy + 45, max(0, cx - 65):cx + 65]
        c = cv2.resize(c, (c.shape[1] * 3, c.shape[0] * 3), interpolation=cv2.INTER_NEAREST)
        cv2.putText(c, f'f{i}', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2); tiles.append(c)
if crop_out and tiles:
    h = max(t.shape[0] for t in tiles)
    cv2.imwrite(crop_out, np.hstack([np.pad(t, ((0, h - t.shape[0]), (0, 4), (0, 0))) for t in tiles]))
