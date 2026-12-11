#!/usr/bin/env python3
"""chunk393 (u):AC5x 擬態閘 × AC5w 怪補料閘的「遠端 H 參照」盲區稽核。

AC5x(s4_exposure_census)每個 H 像素的本件參照 = V 遮罩高斯均值(σ6,不足退 σ18),權重 <0.02 → ok=False → **靜默略過**
(離 V 約 >50px 的深隱藏區)。AC5w(s4_weird_fill)明文把「像原圖」(d_cov<12)的像素交給 AC5x 管 → 深處的「蓋件色殘影」
可能兩閘都看不到(同 chunk392 AC5p 的同型結構:參照不足 → 略過)。

python tools/mesh_gen/s4_mimic_depth_audit.py <layers> <src.png> <work> --exp-cache d --w-json ac5w.json
       [--slots a,b] [--sq 10] [--n 16] [--x-fallback none|ring] [--json out]
(1) 真資料:每件曝光 H 中 ok=False(noref)像素數 / 幀加權、其中「像原圖且原圖色離本件 ring 色域 > AC5w thr」者(= 兩閘都不判的候選)。
(2) 合成:曝光 H 依深度(到 V 的距離)分箱,在每箱隨機放 sq×sq「原圖色拷貝」(= 典型擬態錯,d_cov=0),只取原圖色本身離本件
    ring 色域 > thr 的位置(真擬態);hit_x = 方塊內 AC5x mimic(open 2×2)> 40,hit_w 同 AC5w;union 召回 vs 深度。
--x-fallback ring:ok=False 處 d_own 改用 ring 色域距離(s4_weird_fill.dring,色距最近 V),門檻同 --own(候選修補)。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_exposure_census import lab, own_ref, sheer_cover  # noqa: E402

BINS = [(0, 16), (16, 32), (32, 48), (48, 64), (64, 96), (96, 999)]


def x_mask(L, V, hid, src, sh, ok, ref, fallback, own=25, cov=12, margin=15):
    d_own = np.linalg.norm(L - ref, axis=2); d_cov = np.linalg.norm(L - src, axis=2)
    okk = ok.copy()
    if fallback == 'ring':
        nr = hid & ~ok
        if nr.any():
            d_own[nr] = wf.dring(L, V, nr)[nr]; okk = ok | nr
    return hid & okk & ~sh & (d_own > own) & (d_cov < cov) & (d_own - d_cov > margin)


def blob(m, gate):
    c = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(c, connectivity=8)
    return int(st[1:, 4].max()) if n > 1 else 0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('src'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--w-json', required=True); ap.add_argument('--slots')
    ap.add_argument('--sq', type=int, default=10); ap.add_argument('--n', type=int, default=16)
    ap.add_argument('--x-fallback', default='none'); ap.add_argument('--gate', type=int, default=40)
    ap.add_argument('--no-synth', action='store_true'); ap.add_argument('--pos-k', type=float, default=1.0); ap.add_argument('--pos', default='src'); ap.add_argument('--pos-gap', type=float, default=30); ap.add_argument('--ring-pad', type=int, default=48); ap.add_argument('--seam-d', type=float, default=0); ap.add_argument('--json'); ap.add_argument('--mask-dir')
    a = ap.parse_args(); wf.RING['pad'] = a.ring_pad
    WJ = json.load(open(a.w_json)); src = lab(cv2.imread(a.src)); man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else list(WJ['slots'])
    A = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache); tmp = tempfile.mkdtemp(); out = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, L, hid, V, cnt = wf.slot_data(A, p, None, tmp); ex = cnt > 0
        if not ex.any(): continue
        thr = WJ['slots'][sid]['thr']; sh = sheer_cover(a.work, a.anims[0], sid, ['sleeve_left'])
        ref, ok = own_ref(L, V)
        dist = cv2.distanceTransform((~V).astype(np.uint8), cv2.DIST_L2, 5)
        nr = ex & ~ok
        # 真資料:noref 曝光像素;其中原圖色(=若被填成蓋件色)會是擬態的比例 → 用層自身 d_cov<12 判「已是原圖色」
        dcov = np.linalg.norm(L - src, axis=2)
        nr_like_src = nr & (dcov < 12) & ~sh
        dl = wf.dring(L, V, nr_like_src) if nr_like_src.any() else np.zeros(V.shape, np.float32)
        cand = nr_like_src & (dl > thr)
        mx = x_mask(L, V, hid, src, sh, ok, ref, a.x_fallback)
        r = {'thr_w': thr, 'exposed': int(ex.sum()), 'noref_exp': int(nr.sum()), 'noref_exp_w': int(cnt[nr].sum()),
             'noref_like_src': int(nr_like_src.sum()), 'blind_cand': int(cand.sum()), 'blind_cand_blob': blob(cand & ex, 0),
             'x_blob': blob(mx & ex, 0), 'depth_exp_max': round(float(dist[ex].max()), 1)}
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True); cv2.imwrite(os.path.join(a.mask_dir, f'{sid}_cand.png'), cand.astype(np.uint8) * 255)
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}_noref.png'), nr.astype(np.uint8) * 255)
        if not a.no_synth:
            h = a.sq // 2; inner = (cv2.erode(ex.astype(np.uint8), np.ones((a.sq, a.sq), np.uint8)) > 0) & ~sh
            rng = np.random.default_rng(zlib.crc32(sid.encode()) + 393); rows = {}
            if a.pos in ('foreign', 'weird'):
                from scipy.spatial import cKDTree
                vv = L[V][::5]; base = vv[rng.integers(len(vv), size=4000)]; off = rng.normal(0, 1, (4000, 3)); off /= np.linalg.norm(off, axis=1, keepdims=True)
                syn = np.clip(base + off * rng.uniform(a.pos_gap, 2 * a.pos_gap, (4000, 1)), 0, 255); dsy, _ = cKDTree(vv).query(syn)
                fcol = syn[dsy >= a.pos_gap][:64]
            # 真擬態位置:原圖色離本件 ring 色域 > thr(方塊均值)
            for lo, hi in BINS:
                cy, cx = np.nonzero(inner & (dist >= lo) & (dist < hi))
                if len(cy) == 0: continue
                order = rng.permutation(len(cy)); hx = hw = hu = nn = 0; nok = []
                for i in order[:400]:
                    if nn >= a.n: break
                    y, x = int(cy[i]), int(cx[i]); sq = np.zeros(V.shape, bool); sq[y - h:y + h, x - h:x + h] = True
                    s2 = src
                    if a.pos == 'weird':  # 一般怪補料:只換層色(原圖不動)→ AC5w 管;看 AC5w 召回 vs 深度
                        nn += 1; L2 = L.copy(); L2[sq] = fcol[nn % len(fcol)]
                        if (np.linalg.norm(L2[sq] - src[sq], axis=1) < 12).mean() > 0.5: nn -= 1; continue
                        nok.append(float((~ok[sq]).mean()))
                        m2 = x_mask(L2, V, sq, s2, sh, ok, ref, a.x_fallback); ix = int(blob(m2, 0) > a.gate)
                        dl2 = wf.dloc(L2, V, sq, 0.15); iw = int(blob(sq & (dl2 > thr) & (np.linalg.norm(L2 - s2, axis=2) >= 12), 0) > WJ['gate'])
                        hx += ix; hw += iw; hu += max(ix, iw); continue
                    if a.pos == 'foreign':  # 機制測試:蓋件色改成離本件 V 色域 ≥ pos_gap 的色,層與原圖同時換(= 補料拷貝了異色蓋件)
                        s2 = src.copy(); s2[sq] = fcol[nn % len(fcol)]
                        if a.seam_d > 0:  # 縫帶:原圖色 = 補料色 + δ(隨機方向)→ d_cov = δ 跨 AC5x(<12)/AC5w(≥12)分界
                            dr = rng.normal(0, 1, 3); dr /= np.linalg.norm(dr); s2[sq] = np.clip(s2[sq] + a.seam_d * dr, 0, 255)
                    elif wf.dring(src, V, sq)[sq].mean() <= thr * a.pos_k: continue  # 原圖色本件也有 → 非擬態
                    nn += 1; L2 = L.copy(); L2[sq] = (fcol[(nn - 1) % len(fcol)] if a.pos == 'foreign' else s2[sq])
                    nok.append(float((~ok[sq]).mean()))
                    m2 = x_mask(L2, V, sq, s2, sh, ok, ref, a.x_fallback); ix = int(blob(m2, 0) > a.gate)
                    dl2 = wf.dloc(L2, V, sq, 0.15); dc2 = np.linalg.norm(L2 - s2, axis=2)
                    iw = int(blob(sq & (dl2 > thr) & (dc2 >= 12), 0) > WJ['gate'])
                    hx += ix; hw += iw; hu += max(ix, iw)
                if nn: rows[f'{lo}-{hi}'] = {'n': nn, 'x': round(hx / nn, 2), 'w': round(hw / nn, 2), 'u': round(hu / nn, 2), 'noref': round(float(np.mean(nok)), 2)}
            r['synth'] = rows
        out[sid] = r
        print(sid, {k: v for k, v in r.items() if k != 'synth'})
        for b, rr in r.get('synth', {}).items(): print(f'    depth {b:>7s} n {rr["n"]:2d}  AC5x {rr["x"]:.2f} (noref {rr["noref"]:.2f})  AC5w {rr["w"]:.2f}  union {rr["u"]:.2f}')
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    main()
