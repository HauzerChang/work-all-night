#!/usr/bin/env python
"""chunk443 (a3):HT f05 (194–213,492–530) 小透明塊裁定。
用法:python a3_verdict.py <quick work dir, e.g. /tmp/q85/v85> <src.png> [--json out]
量:(1) apex 窗內 setup / 各動畫各幀 α<128 像素數;(2) 孔像素原圖色 vs 全域背景色 vs 周邊不透明色;(3) 孔環帶件覆蓋。
"""
import sys, json, glob, os
import cv2, numpy as np
W, SRC = sys.argv[1], sys.argv[2]
R = (slice(484, 512), slice(184, 212))
ref = cv2.imread(SRC)[..., :3].astype(int)
setup = cv2.imread(f'{W}/Idle/fr/setup.png', -1)[..., 3]
out = {'window_xywh': [184, 484, 28, 28], 'setup_hole': int((setup[R] < 128).sum()), 'anims': {}}
for A, N in [('Idle', 12), ('Head_Tilt', 24), ('Arm_Sway', 24), ('Tail_Swish', 24)]:
    out['anims'][A] = [int((cv2.imread(f'{W}/{A}/fr/f{i:02d}.png', -1)[..., 3] < 128)[R].sum()) for i in range(N)]
hole = setup[R] < 128; op = setup[R] >= 250; bg = setup < 5
out['rgb_bgr_mean'] = {'hole': ref[R][hole].mean(0).round(1).tolist(), 'global_bg': ref[bg].mean(0).round(1).tolist(),
                       'opaque_nb': ref[R][op].mean(0).round(1).tolist()}
bgc = ref[bg].mean(0)
out['dist_to_bg'] = {'hole_median': float(np.median(np.linalg.norm(ref[R][hole] - bgc, axis=1)).round(1)),
                     'opaque_median': float(np.median(np.linalg.norm(ref[R][op] - bgc, axis=1)).round(1))}
f = cv2.imread(f'{W}/Head_Tilt/fr/f05.png', -1)[..., 3]
h = np.zeros_like(f, bool); h[R] = f[R] < 128
ring = (cv2.dilate(h.astype(np.uint8), np.ones((7, 7))) > 0) & ~h
cov = {}
for p in glob.glob(f'{W}/Head_Tilt/fr/slots/f05_*.png'):
    c = float((cv2.imread(p, -1)[..., 3][ring] > 128).mean())
    if c > .02: cov[os.path.basename(p)[4:-4]] = round(c, 2)
out['ht_f05_ring_cover'] = cov
s = json.dumps(out, ensure_ascii=False); print(s)
if '--json' in sys.argv: open(sys.argv[sys.argv.index('--json') + 1], 'w').write(s)
