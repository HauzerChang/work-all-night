#!/usr/bin/env python3
"""chunk425 (i2b):同材質烤入「蓋件輪廓平行細線」偵測(AC5r,報告項)。

背景:AC5g(方向場)對 boot 類皮革近盲(boot_right←boot_left tile 召回 0.14、≤45° 錯向漏)。
同材質靴疊靴真正可見的幽靈是:後件 H 內、貼蓋件輪廓 Γ 的一條**平行亮/暗細線**(前件輪廓亮邊被烤進後件,
v71 Arm_Sway f21 boot_right x≈287 雙邊亮線)。AC5e(剖面均值 ridge)null p99 太寬(召回 0.12–0.23)。

判據(chunk425 r1 Hessian 版 / r2 near−deep 版 = 負結果,見 knowledge/s4-ac5r-seam-line.md):
  L = Lab L(0–100;α 外以最近 α 內像素填,避免剪影邊)。Γ = front 邊界 ∩ α 侵蝕 2px;n = Γ 法線(+ = 指向 V)。
  每個 Γ 像素沿法線取剖面,對中心 tc(+ = H 側)算**對稱細線響應** r(tc) = sgn·min(|c−c₋₂|,|c−c₊₂|)(兩側同號才算)/(½(c+side)+K)
  (相對對比:暗皮革 L≈3 上 ΔL 3 的 1px 亮邊也可見;對稱 → 補料/原件接縫的「階梯」響應 0)。
  tile(T=24px,依 Γ 像素分):on = max|median r(tc∈{0,.5,1})|(線貼 Γ 且沿 Γ 連續);off = max|median r(|tc|∈3..6)|(同 tile 自身基線)。
  score = on − off(**位置自基線**:天然平行紋理不只出現在 Γ 上)。
  測試 tile:Γ 像素 H 側 t∈[0,6] ≥70% 在 ale∩front∩exposed(四動畫曝光聯集)的 ≥ --minpx 個。
  null:同一條 Γ 平移進本件 V(12–64px × 24 向,±10px 剖面全在 V)→ 同法 score;thr = max(--floor .05, p99)。
  AC5r(每件 n_test ≥5):rate ≤ max(.10, 3×null, 1/n_test)(單一孤立 tile 永遠容許)∧ 最大相連群 ≤ 2。
--calib(在本件測試 Γ 上):on±dl = H 側 t∈{0,.5} 合成細線(正);off4±dl = 同線移到 t=4(位置特異負對照);
  vcopy = H 帶 t∈[0,8] 換本件 V 平移紋理(真實補料型負對照);noise σ .75/1.5/3 × 3 seed;orig = H 帶換回原圖(蓋件抄入)。

python tools/mesh_gen/s4_ridge_ghost.py <layers> --mask-dir <bake_census masks> [--parts a,b] [--json] [--png] [--calib]
"""
import argparse, json, os
import cv2, numpy as np

W0, H0 = 460, 898


def canvas(layers, p):
    im = cv2.imread(os.path.join(layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0, 4), np.uint8); c[y:y + h, x:x + w] = im; return c


def Lfill(bgr, al):
    L = cv2.cvtColor(np.ascontiguousarray(bgr), cv2.COLOR_BGR2Lab)[..., 0].astype(np.float32) * (100 / 255)
    if (~al).any():
        _, lab = cv2.distanceTransformWithLabels((~al).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(al); idx = np.zeros(lab.max() + 1, np.int64); idx[lab[ys, xs]] = np.arange(len(ys))
        L = L[ys[idx[lab]], xs[idx[lab]]]
    return L


def hess(L, s):
    Lb = cv2.GaussianBlur(L, (0, 0), s)
    return (cv2.Sobel(Lb, cv2.CV_32F, 2, 0, ksize=3), cv2.Sobel(Lb, cv2.CV_32F, 1, 1, ksize=3), cv2.Sobel(Lb, cv2.CV_32F, 0, 2, ksize=3))


def normal(front):
    f = front.astype(np.uint8)
    sd = cv2.distanceTransform(1 - f, cv2.DIST_L2, 5) - cv2.distanceTransform(f, cv2.DIST_L2, 5)
    sd = cv2.GaussianBlur(sd.astype(np.float32), (0, 0), 2.0)
    gy, gx = np.gradient(sd); nr = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
    return gx / nr, gy / nr  # 指向 front 外(V 側)


def ridge(Hs, nx, ny, s):
    xx, xy, yy = Hs; tx, ty = -ny, nx
    Lnn = nx * nx * xx + 2 * nx * ny * xy + ny * ny * yy
    Ltt = tx * tx * xx + 2 * tx * ty * xy + ty * ty * yy
    return (s * s) * np.maximum(0, np.abs(Lnn) - np.abs(Ltt)), Lnn


def samp(img, X, Y, order=cv2.INTER_LINEAR):
    return cv2.remap(img, X.astype(np.float32), Y.astype(np.float32), order, borderValue=0)


def tile_scores(m, ys, xs, ok, T, minpx):
    tid = (ys // T) * 10000 + (xs // T); out = {}
    for t in np.unique(tid[ok]):
        s = ok & (tid == t)
        if s.sum() < minpx: continue
        out[(int(t // 10000), int(t % 10000))] = float(np.median(m[s]))
    return out


def groups(cells):
    S = set(cells); seen = set(); best = 0
    for c in S:
        if c in seen: continue
        st = [c]; seen.add(c); n = 0
        while st:
            q = st.pop(); n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    r = (q[0] + dy, q[1] + dx)
                    if r in S and r not in seen: seen.add(r); st.append(r)
        best = max(best, n)
    return best


TC = [-5, -4, -3, 0, 0.5, 1, 3, 4, 5, 6]


def seam_resp(L, ys, xs, nx, ny, K):
    """每個 Γ 像素、每個中心 tc(+ = H 側)的相對對稱細線響應 sgn·min(|c−c₋₂|,|c−c₊₂|)(兩側同號)/ (½(c+side)+K)。"""
    ts = np.arange(-8, 9, 0.5); X = xs[:, None] - nx[:, None] * ts; Y = ys[:, None] - ny[:, None] * ts
    Pr = samp(L, X, Y); i = lambda t: int(round((t + 8) / 0.5)); out = {}
    for tc in TC:
        c = Pr[:, i(tc)]; l1 = Pr[:, i(tc - 2)]; l2 = Pr[:, i(tc + 2)]; side = 0.5 * (l1 + l2)
        d1 = c - l1; d2 = c - l2
        # chunk425 r4:對稱細線響應(兩側同號才算,取小者)→ 階梯(補料/原件接縫)響應 0;舊版 c−½(l1+l2) 對階梯有半幅響應(vcopy 誤報 11–16)
        lin = np.where(d1 * d2 > 0, np.sign(d1) * np.minimum(np.abs(d1), np.abs(d2)), 0.0)
        out[tc] = lin / (0.5 * (c + side) + K)
    return out


def seam_tiles(R, ys, xs, ok, T, minpx):
    """tile 分數 = on − off:on = max|median r(t∈{0,.5,1})|(線貼 Γ 且沿 Γ 連續 → 中位數),
    off = max|median r(|t|≥3)|(同 tile 自身離 Γ 3–6px 的同特徵 = 自帶基線;天然平行紋理不只出現在 Γ 上)。"""
    tid = (ys // T) * 10000 + (xs // T); out = {}
    for t in np.unique(tid[ok]):
        s = ok & (tid == t)
        if s.sum() < minpx: continue
        md = {tc: float(np.median(R[tc][s])) for tc in TC}
        on_t = max((0, 0.5, 1), key=lambda q: abs(md[q])); off = max(abs(md[q]) for q in TC if abs(q) >= 3)
        out[(int(t // 10000), int(t % 10000))] = (abs(md[on_t]) - off, md[on_t])
    return out


def gamma(mk, al, aerode):
    ale = cv2.erode(al.astype(np.uint8), np.ones((2 * aerode + 1,) * 2, np.uint8)) > 0
    nxg, nyg = normal(mk['front']); f8 = mk['front'].astype(np.uint8)
    G = mk['front'] & (cv2.erode(f8, np.ones((3, 3), np.uint8)) == 0) & ale
    ys, xs = np.nonzero(G)
    return ale, nxg, nyg, ys, xs, nxg[ys, xs], nyg[ys, xs]


def analyse(pid, C, mk, a, src=None, rng=None):
    al = C[..., 3] >= 128
    ale, nxg, nyg, ys, xs, nx, ny = gamma(mk, al, a.aerode)
    V = ale & ~mk['front']
    if V.sum() < 400 or len(ys) < 40: return None
    L = Lfill(C[..., :3], al)
    tt = np.arange(0, float(a.okh_t))
    okH = samp((ale & mk['front'] & mk['exposed']).astype(np.float32), xs[:, None] - nx[:, None] * tt, ys[:, None] - ny[:, None] * tt, cv2.INTER_NEAREST).mean(1) >= a.okh_frac
    tiles = seam_tiles(seam_resp(L, ys, xs, nx, ny, a.K), ys, xs, okH, a.T, a.minpx)
    # null:Γ 平移進本件 V(整條 ±10px 剖面在 V)
    nulls = []; Vf = V.astype(np.float32); tn = np.arange(-10, 11.0)
    for dd in (12, 18, 24, 32, 40, 52, 64):
        for th in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            y2 = ys + dd * np.sin(th); x2 = xs + dd * np.cos(th)
            ok2 = samp(Vf, x2[:, None] - nx[:, None] * tn, y2[:, None] - ny[:, None] * tn, cv2.INTER_NEAREST).mean(1) >= 0.95
            if ok2.sum() < a.minpx: continue
            nulls += [q[0] for q in seam_tiles(seam_resp(L, y2, x2, nx, ny, a.K), np.round(y2).astype(int), np.round(x2).astype(int), ok2, a.T, a.minpx).values()]
    nulls = np.array(nulls)
    if len(nulls) < 30: return dict(n_null=int(len(nulls)), n_test=len(tiles), skip='null<30')
    thr = max(a.floor, float(np.percentile(nulls, a.pct))); nrate = float((nulls > thr).mean())
    flag = [k for k, v in tiles.items() if v[0] > thr]
    rate = len(flag) / max(1, len(tiles)); grp = groups(flag)
    lim = max(a.lim_floor, 3 * nrate, 1.01 / max(1, len(tiles)))  # 單一孤立 tile 永遠容許(小件 9 tile 時 1 tile = 11%;chunk425 r3 雜訊 σ3 單 tile 誤報)
    r = dict(n_gamma=int(len(ys)), n_test=len(tiles), n_null=int(len(nulls)), thr=round(thr, 3), null_p50=round(float(np.median(nulls)), 3),
             null_rate=round(nrate, 4), flag=len(flag), rate=round(rate, 3), group=grp, lim=round(lim, 3),
             pass_=bool(len(tiles) < a.min_tiles or (rate <= lim and grp <= a.max_group)),
             flag_tiles=[[k[1] * a.T, k[0] * a.T, round(tiles[k][0], 3), round(tiles[k][1], 3)] for k in sorted(flag)],
             top=sorted([[round(v[0], 3), k[1] * a.T, k[0] * a.T] for k, v in tiles.items()], reverse=True)[:6])
    if a.calib:
        rec = {}
        def band(tlist):
            b = np.zeros((H0, W0), bool)
            for t in tlist:
                xi = np.clip(np.round(xs - nx * t).astype(int), 0, W0 - 1); yi = np.clip(np.round(ys - ny * t).astype(int), 0, H0 - 1)
                b[yi[okH], xi[okH]] = True
            return b & mk['front'] & al
        Lab0 = cv2.cvtColor(np.ascontiguousarray(C[..., :3]), cv2.COLOR_BGR2Lab).astype(np.float32)
        def withL(m, d=None, noise=None):
            Lb = Lab0.copy()
            if d is not None: Lb[..., 0][m] = np.clip(Lb[..., 0][m] * (1 + d), 0, 255) if a.rel else np.clip(Lb[..., 0][m] + d * 2.55, 0, 255)
            if noise is not None: Lb[..., 0][m] = np.clip(Lb[..., 0][m] + noise[m], 0, 255)
            C2 = C.copy(); C2[..., :3] = cv2.cvtColor(Lb.astype(np.uint8), cv2.COLOR_Lab2BGR); return C2
        rng = np.random.default_rng(0)
        Hm = ale & mk['front'] & mk['exposed']
        cases = {}
        for dl in a.dls:
            cases[f'on{dl:+g}'] = withL(band([0, 0.5]), dl)       # 正:貼 Γ 細線
            cases[f'off4{dl:+g}'] = withL(band([4, 4.5]), dl)     # 負:離 Γ 4px 平行線(位置特異性)
        # 負(真實補料型):H 側 t∈[0,8] 帶換成本件 V 平移紋理(同件可見區天然紋理;多組平移)
        bH = band(np.arange(0, 8.01, 0.5)); vy, vx = np.nonzero(bH); nv = 0
        for dd in (16, 24, 32, 40, 52, 64):
            for th in np.linspace(0, 2 * np.pi, 16, endpoint=False):
                sy = np.clip(np.round(vy + dd * np.sin(th)).astype(int), 0, H0 - 1); sx = np.clip(np.round(vx + dd * np.cos(th)).astype(int), 0, W0 - 1)
                okv = V[sy, sx]
                if okv.mean() < 0.6 or nv >= 4: continue
                C2 = C.copy(); C2[vy[okv], vx[okv], :3] = C[sy[okv], sx[okv], :3]; cases[f'vcopy{dd}_{int(np.degrees(th))}'] = C2; nv += 1
        for sd in (0, 1, 2):
            for sg_ in (0.75, 1.5, 3):
                cases[f'noise{sg_:g}_s{sd}'] = withL(Hm, noise=np.random.default_rng(sd).normal(0, sg_ * 2.55, Hm.shape).astype(np.float32))
        if src is not None:
            C2 = C.copy(); b = band(np.arange(0, 8.01, 0.5)); C2[..., :3][b] = src[b]; cases['orig'] = C2
            # chunk426:真實機制正對照 —— 只把原圖在 Γ 上(t∈{0,.5})的蓋件輪廓像素烤進 H(= v71 boot 雙邊亮線成因)
            C2 = C.copy(); b = band([0, 0.5]); C2[..., :3][b] = src[b]; cases['edge'] = C2
        for k, C2 in cases.items():
            t2 = seam_tiles(seam_resp(Lfill(C2[..., :3], al), ys, xs, nx, ny, a.K), ys, xs, okH, a.T, a.minpx)
            fl = [q for q, v in t2.items() if v[0] > thr]
            rec[k] = dict(rate=round(len(fl) / max(1, len(t2)), 3), new=len(set(fl) - set(flag)), nfl=len(fl), nt=len(t2), grp=groups(fl),
                          pass_=bool(len(t2) < a.min_tiles or (len(fl) / max(1, len(t2)) <= max(a.lim_floor, 3 * nrate, 1.01 / max(1, len(t2))) and groups(fl) <= a.max_group)))
        r['calib'] = rec
    return r


def pool_judge(sm, a):
    """chunk426 (i2h):小件合池。各件用自己的 V 平移 null thr 判 tile;合池 rate = Σflag/Σtile,
    null 率 = tile 數加權的各件 null_rate;判 rate ≤ max(lim_floor, 3×null, 1.01/n) ∧ 單件旗標 ≤ pool_max_part ∧ 單件群 ≤ max_group。
    n 合池 < min_tiles → 不判(pass)。calib 依案型(on±/off4±/noise*/vcopy 依序號)合池。"""
    def judge(nfl, nt, nr, grp, mx):
        lim = max(a.lim_floor, 3 * nr, 1.01 / max(1, nt))
        return bool(nt < a.min_tiles or (nfl / max(1, nt) <= lim and mx <= a.pool_max_part and grp <= a.max_group)), round(lim, 3)
    n = sum(r['n_test'] for r in sm.values()); nf = sum(r['flag'] for r in sm.values())
    nr = sum(r['null_rate'] * r['n_test'] for r in sm.values()) / max(1, n)
    mx = max([r['flag'] for r in sm.values()] or [0]); grp = max([r['group'] for r in sm.values()] or [0])
    ok, lim = judge(nf, n, nr, grp, mx)
    out = dict(pass_=ok, n_parts=len(sm), n_test=n, flag=nf, rate=round(nf / max(1, n), 3), null_rate=round(nr, 4), lim=lim, max_part=mx, group=grp,
               per_part={k: [r['n_test'], r['flag'], r['thr']] for k, r in sm.items()})
    if any('calib' in r for r in sm.values()):
        keyf = lambda k: k.split('_')[0] if k.startswith('noise') is False and not k.startswith('vcopy') else k
        agg = {}
        for pid, r in sm.items():
            vi = 0
            for k, c in r.get('calib', {}).items():
                kk = f'vcopy#{vi}' if k.startswith('vcopy') else k
                if k.startswith('vcopy'): vi += 1
                g = agg.setdefault(kk, [0, 0, 0, 0, 0])
                g[0] += c['nfl']; g[1] += c['nt']; g[2] = max(g[2], c['nfl']); g[3] = max(g[3], c['grp']); g[4] += 1
        out['calib'] = {k: dict(rate=round(g[0] / max(1, g[1]), 3), nfl=g[0], nt=g[1], max_part=g[2], parts=g[4], pass_=judge(g[0], g[1], nr, g[3], g[2])[0]) for k, g in agg.items()}
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('--mask-dir', required=True)
    ap.add_argument('--parts', default=''); ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--calib', action='store_true')
    ap.add_argument('--T', type=int, default=24); ap.add_argument('--minpx', type=int, default=6)
    ap.add_argument('--K', type=float, default=3.0, help='相對對比分母常數(L 0–100):暗皮革 ΔL 3 也可見')
    ap.add_argument('--aerode', type=int, default=2); ap.add_argument('--floor', type=float, default=0.05); ap.add_argument('--pct', type=float, default=99)
    ap.add_argument('--lim-floor', type=float, default=0.10); ap.add_argument('--max-group', type=int, default=2); ap.add_argument('--min-tiles', type=int, default=5)
    ap.add_argument('--dls', type=float, nargs='+', default=[4, -4, 8, -8], help='calib 合成細線 ΔL(--rel 時為倍率)')
    ap.add_argument('--rel', action='store_true')
    ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
    ap.add_argument('--okh-t', type=int, default=7, help='測試 tile 曝光窗:H 側 t∈[0,okh_t) 取樣')
    ap.add_argument('--okh-frac', type=float, default=0.7)
    ap.add_argument('--pool-small', action='store_true', help='chunk426 (i2h):n_test<min_tiles 的小件改用 --pool-T/--pool-okh-* 重算後合池判定(AC5r_small)')
    ap.add_argument('--pool-T', type=int, default=12); ap.add_argument('--pool-minpx', type=int, default=3)
    ap.add_argument('--pool-okh-t', type=int, default=3); ap.add_argument('--pool-okh-frac', type=float, default=0.67)
    ap.add_argument('--pool-pct', type=float, default=99); ap.add_argument('--pool-max-part', type=int, default=1, help='合池:單件旗標 tile 上限(>此值即 ❌)')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = {p['id']: p for p in man['parts']}
    parts = a.parts.split(',') if a.parts else [p['id'] for p in man['parts'] if p['z'] > 0]
    src = cv2.imread(a.src) if (a.calib or a.png) else None
    res = {}; vis = src.copy() if a.png else None
    for pid in parts:
        f = os.path.join(a.mask_dir, f'{pid}.npz')
        if not os.path.exists(f): continue
        r = analyse(pid, canvas(a.layers, P[pid]), dict(np.load(f)), a, src)
        if r is None: continue
        res[pid] = r
        if vis is not None:
            for x, y, *_ in r.get('flag_tiles', []): cv2.rectangle(vis, (x, y), (x + a.T - 1, y + a.T - 1), (0, 0, 255), 1)
    J = {k: r for k, r in res.items() if 'pass_' in r and r['n_test'] >= 5}
    pool = None
    if a.pool_small:
        import copy
        b = copy.copy(a); b.T, b.minpx, b.okh_t, b.okh_frac, b.pct = a.pool_T, a.pool_minpx, a.pool_okh_t, a.pool_okh_frac, a.pool_pct
        sm = {}
        for pid in [k for k in res if k not in J]:
            r = analyse(pid, canvas(a.layers, P[pid]), dict(np.load(os.path.join(a.mask_dir, f'{pid}.npz'))), b, src)
            if r is not None and 'pass_' in r and r['n_test'] > 0: sm[pid] = r
        pool = pool_judge(sm, a)
        if vis is not None:
            for r in sm.values():
                for x, y, *_ in r.get('flag_tiles', []): cv2.rectangle(vis, (x, y), (x + a.pool_T - 1, y + a.pool_T - 1), (0, 255, 255), 1)
    worst = max(J, key=lambda k: (not J[k]['pass_'], J[k]['rate'] / J[k]['lim'])) if J else None
    out = {'AC5r': all(r['pass_'] for r in J.values()), 'worst': worst, 'worst_rate': J[worst]['rate'] if worst else 0,
           'worst_group': J[worst]['group'] if worst else 0, 'n_judged': len(J), 'sum_flag': sum(r['flag'] for r in J.values()), 'parts': res}
    if pool is not None: out['AC5r_small'] = pool['pass_']; out['small'] = pool
    if a.json: json.dump(out, open(a.json, 'w'), indent=1, ensure_ascii=False)
    if vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k != 'parts'}))
    for k, r in res.items(): print(f"{k:18s}", {kk: vv for kk, vv in r.items() if kk != 'flag_tiles'})


if __name__ == '__main__':
    main()
