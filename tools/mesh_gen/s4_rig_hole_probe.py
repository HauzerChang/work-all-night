"""列出 rig eval 幀的穿幫洞連通塊(質心、面積、所屬 setup 層),定位下一步要修哪個件。
python tools/mesh_gen/s4_rig_hole_probe.py <frames_dir> <spine_dir> [frame ...]
所屬層:洞像素在 setup 時由哪個 slot 的 region 覆蓋(以 manifest offset 粗判;rest_* 以 rest_fg 判)。"""
import sys, glob, json, cv2, numpy as np
d, sd = sys.argv[1], sys.argv[2]; frames = sys.argv[3:]
su = cv2.imread(d + '/setup.png', -1); sa = su[:, :, 3] >= 128
inner = cv2.erode(sa.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; inner[888:] = False
L = 'tools/mesh_gen/s4_data/chunk60/rig_v1/layers/'; m = json.load(open(L + 'manifest.json'))
owner = np.full(sa.shape, '', object)
rest = cv2.imread('tools/mesh_gen/s4_data/chunk60/rig_v1/rest_fg.png', -1)[:, :, 3] > 0; owner[rest] = 'rest'
for p in sorted(m['parts'], key=lambda p: -p['z']):
    im = cv2.imread(L + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    reg = owner[y:y + h, x:x + w]; reg[im[:, :, 3] > 0] = p['id']
for f in frames:
    fr = cv2.imread(f'{d}/f{int(f):02d}.png', -1); fa = (fr[:, :, 3] >= 128).astype(np.uint8)
    hm = inner & (cv2.morphologyEx(fa, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0) & (fa == 0)
    n, lab, st, cen = cv2.connectedComponentsWithStats(hm.astype(np.uint8))
    comps = sorted([(int(st[i, 4]), int(cen[i, 0]), int(cen[i, 1])) for i in range(1, n)], reverse=True)[:8]
    tally = {}
    for i in range(1, n):
        ys, xs = np.where(lab == i); o = owner[ys, xs]
        for k in set(o): tally[k or 'none'] = tally.get(k or 'none', 0) + int((o == k).sum())
    print(f, 'total', int(hm.sum()), 'top', comps, 'by_setup_owner', dict(sorted(tally.items(), key=lambda t: -t[1])))
