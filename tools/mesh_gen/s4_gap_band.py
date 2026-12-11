#!/usr/bin/env python3
"""chunk389 (p):AC12v 蓋件夾縫帶閘 —— 下層件 P 的「可見」細帶被上層件 C 夾住(C 的 alpha 在帶兩側),且帶的顏色像 C 不像 P。

症狀(v50):sleeve_left 袖口外緣的橘色荷葉邊細條與袖身之間缺一條 5–8px 薰衣草紗帶,這條帶切給了 tails_mass(V,setup 看起來正常);
Arm_Sway 手袖擺開時帶留在尾巴上 = 「袖口弧線殘影」,袖子本身則出現透空縫。AC12g(異件碎塊)只看孤島、AC5x/AC5w 只看 H → 盲區。

判據(每對 C 在 P 之上,setup draw order):
  G = close(C_α, 圓盤 k) − C_α,∩ P 的 setup 可見(V_P = P_α 且無上層件蓋)
  帶 = G 的連通塊,半寬(distance 內最大)≤ wmax、面積 ≥ amin、C 夾住度(帶外擴 2px 落在 C_α 的比例 / 落在 C∪P 的比例)≥ enc
  色判:帶內像素 Lab 到「C 在帶旁 8px 內的可見像素」最近色距 d_C,到「P 在帶外 6–24px 環的 V 像素」最近色距 d_P;
        帶 像 C = median(d_C) < ratio × median(d_P)
  AC12v = 每對 像-C 帶 總面積 ≤ gate(px)
--calib:正對照 = 在每個 C 的輪廓內側 4–10px 挖一條 6px 寬、長 40px 的細帶塞給其下的 P(像素不變)→ 召回;
        負對照 = 現狀所有被夾住帶中「不像 C」者 = 天然(手指縫、髮絲縫)的分布,報 ratio 中位。
python tools/mesh_gen/s4_gap_band.py <layers> <spine.json> [--json out] [--png vis] [--k 15] [--calib]
"""
import argparse, json, os, sys
import cv2, numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from s4_exposure_census import lab, W0, H0  # noqa: E402


def is_under(n):   # chunk397:底墊件(cfg underlay)= 名稱 hair_under* 或 *_under
    return n.startswith('hair_under') or n.endswith('_under')

def load(layers):
    man = json.load(open(os.path.join(layers, 'manifest.json'))); out = {}
    for p in man['parts']:
        im = cv2.imread(os.path.join(layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
        C = np.zeros((H0, W0, 4), np.uint8); h2 = min(h, H0 - y); w2 = min(w, W0 - x); C[y:y + h2, x:x + w2] = im[:h2, :w2]; out[p['id']] = C
    return out


def bands(Ca, Pv, Pa, k, wmax, amin, enc):
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    G = (cv2.morphologyEx(Ca.astype(np.uint8), cv2.MORPH_CLOSE, ker) > 0) & ~Ca & Pv
    n, lb, st, _ = cv2.connectedComponentsWithStats(G.astype(np.uint8), connectivity=8); res = []
    for i in range(1, n):
        if st[i, 4] < amin: continue
        m = lb == i; dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 3)
        if dt.max() > wmax: continue
        ring = (cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~m
        inC = (ring & Ca).sum(); inCP = (ring & (Ca | Pa)).sum()
        if inCP == 0 or inC / inCP < enc: continue
        res.append(m)
    return res


def colour_test(L, LC, m, Ca, Cv, Pv, kn=7, cap=400, seed=0, fallback='none', Pa=None):
    """平衡 kNN 投票:C 旁 8px 可見像素 vs P 帶外 6–24px 環 V 像素,各抽同數 → 帶內像素 k 近鄰中 C 的比例(0.5 = 分不出)。
    chunk394 (w):參照不足(<20)舊版回 None 靜默丟。fallback 'wide' → P V 環擴到 6–64px;仍不足 → P alpha(含 H)6–64px 環;
    C 端不足 → C 可見擴到 32px。回傳第 3 值 = 使用層級(0 原、1 wide、2 alpha)。"""
    dil = lambda k: cv2.dilate(m.astype(np.uint8), np.ones((k, k), np.uint8)) > 0
    near = dil(17); cpx = near & Cv; far = dil(49) & ~dil(13) & Pv; tier = 0
    if fallback != 'none':
        if cpx.sum() < 20: cpx = dil(65) & Cv
        if far.sum() < 20: far = dil(129) & ~dil(13) & Pv; tier = 1
        if far.sum() < 20 and Pa is not None: far = dil(129) & ~dil(13) & Pa & ~m; tier = 2
    if cpx.sum() < 20 or far.sum() < 20: return None
    rng = np.random.default_rng(seed); a = LC[cpx]; b = L[far]; n = min(len(a), len(b), cap)
    a = a[rng.choice(len(a), n, replace=False)]; b = b[rng.choice(len(b), n, replace=False)]
    _, ii = cKDTree(np.vstack([a, b])).query(L[m], k=kn)
    vote = float((ii < n).mean())
    return vote, float(n), tier


def analyse(P, order, k=15, wmax=6.0, amin=30, enc=0.55, ratio=0.65, inject=None, fallback='none', visfn=None, ratio2=0.75):
    al = {s: P[s][..., 3] >= 128 for s in P}; Lab = {s: lab(np.ascontiguousarray(P[s][..., :3])) for s in P}
    idx = {s: i for i, s in enumerate(order)}; ids = [s for s in order if s in P]
    above = {}
    for s in ids:
        cov = np.zeros((H0, W0), bool)
        for t in ids:
            if idx[t] > idx[s]: cov |= al[t]
        above[s] = cov
    vis = {s: al[s] & ~above[s] for s in ids}
    if visfn is not None: vis = visfn(vis)   # chunk394 稽核:模擬 P 可見環被遮
    out = []
    for c in ids:
        for p in ids:
            if idx[c] <= idx[p] or is_under(c) or is_under(p): continue   # chunk397:所有底墊件(hair_under*、pocket_under)不是切出件,不判
            if not (cv2.dilate(al[c].astype(np.uint8), np.ones((k, k), np.uint8)) > 0)[vis[p]].any(): continue
            for m in bands(al[c], vis[p], al[p], k, wmax, amin, enc):
                ct = colour_test(Lab[p], Lab[c], m, al[c], vis[c], vis[p] & ~m, fallback=fallback, Pa=al[p])
                if ct is None:   # chunk394 (w):參照不足(C 旁可見 <20 或 P 外環 V <20)→ 舊版靜默丟;記錄
                    ys, xs = np.nonzero(m)
                    out.append({'C': c, 'P': p, 'area': int(m.sum()), 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                                'voteC': None, 'n_ref': 0, 'like_C': False, 'noref': True, '_m': m})
                    continue
                ys, xs = np.nonzero(m)
                out.append({'C': c, 'P': p, 'area': int(m.sum()), 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                            'voteC': round(ct[0], 3), 'n_ref': int(ct[1]), 'tier': ct[2], 'like_C': bool(ct[2] < 2 and ct[0] >= ratio), 'like_C_t2': bool(ct[2] == 2 and ct[0] >= ratio2), '_m': m})
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('spine'); ap.add_argument('--json'); ap.add_argument('--png')
    ap.add_argument('--k', type=int, default=15); ap.add_argument('--gate', type=int, default=60); ap.add_argument('--ratio', type=float, default=0.65)
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--fallback', default='none', choices=['none', 'wide'])
    ap.add_argument('--ratio2', type=float, default=0.75, help='chunk394:tier 2(P alpha 含 H 當參照)只報告不判閘(H 常由周邊=C 補出 → 參照被污染;端到端 earrings 全換髮色 vote 0.617 抓不到);報告門檻 0.75')
    a = ap.parse_args()
    P = load(a.layers); order = [s['name'] for s in json.load(open(a.spine))['slots']]
    B = analyse(P, order, k=a.k, ratio=a.ratio, fallback=a.fallback, ratio2=a.ratio2)
    pairs = {}
    for b in B:
        if b['like_C']: pairs[f"{b['C']}|{b['P']}"] = pairs.get(f"{b['C']}|{b['P']}", 0) + b['area']
    worst = max(pairs, key=pairs.get) if pairs else None
    res = {'AC12v': all(v <= a.gate for v in pairs.values()), 'worst': worst, 'worst_area': pairs.get(worst, 0), 'sum_like_C': sum(pairs.values()),
           'n_bands': sum(not b.get('noref') for b in B), 'n_like_C': sum(b['like_C'] for b in B), 'pairs': pairs,
           't2_report': [{k: v for k, v in b.items() if k != '_m'} for b in B if b.get('tier') == 2], 'n_tier': [sum(b.get('tier', -1) == t for b in B) for t in (0, 1, 2)], 'n_noref_bands': sum(bool(b.get('noref')) for b in B), 'noref_area': sum(b['area'] for b in B if b.get('noref')),
           'bands': [{k: v for k, v in b.items() if k != '_m'} for b in B]}
    if a.calib:
        # 正對照:每個 C(有下層件)輪廓內側挖細帶塞給下層 → 召回
        rng = np.random.default_rng(0); hit = tot = 0; det = []
        idx = {s: i for i, s in enumerate(order)}
        for c in [s for s in order if s in P and not is_under(s)]:
            Ca = P[c][..., 3] >= 128; dt = cv2.distanceTransform(Ca.astype(np.uint8), cv2.DIST_L2, 5)
            lower = [p for p in order if p in P and idx[p] < idx[c] and not is_under(p)]
            for _ in range(4):
                ring = (dt >= 4) & (dt <= 10)
                ys, xs = np.nonzero(ring)
                if len(ys) < 200: break
                i = rng.integers(len(ys)); sel = np.zeros_like(ring); sel[max(0, ys[i] - 20):ys[i] + 20, max(0, xs[i] - 20):xs[i] + 20] = True; sel &= ring
                # 下層件:該處 alpha 有者中最上層
                und = [p for p in lower if (P[p][..., 3][sel] >= 128).mean() > 0.8]
                if not und or sel.sum() < 60: continue
                p = und[-1]; Q = {s: v.copy() for s, v in P.items()}
                Q[p][sel] = Q[c][sel]; Q[p][sel, 3] = 255; Q[c][sel, 3] = 0
                BB = analyse({c: Q[c], p: Q[p]}, [p, c], k=a.k, ratio=a.ratio)
                ok = any(b['like_C'] and (b['_m'] & sel).sum() > 0.5 * sel.sum() for b in BB); tot += 1; hit += ok
                det.append([c, p, int(sel.sum()), bool(ok)])
        nat = [b['voteC'] for b in B if b['voteC'] is not None]
        res['calib'] = {'pos_recall': round(hit / max(1, tot), 3), 'pos_n': tot, 'pos': det,
                        'neg_ratio_med': round(float(np.median(nat)), 2) if nat else None, 'neg_n': len(nat)}
    if a.json: open(a.json, 'w').write(json.dumps(res, ensure_ascii=False, indent=1))
    if a.png:
        v = np.full((H0, W0, 3), 40, np.uint8)
        for s in order:
            if s in P:
                m = P[s][..., 3] >= 128; v[m] = P[s][..., :3][m]
        for b in B:
            v[b['_m']] = (0, 0, 255) if b['like_C'] else (0, 200, 0)
        cv2.imwrite(a.png, v)
    print(json.dumps({k: v for k, v in res.items() if k not in ('bands', 'calib')}, ensure_ascii=False))
    if 'calib' in res: print('calib', {k: v for k, v in res['calib'].items() if k != 'pos'})
    for b in res['bands']:
        if b['like_C'] or b['area'] > 80: print(b)


if __name__ == '__main__':
    main()
