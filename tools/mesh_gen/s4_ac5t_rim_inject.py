"""S4 chunk408:AC5t 緣帶分層(--rim-strat --edge-pad)端到端正對照。
python tools/mesh_gen/s4_ac5t_rim_inject.py <layers> <exp.npz> --out DIR [--n 12] [--seed 0] [--r3 restore_r3.json]
在 tails_mass「曝光 ∩ 件內」挑洞心,分 zone=rim(離 alpha 邊 2–7px)/ interior(>12px),每 zone 注入 n 個橢圓缺陷:
  telea(cv2 TELEA 糊)、crack(洞內 1px 暗線)、flat(洞內填中位色)。一次一種缺陷×zone → 寫 --rgba 覆寫圖 → 跑兩種閘:
  legacy = AC5t_r(--ref-src --shift 4)、new = AC5t_rr(+ --edge-pad --rim-strat --neg-shift 2)。
報告:rate、gate、pass、注入 tile 召回(與洞重疊 ≥24px 的曝光 tile 被 flag 比例)。
--r3:另把 chunk405 r3(遮擋暗線寫回,已知正對照)的 tails_mass bbox 內 |layer−原圖|>30 像素換回原圖,同樣兩閘比較。"""
import json, sys, os, argparse, subprocess, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exp'); ap.add_argument('--out', required=True)
ap.add_argument('--n', type=int, default=12); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--r3')
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
H, W, T = 898, 460, 16; G = 'tools/mesh_gen/s4_texture_gate.py'
m = json.load(open(a.layers.rstrip('/') + '/manifest.json')); P = next(p for p in m['parts'] if p['id'] == 'tails_mass')
im = cv2.imread(a.layers.rstrip('/') + '/' + P['file'], -1); x0, y0 = P['offset']; h, w = im.shape[:2]
c = np.zeros((H, W, 4), np.uint8); c[y0:y0 + h, x0:x0 + w] = im; al = c[:, :, 3] >= 128
ex = np.load(a.exp)['exposed'] & al; src = cv2.imread(a.src)[:, :, :3]
dist = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5)
CFG = {'legacy': ['--ref-src', a.src, '--shift', '4'], 'new': ['--ref-src', a.src, '--shift', '4', '--edge-pad', '--rim-strat', '--neg-shift', '2']}
def gate(canvas, tag):
    fn = f'{a.out}/{tag}.png'; cv2.imwrite(fn, canvas[y0:y0 + h, x0:x0 + w]); out = {}
    for k, args in CFG.items():
        js = f'{a.out}/{tag}_{k}.json'
        r = json.loads(subprocess.run([sys.executable, G, a.layers, a.exp, '--rgba', fn, '--json', js] + args, capture_output=True, text=True, check=True).stdout)
        out[k] = {'rate': r['rate'], 'gate': r['gate'], 'pass': r['rate'] <= r['gate'], 'flag': json.load(open(js))['flag_tiles']}
    return out
def recall(flags, hole):
    cand = set(); [cand.add((y, x)) for oy in range(0, T, 4) for ox in range(0, T, 4) for y in range(oy, H, T) for x in range(ox, W, T)
                   if ex[y:y + T, x:x + T].sum() >= 96 and (hole[y:y + T, x:x + T] & ex[y:y + T, x:x + T]).sum() >= 24]
    return (len(cand & set(map(tuple, flags))) / len(cand) if cand else None), len(cand)
base = gate(c, 'base'); res = {'base': {k: {kk: vv for kk, vv in v.items() if kk != 'flag'} for k, v in base.items()}, 'inject': []}
rng = np.random.default_rng(a.seed)
for zone, zm in (('rim', ex & (dist >= 2) & (dist <= 7)), ('interior', ex & (dist > 12))):
    ys, xs = np.nonzero(zm)
    if len(ys) == 0: continue
    hole = np.zeros((H, W), np.uint8)
    for i in range(a.n):
        j = rng.integers(len(ys)); cv2.ellipse(hole, (int(xs[j]), int(ys[j])), (int(rng.integers(7, 13)), int(rng.integers(4, 8))), float(rng.integers(0, 180)), 0, 360, 1, -1)
    hm = (hole > 0) & ex; bgr = np.ascontiguousarray(c[:, :, :3])
    for kind in ('telea', 'crack', 'flat'):
        if kind == 'telea': img = cv2.inpaint(bgr, hm.astype(np.uint8), 5, cv2.INPAINT_TELEA)
        elif kind == 'crack':
            img = bgr.copy(); ly, lx = np.nonzero(hm)
            for i in range(0, len(ly), 40): cv2.line(img, (int(lx[i]) - 6, int(ly[i])), (int(lx[i]) + 6, int(ly[i]) + 1), (20, 20, 25), 1)
            img[~hm] = bgr[~hm]
        else:
            img = bgr.copy(); n_, lab = cv2.connectedComponents(hm.astype(np.uint8))
            for k in range(1, n_): img[lab == k] = np.median(bgr[lab == k], 0)
        cv = c.copy(); cv[:, :, :3] = img; g = gate(cv, f'{zone}_{kind}')
        row = {'zone': zone, 'kind': kind, 'px': int(hm.sum())}
        for k, v in g.items():
            rc, nt = recall(v['flag'], hm); row[k] = {'rate': v['rate'], 'gate': v['gate'], 'pass': v['pass'], 'tile_recall': None if rc is None else round(rc, 3), 'tiles': nt}
        res['inject'].append(row); print(json.dumps(row))
if a.r3:
    cv = c.copy(); diff = np.abs(c[:, :, :3].astype(int) - src.astype(int)).max(2); hm = np.zeros((H, W), bool)
    for e_ in json.load(open(a.r3))['edits']:
        if e_['slot'] != 'tails_mass': continue
        bx, by, bw, bh = e_['bbox']; sl = (slice(by, by + bh), slice(bx, bx + bw)); mm = (diff[sl] > 30) & al[sl]; cv[sl][mm, :3] = src[sl][mm]; hm[sl] |= mm
    g = gate(cv, 'r3'); row = {'zone': 'r3_occl', 'kind': 'writeback', 'px': int(hm.sum()), 'px_exposed': int((hm & ex).sum())}
    for k, v in g.items(): rc, nt = recall(v['flag'], hm); row[k] = {'rate': v['rate'], 'gate': v['gate'], 'pass': v['pass'], 'tile_recall': None if rc is None else round(rc, 3), 'tiles': nt}
    res['r3'] = row; print(json.dumps(row))
print(json.dumps(res['base'])); json.dump(res, open(a.out + '/inject.json', 'w'), indent=1)
