#!/usr/bin/env python3
"""chunk394 (w):AC12v「參照缺席 → 略過」稽核。P 可見外環(6–24px V)<20 時舊 colour_test 回 None、帶靜默丟。
正對照:同 s4_gap_band --calib(C 輪廓內側 4–10px 挖 ~40px 帶塞給下層 P,像素不變);
  再把 P 的可見(vis)限縮到「帶 ∪ 帶外 keep px 內」= 模擬 P 被其他件蓋住(keep ∞/24/12/6/0)。
  遮住的 P 像素:keep_px(原色留在 P alpha;樂觀)或 blur(換成 σ6 模糊 = 平滑補料;悲觀)。
負對照:現狀天然夾縫帶(舊 voteC 有值者),同 keep 掃描下 like_C 比例。
報:每 keep × fallback(none/wide)的召回 / 天然 FP / noref 率。
python tools/mesh_gen/s4_gap_band_noref_audit.py <layers> <spine.json> [--json out]
"""
import argparse, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_gap_band as gb  # noqa: E402

KEEPS = [None, 24, 12, 6, 0]


def occlude(P, p, keep_m, mode):
    """P 的 alpha 內、keep_m 外 → 由外部虛擬蓋件遮(回傳 visfn 與可能改色的 P)。"""
    Q = dict(P)
    if mode == 'blur':
        q = P[p].copy(); bl = cv2.GaussianBlur(q[..., :3], (0, 0), 6); hid = (q[..., 3] >= 128) & ~keep_m; q[hid, :3] = bl[hid]; Q[p] = q
    return Q, (lambda vis: {**vis, p: vis[p] & keep_m})


def keep_mask(sel, keep, shape):
    if keep is None: return np.ones(shape, bool)
    if keep == 0: return sel.copy()
    return cv2.dilate(sel.astype(np.uint8), np.ones((2 * keep + 1, 2 * keep + 1), np.uint8)) > 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('spine'); ap.add_argument('--json'); ap.add_argument('--n', type=int, default=4)
    a = ap.parse_args()
    P = gb.load(a.layers); order = [s['name'] for s in json.load(open(a.spine))['slots']]; idx = {s: i for i, s in enumerate(order)}
    rng = np.random.default_rng(0); inj = []
    for c in [s for s in order if s in P and not s.startswith('hair_under')]:
        Ca = P[c][..., 3] >= 128; dt = cv2.distanceTransform(Ca.astype(np.uint8), cv2.DIST_L2, 5)
        lower = [p for p in order if p in P and idx[p] < idx[c] and not p.startswith('hair_under')]
        ring = (dt >= 4) & (dt <= 10); ys, xs = np.nonzero(ring)
        if len(ys) < 200: continue
        for _ in range(a.n):
            i = rng.integers(len(ys)); sel = np.zeros_like(ring); sel[max(0, ys[i] - 20):ys[i] + 20, max(0, xs[i] - 20):xs[i] + 20] = True; sel &= ring
            und = [p for p in lower if (P[p][..., 3][sel] >= 128).mean() > 0.8]
            if not und or sel.sum() < 60: continue
            inj.append((c, und[-1], sel))
    print('injections', len(inj))
    res = {'pos': {}, 'neg': {}}
    for mode in ('keep_px', 'blur'):
        for keep in KEEPS:
            for fb in ('none', 'wide'):
                hit = nore = 0
                for c, p, sel in inj:
                    Q = {s: v.copy() for s, v in P.items() if s in (c, p)}
                    Q[p][sel] = Q[c][sel]; Q[p][sel, 3] = 255; Q[c][sel, 3] = 0
                    Q, vf = occlude(Q, p, keep_mask(sel, keep, sel.shape), mode)
                    BB = gb.analyse(Q, [p, c], fallback=fb, visfn=vf)
                    cov = [b for b in BB if (b['_m'] & sel).sum() > 0.5 * sel.sum()]
                    hit += any(b['like_C'] for b in cov)
                    nore += not cov
                k = f'{mode}|{keep}|{fb}'; res['pos'][k] = {'recall': round(hit / len(inj), 3), 'no_band': round(nore / len(inj), 3)}
                print('pos', k, res['pos'][k], flush=True)
    # 負對照:天然帶(現狀 tier0)逐一,同掃描
    B0 = gb.analyse(P, order)
    for mode in ('keep_px', 'blur'):
        for keep in KEEPS:
            for fb in ('none', 'wide'):
                fp = judged = 0; votes = []
                for b in B0:
                    c, p, m = b['C'], b['P'], b['_m']
                    Q = {s: P[s] for s in (c, p)}; Q, vf = occlude(Q, p, keep_mask(m, keep, m.shape), mode)
                    BB = gb.analyse(Q, [p, c], fallback=fb, visfn=vf)
                    cov = [x for x in BB if (x['_m'] & m).sum() > 0.5 * m.sum() and x['voteC'] is not None]
                    if cov: judged += 1; fp += any(x['like_C'] for x in cov); votes += [x['voteC'] for x in cov]
                k = f'{mode}|{keep}|{fb}'
                res['neg'][k] = {'n': len(B0), 'judged': judged, 'fp': fp, 'vote_max': round(max(votes), 3) if votes else None, 'vote_med': round(float(np.median(votes)), 3) if votes else None}
                print('neg', k, res['neg'][k], flush=True)
    if a.json: json.dump(res, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
