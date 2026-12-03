"""S4 chunk346 AC10 幽靈複本閘 — 第二步:數 marker 渲染中可見的洋紅幽靈像素。
python tools/mesh_gen/s4_ghost_count.py <marker_fr_dir> [--json J] [--thr 120]
marker_fr_dir = 以 s4_ghost_mark.py 的 marker 圖層(--out-layers/--out-rest)建 rig 後的渲染幀 fNN.png。
可見幽靈 = R,B ≥ 255−thr/2 ∧ G ≤ thr/2 ∧ α ≥128 的連通塊(≥ 4 px)總面積;setup(f00)須 = 0(負對照)。
AC10:每幀可見幽靈 ≤ 20 px(單一連通塊 ≤ 12)。門檻校準見 knowledge/s4-rig-v9-armsway-ghost.md。
"""
import glob, os, json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('d'); ap.add_argument('--json'); ap.add_argument('--thr', type=int, default=120)
ap.add_argument('--max-px', type=int, default=20); ap.add_argument('--max-comp', type=int, default=12)
a = ap.parse_args(); h = a.thr // 2; per, comps = [], []
fs = [os.path.join(a.d, 'setup.png')] + sorted(glob.glob(os.path.join(a.d, 'f[0-9]*.png')))   # [0] = 真 setup pose(負對照)
for f in fs:
    im = cv2.imread(f, -1); b, g, r = [im[:, :, i].astype(int) for i in range(3)]
    al = im[:, :, 3] >= 128 if im.shape[2] == 4 else np.ones(b.shape, bool)
    mk = ((r >= 255 - h) & (b >= 255 - h) & (g <= h) & al).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(mk, 8)
    big = [(int(st[i, 4]), int(cen[i, 0]), int(cen[i, 1])) for i in range(1, n) if st[i, 4] >= 4]
    per.append(sum(x[0] for x in big)); comps.append(sorted(big, reverse=True)[:3])
o = {'per_frame': per[1:], 'max': max(per[1:]), 'mean': round(float(np.mean(per[1:])), 1), 'setup': per[0],
     'worst': comps[int(np.argmax(per))], 'max_comp': max([c[0][0] for c in comps if c] or [0])}
o['AC10'] = bool(o['setup'] == 0 and o['max'] <= a.max_px and o['max_comp'] <= a.max_comp)
print(json.dumps(o)); 
if a.json: json.dump(o, open(a.json, 'w'))
