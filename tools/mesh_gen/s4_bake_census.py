#!/usr/bin/env python3
"""chunk409 (i):烤入遮擋物普查 —— 每件「setup 被前件蓋住、動畫中會露出」的隱藏像素裡,有多少其實是原圖像素
(= 切圖時把上層遮擋物烤進本件圖層;擺開後成「幽靈遮擋物」,如 chunk408 tails 的幽靈髮絲)。

python tools/mesh_gen/s4_bake_census.py <layers> <animdir,...> [--src assets/jiuwei_yanlian_char_crop.png] [--tol 20]
       [--parts a,b] [--json out.json] [--mask-dir DIR] [--cache DIR]
  animdir = quick_ac5t.sh 的 $Q/<tag>/<Anim>(含 spine/、verts_all.json、fr/slots)。

每件:
  hidden   = α≥128 ∩ setup 被 draw order 在上的 slot(setup 渲染 α≥opaque)蓋住
  exposed  = hidden ∩ 任一動畫任一幀可見
  baked    = exposed ∩ max_c|layer−src| ≤ tol(原圖像素沒被補料取代)
  foreign  = baked 中「顏色不在本件可見調色盤內」(Lab kNN 距離 > 本件可見像素自身 leave-one-out p99)
             → 確定是別件的顏色;非 foreign 的 baked 可能是同材質巧合(如髮下髮)
  occ      = baked 像素在 setup 由哪個前件蓋住(z 最小者 = 原圖看到的那件)
  frames_w = Σ baked 像素被看見的幀數(曝光加權)
  ghost    = baked 中 ΔE(Lab, 對 r=8 內本件 V 均色)> null p{ghost_pct}(V 內部 dv>2×fringe 像素對其 V 均色;天然局部變化)= 局部看得出是別件
  fringe   = baked ∩ 距前件邊界 ≤ --fringe px(遮擋物輪廓線/抗鋸齒邊被抄進本件 → 擺開後幽靈輪廓)
"""
import argparse, json, os, subprocess, sys, cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('layers'); ap.add_argument('anims')
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--tol', type=int, default=20)
ap.add_argument('--parts'); ap.add_argument('--json'); ap.add_argument('--mask-dir'); ap.add_argument('--cache', default='/tmp/bake_census_cache')
ap.add_argument('--fringe', type=int, default=4, help='baked 中距前件邊界(front 內側)≤ 此 px = 遮擋物輪廓線殘影(幽靈輪廓)')
ap.add_argument('--ghost-pct', type=float, default=99)
ap.add_argument('--ghost-r', type=int, default=8, help='ghost 參照半徑:本件可見(V)像素 box 均值')
ap.add_argument('--opaque', type=int, default=128, help='hidden 的前件 α 門檻(250 = 只算 setup 確定看不到的,= s4_hidden_merge --opaque 250)')
a = ap.parse_args(); W0, H0 = 460, 898
HERE = os.path.dirname(os.path.abspath(__file__))
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); src = cv2.imread(a.src)
lay = {}
for p in m['parts']:
    im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0, 4), np.uint8); c[y:y + h, x:x + w] = im; lay[p['id']] = c
zs = {p['id']: p['z'] for p in m['parts']}
parts = a.parts.split(',') if a.parts else [p['id'] for p in m['parts'] if p['z'] > 0]
anims = a.anims.split(','); os.makedirs(a.cache, exist_ok=True)
DO = [s['name'] for s in json.load(open(os.path.join(anims[0], 'spine', 'jiuwei.json')))['slots']]  # draw order 下→上
lab = cv2.cvtColor(src, cv2.COLOR_BGR2Lab).reshape(-1, 3).astype(np.float32)
out = {'tol': a.tol, 'opaque': a.opaque, 'parts': {}}; tot = dict(exposed=0, baked=0, fringe=0, foreign=0, ghost=0, frames_w_ghost=0)
for pid in parts:
    L = lay[pid]; al = L[:, :, 3] >= 128
    # 前件 = spine draw order 在本件之上的 slot(含 rest_* region),α 取 setup 渲染 setup_<slot>.png;
    # 由上往下掃 → occ = 最上層(= 原圖看到的那件)。manifest z 會把 z=0 底墊(hair_under*)誤當前件。
    front = np.zeros((H0, W0), bool); occ = np.full((H0, W0), -1, np.int32); order = DO[DO.index(pid) + 1:][::-1]
    for k, q in enumerate(order):
        im = cv2.imread(os.path.join(anims[0], 'fr', 'slots', f'setup_{q}.png'), -1)
        if im is None: continue
        f = im[:, :, 3] >= a.opaque; occ[f & (occ < 0)] = k; front |= f
    hidden = al & front
    cnt = np.zeros((H0, W0), np.int32)
    for ad in anims:
        tag = ad.strip('/').replace('/', '_'); npz = os.path.join(a.cache, f'{tag}_{pid}.npz')
        if not os.path.exists(npz):
            r = subprocess.run([sys.executable, os.path.join(HERE, 's4_exposed_hidden.py'), a.layers, ad + '/spine', ad + '/verts_all.json', ad + '/fr',
                                '--slot', pid, '--out', npz], capture_output=True, text=True)
            if r.returncode: print('WARN', pid, ad, r.stderr[-200:], file=sys.stderr); continue
        cnt += np.load(npz)['count']
    exposed = hidden & (cnt > 0)
    diff = np.abs(L[:, :, :3].astype(int) - src.astype(int)).max(2)
    baked = exposed & (diff <= a.tol)
    dt = cv2.distanceTransform(front.astype(np.uint8), cv2.DIST_L2, 3)  # front 內距其邊界
    fring = baked & (dt <= a.fringe); fr_exp = exposed & (dt <= a.fringe)
    # 本件可見調色盤(setup 可見像素)→ leave-one-out p99 當距離門檻
    vis = al & ~front; vi = np.flatnonzero(vis.ravel())
    fr_ = np.zeros((H0, W0), bool); thr = None
    if len(vi) >= 50 and baked.any():
        rng = np.random.default_rng(0); pal = lab[rng.choice(vi, min(4000, len(vi)), replace=False)]
        def nn(X, excl_self=False):
            d = np.full(len(X), np.inf, np.float32)
            for i in range(0, len(X), 2000):
                D = ((X[i:i + 2000, None, :] - pal[None]) ** 2).sum(2)
                if excl_self: D[D == 0] = np.inf
                d[i:i + 2000] = np.sqrt(D.min(1))
            return d
        thr = float(np.percentile(nn(pal, True), 99))
        bi = np.flatnonzero(baked.ravel()); db = nn(lab[bi]); fr_.ravel()[bi[db > thr]] = True
    # ghost:baked 色 vs 鄰近本件可見(V)均色 ΔE;null = V 內距 H 邊界 1–fringe px 的帶 vs 其外 V 均色(天然局部變化)p99
    Lc = cv2.cvtColor(np.ascontiguousarray(L[:, :, :3]), cv2.COLOR_BGR2Lab).astype(np.float32)
    k = 2 * a.ghost_r + 1; dv = cv2.distanceTransform((~front).astype(np.uint8), cv2.DIST_L2, 3)
    def lmean(mask):
        w = cv2.boxFilter(mask.astype(np.float32), -1, (k, k), normalize=False)
        return np.stack([cv2.boxFilter(Lc[:, :, i] * mask, -1, (k, k), normalize=False) for i in range(3)], 2) / np.maximum(w, 1e-6)[..., None], w
    mV, wV = lmean(vis)
    # null 只取 V 內部(距 H 邊界 > 2×fringe):切口附近的 V 常帶遮擋物輪廓殘邊 → p99 被灌高(chunk409 r2:thr 80–120 → 盲)
    band = vis & (dv > 2 * a.fringe) & (wV >= 5)
    gthr = float(np.percentile(np.linalg.norm(Lc[band] - mV[band], axis=1), a.ghost_pct)) if band.sum() >= 30 else None
    gst = baked & (wV >= 5); ghost = np.zeros((H0, W0), bool)
    if gthr is not None and gst.any():
        ghost[gst] = np.linalg.norm(Lc[gst] - mV[gst], axis=1) > gthr
    occ_b = {}
    for k in np.unique(occ[baked]):
        if k >= 0: occ_b[order[k]] = int((baked & (occ == k)).sum())
    rec = dict(hidden=int(hidden.sum()), exposed=int(exposed.sum()), baked=int(baked.sum()), foreign=int(fr_.sum()),
               fringe=int(fring.sum()), fringe_baked_frac=round(float(fring.sum()) / max(int(fr_exp.sum()), 1), 3),
               ghost=int(ghost.sum()), ghost_thr=None if gthr is None else round(gthr, 1), frames_w_ghost=int(cnt[ghost].sum()),
               baked_frac=round(float(baked.sum()) / max(int(exposed.sum()), 1), 3), frames_w=int(cnt[baked].sum()),
               frames_w_foreign=int(cnt[fr_].sum()), pal_thr=None if thr is None else round(thr, 2),
               occ=dict(sorted(occ_b.items(), key=lambda kv: -kv[1])))
    out['parts'][pid] = rec
    for k in tot: tot[k] += rec[k]
    if a.mask_dir:
        os.makedirs(a.mask_dir, exist_ok=True)
        vz = np.zeros((H0, W0, 3), np.uint8); vz[exposed] = (90, 90, 90); vz[baked] = (0, 200, 255); vz[fr_] = (0, 0, 255); vz[ghost] = (255, 0, 255)
        cv2.imwrite(os.path.join(a.mask_dir, f'{pid}.png'), vz)
        np.savez_compressed(os.path.join(a.mask_dir, f'{pid}.npz'), baked=baked, ghost=ghost, fringe=fring, front=front, foreign=fr_, exposed=exposed, count=cnt)
    print(f"{pid:18s} hid {rec['hidden']:6d} exp {rec['exposed']:5d} baked {rec['baked']:5d} ({rec['baked_frac']:.2f}) fringe {rec['fringe']:4d}({rec['fringe_baked_frac']:.2f}) ghost {rec['ghost']:4d}/thr{rec['ghost_thr']} gw {rec['frames_w_ghost']:6d} foreign {rec['foreign']:5d} fw {rec['frames_w_foreign']:6d} occ {list(rec['occ'].items())[:3]}")
out['total'] = tot; print('TOTAL', tot)
if a.json: json.dump(out, open(a.json, 'w'), indent=1, ensure_ascii=False)
