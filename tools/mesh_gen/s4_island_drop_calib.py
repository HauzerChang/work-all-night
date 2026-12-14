#!/usr/bin/env python3
"""chunk410:s4_island_drop 的 under_like(dU < margin·dO)正/負對照。
python tools/mesh_gen/s4_island_drop_calib.py <layers> <animdir> [--n 40] [--margin 0.8] [--json J]
每件在「本件大塊 ∩ setup 被前件 α≥250 蓋住 ∩ 底下件 α≥250」內隨機挖 ~r=4 圓島(外圍 2px 護城河清 α 讓它變孤島):
  負對照 = 島保留本件像素(本件材質孤島,不該刪);正對照 = 島像素換成底下件 setup 合成(錯位 4px)(底材被切進本件,該刪)。
回報每件 neg 誤判率 / pos 召回率;另報「底材與本件可分(逐像素 ΔE≥15)」子集的召回(同材質疊同材質時刪不刪視覺等價)。"""
import argparse, json, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('animdir')
ap.add_argument('--n', type=int, default=40); ap.add_argument('--margin', type=float, default=0.8); ap.add_argument('--json')
a = ap.parse_args(); H0, W0 = 898, 460; rng = np.random.default_rng(0)
M = json.load(open(os.path.join(a.layers, 'manifest.json'))); SD = os.path.join(a.animdir, 'fr', 'slots')
DO = [s['name'] for s in json.load(open(os.path.join(a.animdir, 'spine', 'jiuwei.json')))['slots']]
def sa(q): return cv2.imread(os.path.join(SD, f'setup_{q}.png'), -1)
out = {}; disk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)) > 0; moat = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)) > 0
for P in M['parts']:
    pid = P['id']
    if P['z'] <= 0 or pid not in DO: continue
    im = cv2.imread(os.path.join(a.layers, P['file']), -1); x, y = P['offset']; h, w = im.shape[:2]
    F = np.zeros((H0, W0, 4), np.uint8); F[y:y + h, x:x + w] = im; al = F[:, :, 3] >= 250
    i_ = DO.index(pid); fr = np.zeros((H0, W0), bool); un = np.zeros((H0, W0), bool); C = np.zeros((H0, W0, 3))
    for q in DO[i_ + 1:]:
        s = sa(q)
        if s is not None: fr |= s[:, :, 3] >= 250
    for q in DO[:i_]:
        s = sa(q)
        if s is None: continue
        un |= s[:, :, 3] >= 250; t = s[:, :, 3:] / 255.; C = s[:, :, :3] * t + C * (1 - t)
    LU = cv2.cvtColor(C.astype(np.uint8), cv2.COLOR_BGR2Lab).astype(np.float32); LP = cv2.cvtColor(np.ascontiguousarray(F[:, :, :3]), cv2.COLOR_BGR2Lab).astype(np.float32)
    ok = cv2.erode((al & fr & un).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    cy, cx = np.nonzero(ok)
    if len(cy) < 20: continue
    neg = pos = 0; k = 0; kd = pd = 0
    for j in rng.choice(len(cy), min(a.n, len(cy)), replace=False):
        Y, X = cy[j], cx[j]; I = np.zeros((H0, W0), bool); I[Y - 4:Y + 5, X - 4:X + 5] = disk
        Mo = np.zeros((H0, W0), bool); Mo[Y - 6:Y + 7, X - 6:X + 7] = moat; body = al & ~Mo
        win = cv2.dilate(I.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0; bw = body & win
        if bw.sum() < 10: continue
        Is = np.roll(I, (4, 4), (0, 1))  # 正對照 = 底材錯位 4px(真島非逐像素對齊,leg_left dU 14)
        mb = LP[bw].mean(0); k += 1; dist = np.linalg.norm(LU[Is] - LP[I], axis=1).mean() >= 15; kd += dist
        for kind, L in (('neg', LP[I]), ('pos', LU[Is])):
            dO = np.linalg.norm(L.mean(0) - mb); dU = np.linalg.norm(L - LU[I], axis=1).mean()
            if dU < a.margin * dO: 
                if kind == 'neg': neg += 1
                else: pos += 1; pd += dist
    if k: out[pid] = dict(n=k, neg_fp=round(neg / k, 3), pos_recall=round(pos / k, 3), n_distinct=int(kd), pos_recall_distinct=None if not kd else round(pd / kd, 3)); print(f'{pid:16s} n {k:3d} neg_fp {neg / k:.3f} pos_recall {pos / k:.3f} | 底材≠本件(ΔE≥15) n {kd} recall {out[pid]["pos_recall_distinct"]}')
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
