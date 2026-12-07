"""S4 chunk369:AC12s 全對普查 —— 把 chunk368 的「setup 互補碎塊/針孔」層級量測推廣到所有 (下層件 S, 上層件 O)。
python tools/mesh_gen/s4_speck_census.py <fr_dir> --spine S [--island 60] [--json J] [--min 1]
只用 setup 逐件渲染(fr/slots/setup_<slot>.png;setup = 未變形 = 層級):
  HH(S)    = S 的封閉 4 連通透明塊(<island)且 setup 全被「S 之上任一件」α≥128 蓋住(互補針孔:一動就露底)
  HHby(S,O)= 上述針孔中被 O 蓋住比例 ≥50% 的面積(歸因)
  ISL(S,O) = O 的 8 連通小島(<island)且 ≥50% 落在 S 足跡(close7 ∪ <120px 封閉孔)上(碎塊坐在 S 上:S 一動就浮)
與 s4_arm_speck.py --layers 在 (sleeve_left, hair_main) 上應同值(校準:v30 123/167、v31 0/0)。"""
import json, argparse, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--spine', required=True)
ap.add_argument('--island', type=int, default=60); ap.add_argument('--json'); ap.add_argument('--min', type=int, default=1)
a = ap.parse_args()
order = [s['name'] for s in json.load(open(os.path.join(a.spine, 'jiuwei.json')))['slots']]
A = {}
for n in order:
    im = cv2.imread(os.path.join(a.fr, 'slots', f'setup_{n}.png'), -1)
    if im is not None: A[n] = im[:, :, 3] >= 128
order = [n for n in order if n in A]
K7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
isl_cc = {}
for n in order:
    nc, lc, st, _ = cv2.connectedComponentsWithStats(A[n].astype(np.uint8), connectivity=8)
    isl_cc[n] = (lc, [i for i in range(1, nc) if st[i, 4] < a.island], st)
rows = []
for k, S in enumerate(order):
    up_names = order[k + 1:]
    up = np.zeros_like(A[S])
    for n in up_names: up |= A[n]
    nb, lb, sb, _ = cv2.connectedComponentsWithStats((~A[S]).astype(np.uint8), connectivity=4)
    small = [i for i in range(1, nb) if sb[i, 4] < a.island]
    hh_ids = [i for i in small if up[lb == i].all()]
    foot = (cv2.morphologyEx(A[S].astype(np.uint8), cv2.MORPH_CLOSE, K7) > 0) | np.isin(lb, [i for i in range(1, nb) if sb[i, 4] < 120])
    for O in up_names:
        hhby = sum(int(sb[i, 4]) for i in hh_ids if A[O][lb == i].mean() >= 0.5)
        lc, ids, st = isl_cc[O]
        isl = 0; nisl = 0
        for i in ids:
            m = lc == i
            if (foot & m).sum() >= 0.5 * st[i, 4]: isl += int(st[i, 4]); nisl += 1
        if hhby + isl >= a.min: rows.append({'S': S, 'O': O, 'HHby': hhby, 'ISL': isl, 'n_isl': nisl})
    rows.append({'S': S, 'O': '*', 'HH': sum(int(sb[i, 4]) for i in hh_ids), 'n_hh': len(hh_ids)})
rows.sort(key=lambda r: -(r.get('HHby', 0) + r.get('ISL', 0) + r.get('HH', 0)))
res = {'rows': rows, 'island': a.island}
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
for r in rows:
    if r.get('HH', 1) > 0: print(r)
