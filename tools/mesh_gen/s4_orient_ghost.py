#!/usr/bin/env python3
"""chunk421 (i2):同材質烤入「結構」偵測 —— 方向場異常閘(AC5g,報告項)。

背景:s4_bake_census 的 foreign(色票)對同材質遮擋近盲(boot_right←boot_left 召回 0.035、tails←紗袖 0.094)。
同材質的幽靈不是「顏色錯」而是「紋理方向錯」:靴疊靴時被烤進後靴 H 的是前靴的皮革摺線 / 輪廓亮邊,
方向沿前靴軸(左上→右下),後靴自己的結構沿後靴軸(右上→左下)。

判據(16px→T px tile,Lab L 結構張量 σg=1):
  tile θ(梯度主方向,0–180°)、coh = |ΣJ|/ΣE(0–1,方向一致性)。
  P 的期望方向場 ref(y,x) = 本件 V tile 的 coh 加權倍角平均(高斯 σ=--sigma,排除 d < --dex 的鄰近 tile),
  Rref = 倍角平均向量長度(期望方向本身是否明確;< --rmin 視為不可判 → 不計)。
  Δθ = |θ_tile − θ_ref|(0–90°)。
  null = V tile 用同樣的排除鄰域 ref → Δθ 分布;thr = max(--floor, p95)。
  測試 = 曝光 H tile(exposed ∩ alpha ∩ front ≥ minpx);flag = coh ≥ cmin ∧ Rref ≥ rmin ∧ Δθ > thr。
  AC5g(每件,可判測試 tile ≥5):rate ≤ max(0.10, 2×null_rate) ∧ 最大相連群 ≤ 3。
  attribution:flag tile 的 θ 與「蓋件(top occluder)自己在同位置的 θ」差 < thr → O-like(= 烤入蓋件結構)。
--calib:正對照 (p1) 蓋件可見 tile 的 θ 對 P 期望場(在 P 的 V tile 位置)→ 召回;(p2) P 的 V tile 旋轉 α(15/30/45/90°)→ 召回曲線。

python tools/mesh_gen/s4_orient_ghost.py <layers> <animdir> --mask-dir <bake_census mask dir> [--parts a,b] [--json] [--png] [--calib]
  animdir:取 spine/jiuwei.json(draw order)與 fr/slots/setup_<slot>.png(蓋件 α)。
"""
import argparse, json, os
import cv2, numpy as np

W0, H0 = 460, 898


def canvas(layers, p):
    im = cv2.imread(os.path.join(layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0, 4), np.uint8); c[y:y + h, x:x + w] = im; return c


def tensor(c, sg=1.0):
    L = cv2.cvtColor(np.ascontiguousarray(c[..., :3]), cv2.COLOR_BGR2Lab)[..., 0].astype(np.float32)
    L = cv2.GaussianBlur(L, (0, 0), sg)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3)
    return gx * gx - gy * gy, 2 * gx * gy, gx * gx + gy * gy


def tile_feats(mask, J, T, minpx):
    a, b, e = J; out = {}
    for ty in range(0, H0, T):
        for tx in range(0, W0, T):
            s = mask[ty:ty + T, tx:tx + T]
            if s.sum() < minpx: continue
            A = float(a[ty:ty + T, tx:tx + T][s].sum()); B = float(b[ty:ty + T, tx:tx + T][s].sum()); E = float(e[ty:ty + T, tx:tx + T][s].sum()) + 1e-6
            out[(ty // T, tx // T)] = (A / E, B / E)  # 倍角單位向量 × coh
    return out


def ang(v):
    return (np.degrees(0.5 * np.arctan2(v[1], v[0]))) % 180


def dang(a, b):
    d = abs(a - b) % 180; return min(d, 180 - d)


class Ref:
    def __init__(self, vt, T, sigma, dex, cmin):
        ks = [k for k, v in vt.items() if np.hypot(*v) >= cmin]
        self.P = np.array([[k[0] * T + T / 2, k[1] * T + T / 2] for k in ks], np.float32).reshape(-1, 2)
        self.V = np.array([vt[k] for k in ks], np.float32).reshape(-1, 2)
        self.s2 = 2 * sigma * sigma; self.dex = dex

    def at(self, y, x, dex=None, robust=0.0):
        if not len(self.P): return None, 0.0
        d2 = (self.P[:, 0] - y) ** 2 + (self.P[:, 1] - x) ** 2
        w = np.exp(-d2 / self.s2) * (d2 >= (self.dex if dex is None else dex) ** 2)
        if w.sum() < 1e-3: return None, 0.0
        if robust > 0:  # chunk438:一次重加權 —— 與初估方向差 > robust° 的參照 tile 權重歸零(抑制鄰近異常塊污染)
            m0, _ = self.at(y, x, dex)
            if m0 is not None:
                th = np.degrees(0.5 * np.arctan2(self.V[:, 1], self.V[:, 0])) % 180; t0 = ang(m0)
                dd = np.abs(th - t0) % 180; dd = np.minimum(dd, 180 - dd); w = w * (dd <= robust)
                if w.sum() < 1e-3: return None, 0.0
        u = (self.V / np.maximum(np.linalg.norm(self.V, axis=1, keepdims=True), 1e-6))  # 方向單位(倍角)
        m = (w[:, None] * u * np.linalg.norm(self.V, axis=1, keepdims=True)).sum(0) / (w[:, None] * np.linalg.norm(self.V, axis=1, keepdims=True)).sum()
        return m, float(np.hypot(*m))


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


def analyse(pid, C, mk, occ_tile, occJ, a, rng):
    al = C[..., 3] >= 128; front = mk['front']; exposed = mk['exposed']; baked = mk['baked']
    # chunk421 r3:Sobel(σ1 + 3×3)在 α 邊會吃到透明像素 RGB → 件自身剪影主導 tile 方向;量測區侵蝕 --aerode px
    ale = cv2.erode(al.astype(np.uint8), np.ones((2 * a.aerode + 1,) * 2, np.uint8)) > 0 if a.aerode > 0 else al
    V = ale & ~front; J = tensor(C)
    vt = tile_feats(V, J, a.T, a.minpx)
    ref = Ref(vt, a.T, a.sigma, a.dex, a.cmin)
    # null(距離匹配):測試 tile 離最近 V ref tile 常比 V tile 彼此遠 → ref 外插更不準;
    # 依「最近 ref 距離」分箱,null 在各箱以同排除半徑 dex=箱下緣評估 → 每箱各自 thr。
    BINS = [a.dex, 30, 42, 60, 1e9]
    def bin_of(d):
        for i in range(len(BINS) - 1):
            if d < BINS[i + 1]: return i
        return len(BINS) - 2
    nds = {}
    for i in range(len(BINS) - 1):
        nd = []
        for k, v in vt.items():
            if np.hypot(*v) < a.cmin: continue
            m, R = ref.at(k[0] * a.T + a.T / 2, k[1] * a.T + a.T / 2, dex=BINS[i])
            if m is None or R < a.rmin: continue
            nd.append(dang(ang(v), ang(m)))
        nds[i] = np.array(nd)
    if len(nds[0]) < 10: return None
    thrs = {i: (max(a.floor, float(np.percentile(nd, 95))) if len(nd) >= 10 else None) for i, nd in nds.items()}
    nd = nds[0]; thr = thrs[0]; nrate = float((nd > thr).mean())
    def dnear(y, x):
        if not len(ref.P): return 1e9
        return float(np.sqrt(((ref.P[:, 0] - y) ** 2 + (ref.P[:, 1] - x) ** 2).min()))
    tt = tile_feats(exposed & ale & front, J, a.T, a.minpx)
    # chunk424 (i2f) --far-sigma:主 ref 無權重(離 V > ~90px,'noref')的深 H tile 改用寬 σ ref2;
    # null2 = V tile 在 ref2 下排除 d < --far-dex 的鄰域(模擬「遠離 V」外插)→ thr2 = max(floor, p95)
    ref2 = thr2 = None
    if a.far_sigma > 0:
        ref2 = Ref(vt, a.T, a.far_sigma, a.far_dex, a.cmin); nd2 = []
        for k, v in vt.items():
            if np.hypot(*v) < a.cmin: continue
            m2, R2 = ref2.at(k[0] * a.T + a.T / 2, k[1] * a.T + a.T / 2)
            if m2 is None or R2 < a.rmin: continue
            nd2.append(dang(ang(v), ang(m2)))
        if len(nd2) >= 10: thr2 = max(a.floor, float(np.percentile(nd2, 95)))
    bt = tile_feats(baked, J, a.T, a.minpx // 2)
    # chunk438 (i2g) --self-ref DEX:tier-1 不可判(noref/lowR)的 coh 曝光 H tile 改用「本件全 α(V∪H)tile 場」σ 同 tier-1、
    # 排除 d < DEX 的環帶參照(非 V 參照);null_s = V tile 在同一 self ref 下的 Δθ → thr_s = max(floor, p95)。只報告(r['self'])。
    sref = thr_s = None; srow = []; s_ok = 0; s_null = 0.0
    if a.self_ref > 0:
        at = tile_feats(ale, J, a.T, a.minpx); sref = Ref(at, a.T, a.sigma, a.self_ref, a.cmin); nds = []
        for k, v in vt.items():
            if np.hypot(*v) < a.cmin: continue
            ms, Rs = sref.at(k[0] * a.T + a.T / 2, k[1] * a.T + a.T / 2, robust=a.self_robust)
            if ms is None or Rs < a.rmin: continue
            nds.append(dang(ang(v), ang(ms)))
        if len(nds) >= 10:
            nds = np.array(nds); thr_s = max(a.floor, float(np.percentile(nds, 95))); s_null = float((nds > thr_s).mean())
    rows = []; flag = []; n_ok = 0; dump = []; n_far = 0; f_far = 0
    for k, v in tt.items():
        coh = float(np.hypot(*v)); y, x = k[0] * a.T + a.T / 2, k[1] * a.T + a.T / 2
        dn = max(a.dex, dnear(y, x)); bi = bin_of(dn); th_k = thrs.get(bi)
        m, R = ref.at(y, x, dex=BINS[bi] if a.match else None)
        if not a.match: th_k = thr
        tier = 1
        if m is None and thr2 is not None:
            m, R = ref2.at(y, x, dex=0); th_k = thr2; tier = 2
        if a.dump:  # chunk424 診斷:每個曝光 H tile 的判定狀態
            why = 'lowcoh' if coh < a.cmin else 'noref' if m is None else 'lowR' if R < a.rmin else 'nothr' if th_k is None else 'ok'
            dump.append([int(k[1] * a.T), int(k[0] * a.T), why, round(coh, 2), None if m is None else round(R, 2),
                         None if (m is None or why != 'ok') else round(dang(ang(v), ang(m)), 1), None if th_k is None else round(th_k, 1)])
        if thr_s is not None and coh >= a.cmin and (m is None or R < a.rmin):
            ms, Rs = sref.at(y, x, robust=a.self_robust)
            if ms is not None and Rs >= a.rmin:
                s_ok += 1; ds = dang(ang(v), ang(ms))
                if ds > thr_s: srow.append([int(k[1] * a.T), int(k[0] * a.T), round(ds, 1), round(thr_s, 1), int(dn), round(coh, 2), round(Rs, 2), occ_tile.get(k), None, k in bt])
        if coh < a.cmin or m is None or R < a.rmin or th_k is None: continue
        n_ok += 1; d = dang(ang(v), ang(m)); n_far += tier == 2; f_far += (tier == 2 and d > th_k)
        o = occ_tile.get(k); olike = None
        if o is not None and o in occJ:
            ov = occJ[o].get(k)
            if ov is not None and np.hypot(*ov) >= a.cmin: olike = bool(dang(ang(v), ang(ov)) < thr)
        if d > th_k:
            flag.append(k); rows.append([int(k[1] * a.T), int(k[0] * a.T), round(d, 1), round(th_k, 1), int(dn), round(coh, 2), round(R, 2), o, olike, k in bt])
    rate = len(flag) / max(1, n_ok); grp = groups(flag); lim = max(0.10, 2 * nrate)
    r = dict(n_v=len(vt), n_null=int(len(nd)), thr=round(thr, 1), null_rate=round(nrate, 3), n_test=len(tt), n_ok=n_ok,
             flag=len(flag), rate=round(rate, 3), group=grp, lim=round(lim, 3),
             flag_olike=int(sum(1 for q in rows if q[8])), flag_baked=int(sum(1 for q in rows if q[9])),
             thr_bins={str(int(BINS[i])): (None if t is None else round(t, 1)) for i, t in thrs.items()},
             pass_=bool(n_ok < 5 or (rate <= lim and grp <= 3)), flag_tiles=rows)
    if thr_s is not None:
        sk = [(q[1] // a.T, q[0] // a.T) for q in srow]; srate = len(srow) / max(1, s_ok); slim = max(0.10, 2 * s_null)
        r['self'] = dict(dex=a.self_ref, robust=a.self_robust, thr=round(thr_s, 1), null_rate=round(s_null, 3), n_ok=s_ok, flag=len(srow), rate=round(srate, 3), lim=round(slim, 3),
                         group=groups(sk), group_union=groups(sk + flag), pass_=bool(s_ok < 5 or (srate <= slim and groups(sk) <= 3)), flag_tiles=srow)
    if a.far_sigma > 0: r.update(n_far=int(n_far), flag_far=int(f_far), thr_far=None if thr2 is None else round(thr2, 1))
    if a.dump: r['all_tiles'] = dump
    if a.calib:
        # p1:蓋件可見 tile 方向 vs P 期望場(隨機配到 P 的 V tile 位置)
        vk = [k for k in vt if np.hypot(*vt[k]) >= a.cmin]
        rec = {}
        for o, oj in occJ.items():
            ok_ = [v for v in oj.values() if np.hypot(*v) >= a.cmin]
            if len(ok_) < 10 or not vk: continue
            hit = n = 0
            for v in ok_:
                k = vk[rng.integers(len(vk))]; m, R = ref.at(k[0] * a.T + a.T / 2, k[1] * a.T + a.T / 2)
                if m is None or R < a.rmin: continue
                n += 1; hit += dang(ang(v), ang(m)) > thr
            if n: rec[o] = round(hit / n, 3)
        rot = {}
        for al_ in (15, 30, 45, 90):
            hit = n = 0; c2, s2 = np.cos(np.radians(2 * al_)), np.sin(np.radians(2 * al_))
            for k in vk:
                v = vt[k]; vr = (v[0] * c2 - v[1] * s2, v[0] * s2 + v[1] * c2)
                m, R = ref.at(k[0] * a.T + a.T / 2, k[1] * a.T + a.T / 2)
                if m is None or R < a.rmin: continue
                n += 1; hit += dang(ang(vr), ang(m)) > thr
            rot[al_] = round(hit / max(1, n), 3)
        r['calib'] = dict(occ_tiles_recall=rec, rot_recall=rot)
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('animdir'); ap.add_argument('--mask-dir', required=True)
    ap.add_argument('--parts', default=''); ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--calib', action='store_true')
    ap.add_argument('--T', type=int, default=12); ap.add_argument('--minpx', type=int, default=60)
    ap.add_argument('--sigma', type=float, default=24); ap.add_argument('--dex', type=float, default=18)
    ap.add_argument('--cmin', type=float, default=0.35); ap.add_argument('--rmin', type=float, default=0.5)
    ap.add_argument('--floor', type=float, default=20)
    ap.add_argument('--aerode', type=int, default=3, help='量測區 α 侵蝕 px(0 = chunk421 r1/r2 版)')
    ap.add_argument('--no-match', dest='match', action='store_false', help='關閉距離匹配 null(chunk421 r1 版)')
    ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--far-sigma', type=float, default=0, help='chunk424:noref 深 H tile 的寬 σ 第二層 ref(0 = 關,舊行為)'); ap.add_argument('--far-dex', type=float, default=60); ap.add_argument('--self-ref', type=float, default=0, help='chunk438 (i2g):tier-1 不可判 tile 的本件 V∪H 環帶參照排除半徑(0 = 關;只報告 parts.*.self / AC5g_self)'); ap.add_argument('--self-robust', type=float, default=0, help='chunk438:self ref 一次重加權截斷角(0 = 關)'); ap.add_argument('--dump', action='store_true', help='chunk424:輸出每個曝光 H tile 判定狀態(all_tiles)')
    a = ap.parse_args(); rng = np.random.default_rng(0)
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = {p['id']: p for p in man['parts']}
    DO = [s['name'] for s in json.load(open(os.path.join(a.animdir, 'spine', 'jiuwei.json')))['slots']]
    parts = a.parts.split(',') if a.parts else [p['id'] for p in man['parts'] if p['z'] > 0]
    res = {}; vis = cv2.imread(a.src) if a.png else None
    for pid in parts:
        f = os.path.join(a.mask_dir, f'{pid}.npz')
        if not os.path.exists(f) or pid not in DO: continue
        mk = dict(np.load(f)); C = canvas(a.layers, P[pid])
        # 每 tile 的 top occluder(由上往下第一個 setup α≥250 佔多數者)
        occ = np.full((H0, W0), -1, np.int32); order = DO[DO.index(pid) + 1:][::-1]
        for k, q in enumerate(order):
            im = cv2.imread(os.path.join(a.animdir, 'fr', 'slots', f'setup_{q}.png'), -1)
            if im is None: continue
            occ[(im[..., 3] >= 250) & (occ < 0)] = k
        occ_tile = {}
        H = (C[..., 3] >= 128) & mk['front']
        for ty in range(0, H0, a.T):
            for tx in range(0, W0, a.T):
                o = occ[ty:ty + a.T, tx:tx + a.T][H[ty:ty + a.T, tx:tx + a.T]]
                o = o[o >= 0]
                if len(o): occ_tile[(ty // a.T, tx // a.T)] = order[int(np.bincount(o).argmax())]
        occJ = {}
        for o in set(occ_tile.values()):
            if o not in P: continue
            Co = canvas(a.layers, P[o]); occJ[o] = tile_feats(Co[..., 3] >= 250, tensor(Co), a.T, a.minpx)
        r = analyse(pid, C, mk, occ_tile, occJ, a, rng)
        if r is None: continue
        res[pid] = r
        if vis is not None:
            for x, y, *_ in r['flag_tiles']:
                cv2.rectangle(vis, (x, y), (x + a.T - 1, y + a.T - 1), (0, 0, 255), 1)
    # chunk424:worst 只在「可判」件(n_ok ≥5)中挑(舊版會挑到 n_ok=1 的 leg_right rate 1.0 → 誤導);margin = 最緊件 lim−rate(tile 數)
    for r in res.values(): r['judged'] = bool(r['n_ok'] >= 5); r['margin_tiles'] = int(np.floor(r['lim'] * r['n_ok'] + 1e-9) - r['flag']) if r['judged'] else None
    J = {k: r for k, r in res.items() if r['judged']}
    worst = max(J, key=lambda k: (not J[k]['pass_'], J[k]['rate'] / max(J[k]['lim'], 1e-6))) if J else None
    out = {'AC5g': all(r['pass_'] for r in res.values()), 'worst': worst, 'worst_rate': res[worst]['rate'] if worst else 0,
           'worst_lim': res[worst]['lim'] if worst else None, 'worst_group': res[worst]['group'] if worst else 0,
           'min_margin_tiles': min((r['margin_tiles'] for r in J.values()), default=None), 'n_judged': len(J),
           'sum_flag': sum(r['flag'] for r in res.values()), 'sum_flag_olike': sum(r['flag_olike'] for r in res.values()), 'parts': res}
    if a.self_ref > 0:
        S = {k: r['self'] for k, r in res.items() if 'self' in r}
        out['self_pass'] = all(v['pass_'] for v in S.values()); out['self_sum_flag'] = sum(v['flag'] for v in S.values())
        out['self_judged'] = {k: [v['n_ok'], v['flag'], v['lim']] for k, v in S.items() if v['n_ok'] >= 5}
    if a.json: json.dump(out, open(a.json, 'w'), indent=1, ensure_ascii=False)
    if vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k != 'parts'}))
    for k, r in res.items():
        print(f"{k:18s}", {kk: vv for kk, vv in r.items() if kk != 'flag_tiles'})


if __name__ == '__main__':
    main()
