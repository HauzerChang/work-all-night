"""S4 chunk368:AC12s 袖面碎斑閘 —— chunk359 lab 改歸把左臂整條搬進 sleeve_left,但偏藍紫的小碎塊留在 hair_main(上層),
sleeve_left 對應處是 α=0 針孔。setup 兩者對齊 → 看不出;手臂一擺,針孔露出下層(hair_under2 薰衣草)、碎塊浮在臂上 = 藍/白斑。
python tools/mesh_gen/s4_arm_speck.py <fr_dir> --spine S [--slot sleeve_left] [--owner hair_main] [--island 60] [--close 5] [--thr 8] [--json J] [--png P]
逐幀(per-slot render,fr/slots/f{i}_{slot}.png):
  hole  = slot 透明的小 4 連通塊(<island,被 slot 圍住的封閉針孔)∧ 無任何上層件 α≥128 蓋住(= 看得見的針孔)
  speck = owner 件 α≥128 的小連通塊(<island px)∧ 落在 slot α≥128 之上(setup 時碎塊坐在針孔上 → 0)
  AC12s = 每幀 max(0, hole − hole_setup) + speck ≤ thr(hole 以 setup 可見針孔量為基線:袖褶透空是設計)。
校準:setup 幀 = 負對照(必 ≤thr);v30 Arm_Sway f06/f12/f18 目視藍白斑 = 正對照。"""
import json, argparse, glob, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--spine', required=True)
ap.add_argument('--slot', default='sleeve_left'); ap.add_argument('--owner', default='hair_main')
ap.add_argument('--island', type=int, default=60); ap.add_argument('--close', type=int, default=5); ap.add_argument('--thr', type=int, default=8)
ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--layers', help='r2 定案:層級閘(cfg layers 目錄);給了就以 HH+ISL ≤ --lthr 判 AC12s,渲染數只報告'); ap.add_argument('--lthr', type=int, default=0)
a = ap.parse_args()
order = [s['name'] for s in json.load(open(os.path.join(a.spine, 'jiuwei.json')))['slots']]
upper = order[order.index(a.slot) + 1:]
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.close, a.close))
def one(tag):
    rd = lambda n: cv2.imread(os.path.join(a.fr, 'slots', f'{tag}_{n}.png'), -1)
    S = rd(a.slot)[:, :, 3] >= 128
    up = np.zeros_like(S)
    for n in upper:
        u = rd(n)
        if u is not None: up |= u[:, :, 3] >= 128
    nb, lb, sb, _ = cv2.connectedComponentsWithStats((~S).astype(np.uint8), connectivity=4)  # 封閉針孔 = slot 透明的小 4 連通塊(被 slot 圍住)
    hole = np.isin(lb, [i for i in range(1, nb) if sb[i, 4] < a.island]) & ~up
    O = rd(a.owner)[:, :, 3] >= 128
    nc, lc, st, _ = cv2.connectedComponentsWithStats(O.astype(np.uint8), connectivity=8)
    small = np.isin(lc, [i for i in range(1, nc) if st[i, 4] < a.island])
    speck = small & S
    return int(hole.sum()), int(speck.sum()), hole | speck
setup = one('setup')
tags = sorted(os.path.basename(f)[:3] for f in glob.glob(os.path.join(a.fr, 'slots', f'f[0-9][0-9]_{a.slot}.png')))
per = []; worst = (-1, None, None)
for t in tags:
    h, s, m = one(t); per.append([h, s])
    if h + s > worst[0]: worst = (h + s, t, m)
tot = [max(0, h - setup[0]) + s for h, s in per]  # 針孔以 setup 可見量為基線(袖褶設計透空本來就看得到)
res = {'AC12s': max(tot) <= a.thr, 'max': max(tot), 'worst_frame': worst[1], 'mean': round(float(np.mean(tot)), 1), 'setup': list(setup[:2]),
       'hole_max': max(h for h, _ in per), 'speck_max': max(s for _, s in per), 'thr': a.thr, 'per_frame': per}
if a.layers:  # 層級:ISL = owner 小島(<island)與袖足跡(close7 ∪ <120px 封閉孔)重疊 ≥50%;HH = 袖封閉針孔(<island)且 setup 全被上層蓋住
    Mf = json.load(open(os.path.join(a.layers, 'manifest.json')))
    def full(pid):
        P = next(p for p in Mf['parts'] if p['id'] == pid); im = cv2.imread(os.path.join(a.layers, P['file']), -1); x, y = P['offset']; h, w = im.shape[:2]
        F = np.zeros((898, 460, 4), np.uint8); F[y:y + h, x:x + w] = im; return F
    LS = full(a.slot)[..., 3] >= 128; LO = full(a.owner)[..., 3] >= 128
    nb, lb, sb, _ = cv2.connectedComponentsWithStats((~LS).astype(np.uint8), connectivity=4)
    foot = (cv2.morphologyEx(LS.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0) | np.isin(lb, [i for i in range(1, nb) if sb[i, 4] < 120])
    nc, lc, st, _ = cv2.connectedComponentsWithStats(LO.astype(np.uint8), connectivity=8)
    isl = sum(int(st[i, 4]) for i in range(1, nc) if st[i, 4] < a.island and (foot & (lc == i)).sum() >= 0.5 * st[i, 4])
    upS = np.zeros_like(LS)
    for n in upper:
        u = cv2.imread(os.path.join(a.fr, 'slots', f'setup_{n}.png'), -1)
        if u is not None: upS |= u[:, :, 3] >= 128
    hh = sum(int(sb[i, 4]) for i in range(1, nb) if sb[i, 4] < a.island and upS[lb == i].all())
    res.update({'AC12s': isl + hh <= a.lthr, 'layer_ISL': isl, 'layer_HH': hh, 'render_gate': res['AC12s'], 'mode': 'layer'})
if a.png and worst[2] is not None:
    F = cv2.imread(os.path.join(a.fr, worst[1] + '.png')); v = F.copy(); v[worst[2]] = (0, 255, 0); cv2.imwrite(a.png, np.hstack([F, v]))
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'per_frame'}))
