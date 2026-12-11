#!/usr/bin/env python3
"""chunk395 (x):AC5b_ut —— AC5b 小曝光 tile(<60px,v53 共 6235px ≈12%)不判的盲區退路。

AC5b(s4_lp_step)只判曝光 ≥60px 的 16px tile;細條狀曝光(遮擋件邊緣的帶)全落在小 tile → 靜默不判。
本閘把每件「未分 tile 曝光 U」合併成件級判:
  S_U = U 內硬階梯像素數(hard_steps,同 AC5b 參數 t4 r3 run4,在整件影像上算)。
  形狀匹配 null:每個 untiled tile 的曝光形狀 m_i,隨機平移到「m_i 全落在本件 V(且離 V 外緣 ≥ --inset)」的位置數 S → 抽樣;
  件級 null = Σ_i 抽樣(Monte Carlo --mc 次)→ th = max(--nmin, p(--pct))。另 tile 級:單 tile 計數 ≥ max(4, 該形狀 null p99.5) 記 hit。
  AC5b_ut = 每件 S_U ≤ th(件級)且 hit tile 相連群 ≤ --gate。
--calib:正 = 在 U 最大的小 tile 群上貼同件 V 他處方塊(B6/B8,ΔLab 4–12,硬邊,只寫 U 像素)→ 件級/tile 級召回;
         負 = 把 U 形狀整組平移到 V(偽 H)量 S_U → 假陽性率(留一:null 不用該平移)。
python tools/mesh_gen/s4_untiled_step.py <layers> <work> --exp-cache d [--calib] [--json out]
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_lp_step import hard_steps, tile_counts  # noqa: E402


def small_tiles(ex, T, minpx):
    ys, xs = np.nonzero(ex); out = {}
    if not len(ys): return out
    tid = (ys // T) * 10000 + (xs // T)
    for t in np.unique(tid):
        s = tid == t
        if s.sum() >= minpx: continue
        out[(int(t // 10000), int(t % 10000))] = (ys[s], xs[s])
    return out


def shape_null(S, Vin, ys, xs, rng, k):
    """把形狀 (ys,xs) 平移到 Vin 內的隨機錨點,回傳 k 個計數(找不到就 None)。"""
    oy, ox = ys - ys.min(), xs - xs.min(); hh, ww = oy.max() + 1, ox.max() + 1
    H, W = Vin.shape; vy, vx = np.nonzero(Vin[:H - hh, :W - ww]) if H > hh and W > ww else (np.array([]), np.array([]))
    if not len(vy): return None
    out = []; tries = 0
    while len(out) < k and tries < k * 20:
        tries += 1; j = rng.integers(len(vy)); y0, x0 = vy[j], vx[j]
        if not Vin[y0 + oy, x0 + ox].all(): continue
        out.append(int(S[y0 + oy, x0 + ox].sum()))
    return np.array(out) if len(out) >= max(10, k // 4) else None


def judge(S, U, Vin, T, minpx, rng, a, skip_anchor=None):
    tiles = small_tiles(U, T, minpx)
    if not tiles: return None
    cnts, nulls, keys = [], [], []
    for key, (ys, xs) in tiles.items():
        nl = shape_null(S, Vin, ys, xs, rng, a.k)
        c = int(S[ys, xs].sum())
        if nl is None: nl = np.zeros(1, int)
        cnts.append(c); nulls.append(nl); keys.append(key)
    mc = np.zeros(a.mc)
    for nl in nulls: mc += nl[rng.integers(len(nl), size=a.mc)]
    SU = int(sum(cnts)); th = max(a.nmin, float(np.percentile(mc, a.pct)))
    hits = {keys[i] for i in range(len(keys)) if cnts[i] >= max(4, np.percentile(nulls[i], 99.5)) and cnts[i] > 0}
    best, seen = 0, set()
    for k0 in hits:
        if k0 in seen: continue
        st, n = [k0], 0; seen.add(k0)
        while st:
            y, x = st.pop(); n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (y + dy, x + dx)
                    if q in hits and q not in seen: seen.add(q); st.append(q)
        best = max(best, n)
    return {'S_U': SU, 'th': round(th, 1), 'null_mean': round(float(mc.mean()), 2), 'untiled_px': int(U.sum()), 'n_tiles': len(keys),
            'hit_tiles': len(hits), 'max_group': best, 'no_null_tiles': int(sum(len(n) == 1 for n in nulls)),
            'ok': bool(SU <= th and best <= a.gate), 'tiles': tiles}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--tile', type=int, default=16); ap.add_argument('--minpx', type=int, default=60)
    ap.add_argument('--inset', type=int, default=2); ap.add_argument('--k', type=int, default=200); ap.add_argument('--mc', type=int, default=4000)
    ap.add_argument('--pct', type=float, default=99.0); ap.add_argument('--nmin', type=int, default=6); ap.add_argument('--gate', type=int, default=2)
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--n', type=int, default=40)
    ap.add_argument('--json'); ap.add_argument('--key', default='AC5b_ut')
    a = ap.parse_args(); T = a.tile
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); res = {}; cal = {}; skipped = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, _, hid, V, cnt = wf.slot_data(A_, p, None, tmp); ex = cnt > 0
        if not ex.any(): continue
        bgr = np.ascontiguousarray(C[:, :, :3]); al = C[:, :, 3] >= 128
        S = hard_steps(bgr, al)
        Vin = cv2.erode(V.astype(np.uint8), np.ones((2 * a.inset + 1,) * 2, np.uint8)) > 0 if a.inset else V
        tiles_all = small_tiles(ex, T, a.minpx); U = np.zeros(V.shape, bool)
        for ys, xs in tiles_all.values(): U[ys, xs] = True
        if not U.any(): continue
        rng = np.random.default_rng(zlib.crc32(sid.encode()))
        if Vin.sum() < 200: skipped[sid] = {'V': int(V.sum()), 'untiled': int(U.sum())}; continue
        r = judge(S, U, Vin, T, a.minpx, rng, a)
        r.pop('tiles'); res[sid] = r
        if a.calib:
            Lf = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32) * np.array([100 / 255., 1, 1], np.float32), (0, 0), 3)
            sy, sx = np.nonzero(cv2.erode(V.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0)
            tk = sorted(tiles_all, key=lambda k: -len(tiles_all[k][0]))
            pos = {}; neg = []
            for it in range(a.n):
                # 正:挑一個 untiled tile(大到小輪流),以其曝光質心貼 B 方塊(只寫 U 像素)
                key = tk[it % len(tk)]; ys, xs = tiles_all[key]; cy, cx = int(np.median(ys)), int(np.median(xs))
                for B in (6, 8):
                    if not len(sy): break
                    src = None; m0 = Lf[cy, cx]
                    for j in rng.choice(len(sy), min(300, len(sy)), replace=False):
                        if abs(int(sy[j]) - cy) + abs(int(sx[j]) - cx) < 2 * B: continue
                        if 4 <= np.linalg.norm(Lf[sy[j], sx[j]] - m0) <= 12: src = (int(sy[j]) - B // 2, int(sx[j]) - B // 2); break
                    if src is None: continue
                    y0, x0 = cy - B // 2, cx - B // 2
                    if y0 < 0 or x0 < 0 or y0 + B > V.shape[0] or x0 + B > V.shape[1] or src[0] < 0 or src[1] < 0 or src[0] + B > V.shape[0] or src[1] + B > V.shape[1]: continue
                    img = bgr.copy(); w = U[y0:y0 + B, x0:x0 + B]
                    img[y0:y0 + B, x0:x0 + B][w] = bgr[src[0]:src[0] + B, src[1]:src[1] + B][w]
                    S2 = S.copy(); win = (slice(max(0, y0 - 8), y0 + B + 8), slice(max(0, x0 - 8), x0 + B + 8))
                    S2[win] = hard_steps(img[win], al[win])
                    r2 = judge(S2, U, Vin, T, a.minpx, np.random.default_rng(it), a)
                    pos.setdefault(f'B{B}', []).append(not r2['ok'])
                # 負:U 整組平移到 V(偽 H)
                dy, dx = rng.integers(-60, 61, 2)
                Uy, Ux = np.nonzero(U); Ny, Nx = Uy + dy, Ux + dx
                okb = (Ny >= 0) & (Nx >= 0) & (Ny < V.shape[0]) & (Nx < V.shape[1])
                if okb.mean() < 0.95: continue
                Ny, Nx = Ny[okb], Nx[okb]
                if not Vin[Ny, Nx].all(): continue
                Un = np.zeros(V.shape, bool); Un[Ny, Nx] = True
                Vloo = Vin & ~cv2.dilate(Un.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
                r3 = judge(S, Un, Vloo, T, 1 << 30, np.random.default_rng(1000 + it), a)
                if r3: neg.append(not r3['ok'])
            cal[sid] = {'n_neg': len(neg), 'fp': round(float(np.mean(neg)), 3) if neg else None,
                        **{k: round(float(np.mean(v)), 3) for k, v in pos.items()}, 'n_pos': {k: len(v) for k, v in pos.items()}}
    worst = max(res, key=lambda s: (not res[s]['ok'], res[s]['S_U'] / max(res[s]['th'], 1))) if res else None
    out = {a.key: all(r['ok'] for r in res.values()), 'worst': worst, 'worst_ratio': round(res[worst]['S_U'] / max(res[worst]['th'], 1), 3) if worst else None,
           'sum_S_U': sum(r['S_U'] for r in res.values()), 'sum_untiled': sum(r['untiled_px'] for r in res.values()),
           'sum_no_null_tiles': sum(r['no_null_tiles'] for r in res.values()), 'skipped_parts': skipped, 'slots': res}
    if cal: out['calib'] = cal
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ('slots', 'calib')}))
    for s, r in res.items():
        print(f"  {s:16s} U {r['untiled_px']:5d}/{r['n_tiles']:3d} S_U {r['S_U']:4d} th {r['th']:6.1f} μ0 {r['null_mean']:5.2f} hit {r['hit_tiles']} grp {r['max_group']} nonull {r['no_null_tiles']} {'OK' if r['ok'] else 'FAIL'}"
              + (f"  calib {cal[s]}" if s in cal else ''))


if __name__ == '__main__':
    main()
