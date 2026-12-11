#!/usr/bin/env python3
"""chunk386 (l):AC5b 方塊硬邊閘 —— 曝光隱藏補料(H)內 patch/方塊拼貼的「硬直線接縫」。

v47 hf_inject 只換 HF、保留補料 LP;patch_fill(EM 投票 / tile 目標)留下的小方塊拼貼接縫 AC5p/AC5w/AC5x 都看不到。
python tools/mesh_gen/s4_lp_step.py <layers> <work> --exp-cache d [--slots a,b] [--calib] [--json out] [--png vis] [--mask-dir d]

硬邊像素(軸向,Lab ΔE,L 拉到 0–100):相鄰像素差 d(i,i+1) ≥ t(4)且 ≥ r(3)× 兩側鄰接差 max(d(i−1,i), d(i+1,i+2))
  = 1px 銳利「階梯」(繪製毛束是多像素軟過渡;暗筆觸是「線」→ 兩側差都大 → 不算);且沿邊方向連續 ≥ run(4)px(直線段)。
  (chunk386 探索:LP σ2.5 相干階梯被毛束強邊淹沒(天然 p99.5 43 ≫ 方塊 ΔE 5–15);16px 網格相位無峰;軸向能量 min(0°,90°) 只 3.2% vs 2%)
每 tile(16px,曝光 H ≥ 60px):count = 硬邊像素數;天然 = 同件 V tile(V ≥ 60px)count 分布;
  n_k(每件)= max(--nmin 4, 天然 p98);block tile = count ≥ n_k。
AC5b = 每件 block tile 率 ≤ 3×2%(tiles < 10 只看塊)且 最大相連 block tile 群 ≤ --gate(3)tile。
--calib:正 = V tile 中心貼一塊同件 V 他處方塊(邊 8/12 px、LP 均色 ΔLab 4–12、羽化 0/1px),量同 16px 窗 count → 召回;負 = 原像素 → 假陽性。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402


def to_lab(bgr):
    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); L[..., 0] *= 100 / 255.; L[..., 1:] -= 128
    return L


def hard_steps(bgr, al, t=4.0, r=3.0, run=4):
    L = to_lab(bgr); out = np.zeros(bgr.shape[:2], bool)
    for ax in (1, 0):
        d = np.linalg.norm(np.diff(L, axis=ax), axis=2)
        n = al.shape[ax]
        okp = np.take(al, range(0, n - 1), axis=ax) & np.take(al, range(1, n), axis=ax)
        pad = [(0, 0), (0, 0)]; pad[ax] = (1, 1); dp = np.pad(d, pad)
        adj = np.maximum(np.take(dp, range(0, n - 1), axis=ax), np.take(dp, range(2, n + 1), axis=ax))
        st = (d >= t) & (d >= r * adj) & okp
        k = np.ones((run, 1) if ax == 1 else (1, run), np.uint8)
        st = (cv2.dilate(cv2.erode(st.astype(np.uint8), k), k) > 0) & st   # 只留沿邊方向 ≥ run 的直線段
        pad2 = [(0, 0), (0, 0)]; pad2[ax] = (0, 1); out |= np.pad(st, pad2)
    return out


def soft_steps(bgr, al, t=4.0, r=2.0, run=6, g=2, w=4, sig=1.0):
    """chunk387 (n) 第二尺度:羽化 1–3px 的軟方塊邊。σ1 後,邊位 i|i+1 兩側各取 w px 平台(跳過 ±g 過渡帶):
    step = ‖mean(B) − mean(A)‖ ≥ t 且 ≥ r × (平台內平均 |鄰接差| 之和 × w)(兩側平穩);沿軸非極大抑制;沿邊 ≥ run px 直線。"""
    L = to_lab(bgr)
    if sig > 0: L = cv2.GaussianBlur(L, (0, 0), sig)
    out = np.zeros(bgr.shape[:2], bool)
    for ax in (1, 0):
        X = L if ax == 1 else L.transpose(1, 0, 2); M = al if ax == 1 else al.T
        H, W = M.shape; n = W
        cs = np.concatenate([np.zeros((H, 1, 3), np.float32), np.cumsum(X, axis=1)], axis=1)
        d = np.linalg.norm(np.diff(X, axis=1), axis=2); cd = np.concatenate([np.zeros((H, 1), np.float32), np.cumsum(d, axis=1)], axis=1)
        cm = np.concatenate([np.zeros((H, 1), np.int32), np.cumsum(M.astype(np.int32), axis=1)], axis=1)
        step = np.zeros((H, n - 1), np.float32); ok = np.zeros((H, n - 1), bool)
        i = np.arange(g + w - 1, n - 1 - g - w)          # 邊在 i|i+1
        a0, a1 = i - g - w + 1, i - g + 1                 # A = [a0, a1)
        b0, b1 = i + g + 1, i + g + w + 1                 # B = [b0, b1)
        mA = (cs[:, a1] - cs[:, a0]) / w; mB = (cs[:, b1] - cs[:, b0]) / w
        st = np.linalg.norm(mB - mA, axis=2)
        # 平台內鄰接差(A 內 w−1 個、B 內 w−1 個)平均
        vA = (cd[:, a1 - 1] - cd[:, a0]) / (w - 1); vB = (cd[:, b1 - 1] - cd[:, b0]) / (w - 1)
        full = (cm[:, b1] - cm[:, a0]) == (b1 - a0)
        step[:, i] = st; ok[:, i] = full & (st >= t) & (st >= r * (vA + vB) * w)
        # 非極大抑制(沿軸)
        sp = np.pad(step, ((0, 0), (1, 1)))
        ok &= (step >= sp[:, :-2]) & (step > sp[:, 2:])
        k = np.ones((run, 1), np.uint8)
        ok = (cv2.dilate(cv2.erode(ok.astype(np.uint8), k), k) > 0) & ok
        ok = np.pad(ok, ((0, 0), (0, 1)))
        out |= ok if ax == 1 else ok.T
    return out


def tile_counts(M, S, T, minpx=60):
    ys, xs = np.nonzero(M); out = {}
    if not len(ys): return out
    tid = (ys // T) * 10000 + (xs // T)
    for t in np.unique(tid):
        s = tid == t
        if s.sum() < minpx: continue
        out[(int(t // 10000), int(t % 10000))] = int(S[ys[s], xs[s]].sum())
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--t', type=float); ap.add_argument('--r', type=float); ap.add_argument('--run', type=int)
    ap.add_argument('--tile', type=int, default=16); ap.add_argument('--nmin', type=int, default=4); ap.add_argument('--kpct', type=float, default=98)
    ap.add_argument('--rate-k', type=float, default=3); ap.add_argument('--gate', type=int, default=3, help='最大相連 block tile 數')
    ap.add_argument('--mode', default='hard', choices=['hard', 'soft']); ap.add_argument('--key', default='AC5b')
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--n', type=int, default=60)
    ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--mask-dir')
    a = ap.parse_args(); T = a.tile
    dflt = {'hard': (4, 3, 4), 'soft': (4, 2, 6)}[a.mode]
    a.t = dflt[0] if a.t is None else a.t; a.r = dflt[1] if a.r is None else a.r; a.run = dflt[2] if a.run is None else a.run
    steps = hard_steps if a.mode == 'hard' else soft_steps
    PADW = 4 if a.mode == 'hard' else 10
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); res = {}; cal = {}; vis = None; skipped = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, _, hid, V, cnt = wf.slot_data(A_, p, None, tmp); ex = cnt > 0
        if V.sum() < 300 or not ex.any():
            if ex.any(): skipped[sid] = {'V': int(V.sum()), 'exposed': int(ex.sum())}   # chunk394 (w)
            continue
        bgr = np.ascontiguousarray(C[:, :, :3]); al = C[:, :, 3] >= 128
        S = steps(bgr, al, a.t, a.r, a.run)
        if vis is None: vis = np.zeros(bgr.shape, np.uint8)
        nat = np.array(list(tile_counts(V, S, T).values()) or [0])
        nk = max(a.nmin, int(np.ceil(np.percentile(nat, a.kpct)))) if len(nat) >= 10 else max(a.nmin, 8)
        th = tile_counts(ex, S, T); blk = {k for k, v in th.items() if v >= nk}
        ty, tx = np.nonzero(ex); tid_, tcnt_ = np.unique((ty // T) * 10000 + (tx // T), return_counts=True)   # chunk394 (w):曝光 <minpx 的 tile 不判
        und_ = np.array([(int(t // 10000), int(t % 10000)) not in th for t in tid_], bool); tk = int(und_.sum()); untiled = int(tcnt_[und_].sum())
        # 相連 block tile 群(8 連通 tile 網格)
        best, seen = 0, set(); bestset = []
        for k0 in blk:
            if k0 in seen: continue
            st_, grp = [k0], []; seen.add(k0)
            while st_:
                y, x = st_.pop(); grp.append((y, x))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        q = (y + dy, x + dx)
                        if q in blk and q not in seen: seen.add(q); st_.append(q)
            if len(grp) > best: best, bestset = len(grp), grp
        sh = S & ex; bm = np.zeros(V.shape, bool)
        for y, x in blk: bm[y * T:(y + 1) * T, x * T:(x + 1) * T] = True
        bm &= ex
        rate = len(blk) / len(th) if th else 0.0
        res[sid] = {'nk': nk, 'nat_p98': float(np.percentile(nat, 98)), 'nat_mean': round(float(nat.mean()), 2), 'exposed': int(ex.sum()), 'tiles': len(th),
                    'block_tiles': len(blk), 'rate': round(rate, 3), 'max_group': best,
                    'group_bbox': [min(x for _, x in bestset) * T, min(y for y, _ in bestset) * T, (max(x for _, x in bestset) + 1) * T, (max(y for y, _ in bestset) + 1) * T] if bestset else None,
                    'step_exp': int(sh.sum()), 'step_exp_w': int(cnt[sh].sum()), 'block_w': int(cnt[bm].sum()),
                    'untiled_exp': untiled, 'untiled_tiles': tk, 'nat_tiles': int(len(nat)), 'nk_fallback': bool(len(nat) < 10),
                    'dens_V': round(float(S[V].mean()), 4), 'dens_H': round(float(sh.sum() / max(ex.sum(), 1)), 4)}
        res[sid]['ok'] = best <= a.gate and (len(th) < 10 or rate <= a.rate_k * (100 - a.kpct) / 100)
        if a.calib:
            rng = np.random.default_rng(zlib.crc32(sid.encode())); Lf = cv2.GaussianBlur(to_lab(bgr), (0, 0), 3)
            okW = cv2.erode(V.astype(np.uint8), np.ones((T + 9, T + 9), np.uint8)) > 0; vy, vx = np.nonzero(okW)
            okS = cv2.erode(V.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0; sy, sx = np.nonzero(okS)
            pos = {}; neg = []
            if len(vy) and len(sy):
                for i in rng.choice(len(vy), min(a.n, len(vy)), replace=False):
                    cy, cx = int(vy[i]), int(vx[i])
                    Hh, Ww = V.shape
                    if not (T // 2 + PADW <= cy < Hh - T // 2 - PADW and T // 2 + PADW <= cx < Ww - T // 2 - PADW): continue
                    ws = (slice(cy - T // 2, cy + T // 2), slice(cx - T // 2, cx + T // 2))
                    neg.append(int(S[ws][V[ws]].sum()))
                    for B in (8, 12):
                        y0, x0 = cy - B // 2, cx - B // 2; m0 = Lf[cy, cx]
                        cand = rng.choice(len(sy), min(300, len(sy)), replace=False); src = None
                        for j in cand:
                            if not (8 <= sy[j] < Hh - 8 and 8 <= sx[j] < Ww - 8): continue
                            if abs(int(sy[j]) - cy) + abs(int(sx[j]) - cx) < 2 * B: continue
                            if 4 <= np.linalg.norm(Lf[sy[j], sx[j]] - m0) <= 12: src = (int(sy[j]) - B // 2, int(sx[j]) - B // 2); break
                        if src is None: continue
                        for fe in ((0, 1) if a.mode == 'hard' else (0, 1, 2, 3)):
                            img = bgr.copy(); patch = bgr[src[0]:src[0] + B, src[1]:src[1] + B].astype(np.float32)
                            w = np.ones((B, B), np.float32)
                            if fe:
                                w = np.minimum(1, (cv2.distanceTransform(np.pad(np.ones((B, B), np.uint8), 1), cv2.DIST_L2, 3)[1:-1, 1:-1]) / (fe + 1))
                            reg = img[y0:y0 + B, x0:x0 + B].astype(np.float32)
                            img[y0:y0 + B, x0:x0 + B] = np.clip(reg * (1 - w[..., None]) + patch * w[..., None], 0, 255).astype(np.uint8)
                            P = PADW; win = (slice(cy - T // 2 - P, cy + T // 2 + P), slice(cx - T // 2 - P, cx + T // 2 + P))
                            Sc = steps(img[win], al[win], a.t, a.r, a.run)[P:-P, P:-P]
                            pos.setdefault(f'B{B}f{fe}', []).append(int(Sc[V[ws]].sum()))
            cal[sid] = {'n': len(neg), 'neg_hit': round(float(np.mean(np.array(neg) >= nk)), 3) if neg else None,
                        **{k: round(float(np.mean(np.array(v) >= nk)), 3) for k, v in pos.items()}}
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True); cv2.imwrite(os.path.join(a.mask_dir, f'{sid}.png'), sh.astype(np.uint8) * 255); cv2.imwrite(os.path.join(a.mask_dir, f'{sid}_blk.png'), bm.astype(np.uint8) * 255)
        e2 = ex & ~bm; vis[e2] = np.maximum(vis[e2], (bgr[e2] * 0.5).astype(np.uint8)); vis[bm] = (bgr[bm] * 0.5 + np.array([0, 0, 120])).clip(0, 255).astype(np.uint8); vis[sh] = (0, 255, 255)
    worst = max(res, key=lambda s: (res[s]['max_group'], res[s]['rate']))
    out = {a.key: all(r['ok'] for r in res.values()), 'gate': a.gate, 'rate_gate': a.rate_k * (100 - a.kpct) / 100, 'worst': worst,
           'worst_group': res[worst]['max_group'], 'sum_block_tiles': sum(r['block_tiles'] for r in res.values()),
           'sum_step_exp': sum(r['step_exp'] for r in res.values()), 'sum_step_exp_w': sum(r['step_exp_w'] for r in res.values()),
           'sum_untiled_exp': sum(r['untiled_exp'] for r in res.values()), 'skipped_parts': skipped, 'slots': res}
    if cal: out['calib'] = cal
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    if a.png and vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k not in ('slots', 'calib')}))
    for s, r in sorted(res.items(), key=lambda kv: (-kv[1]['max_group'], -kv[1]['rate'])):
        print(f"  {s:16s} nk {r['nk']:3d} natμ {r['nat_mean']:5.2f} tiles {r['tiles']:4d} blk {r['block_tiles']:3d} rate {r['rate']:.3f} grp {r['max_group']:2d} {r['group_bbox']} "
              f"step {r['step_exp']:5d} dV {r['dens_V']:.4f} dH {r['dens_H']:.4f} {'OK' if r['ok'] else 'FAIL'}" + (f"  calib {cal[s]}" if s in cal else ''))


if __name__ == '__main__':
    main()
