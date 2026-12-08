"""S4 chunk375:渲染層碎點計數(報告用)—— 合成幀中 Lab ΔE(像素, 5×5 中值)>25 的 1–6px 連通塊,最上層不透明件 = --slot 且落在 --zone(全畫布遮罩)內。
python tools/mesh_gen/s4_render_speck.py <fr_dir> --spine S --slot tails_mass --zone Z.png [--json J]
fr_dir 需有 f??.png 與 slots/f??_<slot>.png(PER_SLOT=1)。基線 = setup(slots/setup_*.png 不含合成圖 → 用 f00 當參考)。"""
import json, glob, os, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--spine', required=True); ap.add_argument('--slot', default='tails_mass')
ap.add_argument('--zone', required=True); ap.add_argument('--json'); a = ap.parse_args()
order = [s['name'] for s in json.load(open(os.path.join(a.spine, 'jiuwei.json')))['slots']]; Z = cv2.imread(a.zone, 0) > 0
up = order[order.index(a.slot) + 1:]; per = []
for g in sorted(glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png'))):
    tag = os.path.basename(g)[:-4]; im = cv2.imread(g, -1)
    me = cv2.imread(os.path.join(a.fr, 'slots', f'{tag}_{a.slot}.png'), -1)[:, :, 3] >= 128; cov = np.zeros_like(me)
    for n in up:
        u = cv2.imread(os.path.join(a.fr, 'slots', f'{tag}_{n}.png'), -1)
        if u is not None: cov |= u[:, :, 3] >= 128
    lab = cv2.cvtColor(im[:, :, :3], cv2.COLOR_BGR2LAB).astype(np.float32); lm = cv2.cvtColor(cv2.medianBlur(np.ascontiguousarray(im[:, :, :3]), 5), cv2.COLOR_BGR2LAB).astype(np.float32)
    s = ((np.sqrt(((lab - lm) ** 2).sum(-1)) > 25) & (im[:, :, 3] >= 250)).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(s, connectivity=8); small = np.r_[False, st[1:, 4] <= 6][l]
    tl = cv2.connectedComponentsWithStats((small & me & ~cov & Z).astype(np.uint8), connectivity=8)[0] - 1
    per.append(int(tl))
res = {'slot': a.slot, 'per_frame': per, 'max': max(per), 'mean': round(float(np.mean(per)), 2), 'f00': per[0]}
if a.json: json.dump(res, open(a.json, 'w'))
print(json.dumps(res))
