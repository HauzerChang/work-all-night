# chunk435:兩版全閘幀逐幀 diff(>8)→ 每動畫變化 px 與最大幀;輸出最大幀 3 欄裁切(A/B/diff 洋紅)sheet 供目視
# python audit_435/motion_diff.py <wA> <wB> <out.png> [out.json]
import sys, os, json, glob, cv2, numpy as np
A, B, OUT = sys.argv[1:4]; res = {}; tiles = []
for an in ('Idle', 'Head_Tilt', 'Arm_Sway', 'Tail_Swish'):
    best = (0, None); tot = 0
    for fa in sorted(glob.glob(f'{A}/final/{an}/fr/f[0-9][0-9].png')):
        fb = fa.replace(A, B, 1); a = cv2.imread(fa, -1).astype(int); b = cv2.imread(fb, -1).astype(int)
        d = np.abs(a - b).max(-1) > 8; n = int(d.sum()); tot += n
        if n > best[0]: best = (n, os.path.basename(fa), d, a, b)
    res[an] = dict(sum_px=tot, max_px=best[0], frame=best[1])
    if best[0]:
        n, f, d, a, b = best; ys, xs = np.nonzero(d); cy, cx = int(np.median(ys)), int(np.median(xs)); R = 24
        sl = (slice(max(0, cy - R), cy + R), slice(max(0, cx - R), cx + R))
        def rgb(im):
            al = im[..., 3:4] / 255.; return (im[..., :3] * al + 255 * (1 - al)).astype(np.uint8)
        ca, cb = rgb(a)[sl], rgb(b)[sl]; mk = cb.copy(); mk[d[sl]] = (255, 0, 255)
        t = np.hstack([cv2.resize(x, None, fx=6, fy=6, interpolation=cv2.INTER_NEAREST) for x in (ca, cb, mk)])
        cv2.putText(t, f'{an} {f} {n}px @({cx},{cy})', (4, 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 255), 1); tiles.append(t)
    print(an, res[an])
if tiles:
    w = max(t.shape[1] for t in tiles); cv2.imwrite(OUT, np.vstack([np.pad(t, ((0, 0), (0, w - t.shape[1]), (0, 0)), constant_values=255) for t in tiles]))
if len(sys.argv) > 4: json.dump(res, open(sys.argv[4], 'w'), indent=1)
