"""S4 chunk356 AC13f:切邊暗線閘(straight-alpha 雙線性把 atlas α=0 texel 的近黑 RGB 混進次像素位移切邊 → 1px 暗線)。
真值 = 同一 spine 以 PMA 渲染(premultiplied 貼圖 + PMA 混合;雙線性在 premultiplied 空間 = 正確濾波)。
  PMA=1 node tools/mesh_gen/s4_rig_render.js <spine> <ref_dir> <rt> <N> <anim>
python tools/mesh_gen/s4_edge_fringe.py <fr_dir(非 PMA,run.sh 產)> <ref_dir(PMA)> [--dy 12] [--json J] [--mask-out P]
計數:內部像素(ref α ≥ 250)且 Y_ref − Y > dy(變暗)。負對照 ref vs ref = 0;正對照 = 未擴色 atlas。
AC13f:每幀暗像素 ≤ 20。"""
import argparse, glob, json, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('ref'); ap.add_argument('--dy', type=float, default=12)
ap.add_argument('--thr', type=int, default=20); ap.add_argument('--json'); ap.add_argument('--mask-out')
a = ap.parse_args(); K = np.array([0.114, 0.587, 0.299], np.float32)
pf = []; worst = None
for f in sorted(glob.glob(os.path.join(a.ref, 'f[0-9][0-9].png'))) + [os.path.join(a.ref, 'setup.png')]:
    R = cv2.imread(f, -1).astype(np.float32); X = cv2.imread(os.path.join(a.fr, os.path.basename(f)), -1).astype(np.float32)
    m = (R[..., 3] >= 250) & ((R[..., :3] @ K) - (X[..., :3] @ K) > a.dy)
    pf.append(int(m.sum()))
    if worst is None or pf[-1] > worst[0]: worst = (pf[-1], os.path.basename(f), m)
r = {'per_frame': pf[:-1], 'setup': pf[-1], 'max': max(pf[:-1]), 'mean': round(float(np.mean(pf[:-1])), 1), 'worst': worst[1], 'thr': a.thr, 'AC13f': max(pf) <= a.thr}
print(json.dumps(r))
if a.json: json.dump(r, open(a.json, 'w'))
if a.mask_out:
    R = cv2.imread(os.path.join(a.ref, worst[1]), -1); v = (R[..., :3] * 0.4).astype(np.uint8); v[worst[2]] = (0, 0, 255); cv2.imwrite(a.mask_out, v)
