"""S4 chunk344:AC9r 渲染空間封閉孔(per-slot 渲染 α<128、不連通畫面外部、面積 ≤ amax,且未被其他 slot α≥128 蓋)。
python tools/mesh_gen/s4_render_holes.py <fr_dir> [--slot tails_mass] [--amax 800] [--png vis.png] [--json out.json]
setup 幀(slots/setup_*.png)= 天然基準(原圖本來就看得到的孔);AC9r pass:每幀 ≤ max(setup×1.5, setup+30)。
需 PER_SLOT=1 渲染。孔 = 渲染時透底的暗點/裂縫(chunk343 log 稱「更深 α 洞孤點」)。"""
import glob, os, json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--amax', type=int, default=800)
ap.add_argument('--png'); ap.add_argument('--json'); a = ap.parse_args()


def holes(prefix):
    t = cv2.imread(os.path.join(a.fr, 'slots', f'{prefix}_{a.slot}.png'), -1)[:, :, 3]
    lo = (t < 128).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(lo, connectivity=4)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
    ok = np.array([k not in border and st[k, 4] <= a.amax for k in range(n)]); ok[0] = False
    hm = ok[lab]
    cover = np.zeros_like(hm)
    for g in glob.glob(os.path.join(a.fr, 'slots', f'{prefix}_*.png')):
        if os.path.basename(g)[len(prefix) + 1:-4] != a.slot: cover |= cv2.imread(g, -1)[:, :, 3] >= 128
    return hm & ~cover


base = int(holes('setup').sum()); thr = max(base * 1.5, base + 30); per = []; acc = None
fs = sorted({os.path.basename(g)[:3] for g in glob.glob(os.path.join(a.fr, 'slots', 'f[0-9][0-9]_*.png'))})
for f in fs:
    h = holes(f); per.append(int(h.sum())); acc = h.astype(np.int32) if acc is None else acc + h
r = dict(slot=a.slot, setup=base, thr=thr, per_frame=per, max=max(per), mean=round(float(np.mean(per)), 1), AC9r=bool(max(per) <= thr))
print(json.dumps(r))
if a.json: open(a.json, 'w').write(json.dumps(r))
if a.png:
    v = cv2.imread(os.path.join(a.fr, 'f00.png'), -1)[:, :, :3].copy(); v[acc > 0] = (255, 0, 255); cv2.imwrite(a.png, v)
