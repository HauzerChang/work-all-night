"""S4 chunk376:AC5f 渲染異色 —「動畫中真的看得見的 tails_mass 像素」有多少是同件可見區不存在的顏色(前件殘留:皮膚/紅裙/靴輪廓)。
python tools/mesh_gen/s4_render_foreign.py <fr_dir> --spine <spine_dir> [--slot tails_mass] [--minblob 4] [--json J] [--png P]
每幀:V = slot per-slot 渲染 α≥128 ∩ 無 draw order 在上的 slot α≥128,侵蝕 1px(去 AA 邊);
  palette = f00 的 V 像素 Lab k-means(12);d98 = f00 V 到最近中心距離 p98(→ f00 異色率 ≈2% 依定義)。
  foreign = V 中 dmin > max(d98, --dabs) 且屬 ≥ minblob 的連通塊。
指標:excess = foreign(f) − foreign(f00)(f00 = setup = 本件可見區,天然異色基線);AC5f:max excess ≤ --gate(px)。
同時輸出 foreign 像素反查回 slot 貼圖(--layers 時,經 inverse 不做;只出畫面位置 PNG)。"""
import json, glob, os, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--spine', required=True); ap.add_argument('--slot', default='tails_mass')
ap.add_argument('--minblob', type=int, default=4); ap.add_argument('--dabs', type=float, default=0.0); ap.add_argument('--gate', type=int, default=40)
ap.add_argument('--json'); ap.add_argument('--png')
a = ap.parse_args()
order = [s['name'] for s in json.load(open(os.path.join(a.spine, 'jiuwei.json')))['slots']]; above = order[order.index(a.slot) + 1:]
frames = sorted({os.path.basename(p)[:3] for p in glob.glob(os.path.join(a.fr, 'slots', 'f??_' + a.slot + '.png'))})
def load(f, s):
    p = os.path.join(a.fr, 'slots', f'{f}_{s}.png'); return cv2.imread(p, -1) if os.path.exists(p) else None
def vis(f):
    im = load(f, a.slot); V = im[:, :, 3] >= 128
    for s in above:
        o = load(f, s)
        if o is not None: V &= ~(o[:, :, 3] >= 128)
    V = cv2.erode(V.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return im, V
im0, V0 = vis(frames[0]); lab0 = cv2.cvtColor(np.ascontiguousarray(im0[:, :, :3]), cv2.COLOR_BGR2LAB).astype(np.float32)
_, _, cent = cv2.kmeans(lab0[V0][::3].copy(), 12, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
def dmin(lab): return np.sqrt(((lab[..., None, :] - cent) ** 2).sum(-1)).min(-1)
d98 = max(float(np.percentile(dmin(lab0[V0]), 98)), a.dabs)
def foreign(im, V):
    lab = cv2.cvtColor(np.ascontiguousarray(im[:, :, :3]), cv2.COLOR_BGR2LAB).astype(np.float32)
    fg = (dmin(lab) > d98) & V
    n, l, st, _ = cv2.connectedComponentsWithStats(fg.astype(np.uint8), connectivity=8)
    keep = np.r_[False, st[1:, 4] >= a.minblob]; return keep[l]
def crack(im, V):  # AC5cv:可見區內細暗線(同 s4_render_crack 定義,但只算真的看得見的像素)
    Y = cv2.cvtColor(np.ascontiguousarray(im[:, :, :3]), cv2.COLOR_BGR2GRAY).astype(np.float32)
    clo = cv2.morphologyEx(Y, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); k = ((clo - Y > 45) & (clo > 120) & V).astype(np.uint8)
    n, l, st, _ = cv2.connectedComponentsWithStats(k, connectivity=8); return np.r_[False, st[1:, 4] >= 3][l]
per, cper, masks = [], [], {}
for f in frames:
    im, V = vis(f); F = foreign(im, V); C = crack(im, V); per.append(int(F.sum())); cper.append(int(C.sum())); masks[f] = (im, V, F | C)
base = per[0]; exc = [p - base for p in per]
res = {'slot': a.slot, 'd98': round(d98, 2), 'f00': base, 'per_frame': per, 'excess_max': max(exc), 'worst': frames[int(np.argmax(exc))], 'gate': a.gate}
res['AC5f'] = res['excess_max'] <= a.gate
res.update({'crack_f00': cper[0], 'crack_per_frame': cper, 'crack_excess_max': max(c - cper[0] for c in cper), 'crack_sum_excess': sum(max(c - cper[0], 0) for c in cper)})
if a.png:
    w = frames[int(np.argmax(exc))]; im, V, F = masks[w]; v = im[:, :, :3].copy(); v[~V] = (v[~V] * 0.3).astype(np.uint8); v[F] = (0, 255, 255)
    im0_, V0_, F0 = masks[frames[0]]; u = im0_[:, :, :3].copy(); u[~V0_] = (u[~V0_] * 0.3).astype(np.uint8); u[F0] = (0, 255, 255)
    cv2.imwrite(a.png, np.hstack([u, v]))
if a.json: json.dump(res, open(a.json, 'w'))
print(json.dumps(res))
