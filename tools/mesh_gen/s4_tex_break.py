#!/usr/bin/env python3
"""chunk388 (o):AC5o 紋理方向斷裂閘 —— 小(≤24px)軟方塊的「紋理不連續」判據。

chunk387 證明:≤24px 的 patch_fill 軟方塊,在毛紋件中靠「邊緣統計」(階梯、均差、方向選擇梯度)本質不可分。
但從別處搬來的方塊,其**毛束流向**常與周圍不同 → 用結構張量的方向場一致性判斷,而不是看邊。
python tools/mesh_gen/s4_tex_break.py <layers> <work> --exp-cache d [--slots a,b] [--calib] [--json out] [--png vis] [--mask-dir d]

方向場:Lab-L,σ_g=1 梯度,結構張量 J 在 T×T(12)tile 內累加 → 雙角向量 v=(Jxx−Jyy, 2Jxy),相干 c=|v|/tr(J)。
tile 斷裂分數 s = c_t · c_ring · (1 − cos(2θ_t − 2θ_ring))/2;ring = 外圈 tile(Chebyshev 距 2,不含直接鄰居 → 小方塊本身不污染預測),
c_ring = |Σ v_ring| / Σ tr_ring(環內方向一致度;天然毛束轉彎處環內不一致 → 自動降權)。
只算 tile 有 ≥70% α、ring 有 ≥4 個有效 tile。
門檻 thr = 同件 V tile 天然 s 的 p99(下限 tfloor 0.08);AC5o(每件)= 曝光 H tile(≥50% 曝光)中 s>thr 的比例 ≤ rate(0.06)且最大相連群 ≤ grp(3)。
--calib:V 內貼同件他處 B×B 方塊(B 16/24,羽化 0/2;方塊對齊 tile 網格),中心 tile s>thr → 召回;
        另報「來源與目的地方向差 ≥30°(雙角)且兩邊相干 ≥0.3」的有意義子集召回(方向一樣的方塊本來就看不出紋理斷裂)。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_lp_step as lp  # noqa: E402

T = 12
RD = 2  # ring Chebyshev 距(tile)
SG = 1.0


def tensor(bgr, sg=None):
    sg = SG if sg is None else sg
    L = lp.to_lab(bgr)[:, :, 0].astype(np.float32)
    L = cv2.GaussianBlur(L, (0, 0), sg)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3) / 8
    return gx * gx, gy * gy, gx * gy


def tiles(J, al, oy=0, ox=0):
    Jxx, Jyy, Jxy = J; H, W = al.shape; ny, nx = (H - oy) // T, (W - ox) // T
    def red(a):
        return a[oy:oy + ny * T, ox:ox + nx * T].reshape(ny, T, nx, T).sum(axis=(1, 3))
    xx, yy, xy, af = red(Jxx), red(Jyy), red(Jxy), red(al.astype(np.float32)) / (T * T)
    v = np.stack([xx - yy, 2 * xy], -1); tr = xx + yy
    return v, tr, af >= 0.7


def score(v, tr, ok):
    ny, nx = ok.shape; n = np.linalg.norm(v, axis=-1); c = n / np.maximum(tr, 1e-6); u = v / np.maximum(n, 1e-9)[..., None]
    vs = np.zeros_like(v); ts = np.zeros_like(tr); cnt = np.zeros(ok.shape, np.int32)
    vm = v * ok[..., None]; tm = tr * ok
    for dy in range(-RD, RD + 1):
        for dx in range(-RD, RD + 1):
            if max(abs(dy), abs(dx)) != RD: continue
            ys = slice(max(0, -dy), ny - max(0, dy)); yd = slice(max(0, dy), ny - max(0, -dy))
            xs = slice(max(0, -dx), nx - max(0, dx)); xd = slice(max(0, dx), nx - max(0, -dx))
            vs[ys, xs] += vm[yd, xd]; ts[ys, xs] += tm[yd, xd]; cnt[ys, xs] += ok[yd, xd]
    nr = np.linalg.norm(vs, axis=-1); cr = nr / np.maximum(ts, 1e-6); ur = vs / np.maximum(nr, 1e-9)[..., None]
    cos = (u * ur).sum(-1)
    s = c * cr * (1 - cos) / 2
    valid = ok & (cnt >= 4)
    return np.where(valid, s, 0), valid, c


def run(bgr, al, oy=0, ox=0):
    v, tr, ok = tiles(tensor(bgr), al, oy, ox)
    return score(v, tr, ok)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--pct', type=float, default=99); ap.add_argument('--tfloor', type=float, default=0.08)
    ap.add_argument('--rate', type=float, default=0.06); ap.add_argument('--grp', type=int, default=3)
    ap.add_argument('--tile', type=int, default=12); ap.add_argument('--rd', type=int, default=2); ap.add_argument('--sg', type=float, default=1.0)
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--n', type=int, default=60)
    ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--mask-dir')
    a = ap.parse_args(); global T, RD, SG; T, RD, SG = a.tile, a.rd, a.sg
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); res = {}; cal = {}; vis = None
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, _, hid, V, cnt = wf.slot_data(A_, p, None, tmp); ex = cnt > 0
        if V.sum() < 600 or not ex.any(): continue
        bgr = np.ascontiguousarray(C[:, :, :3]); al = C[:, :, 3] >= 128
        s, valid, c = run(bgr, al)
        ny, nx = s.shape
        tV = V[:ny * T, :nx * T].reshape(ny, T, nx, T).mean(axis=(1, 3)) >= 0.7  # tile ≥70% V
        fe = (ex[:ny * T, :nx * T].reshape(ny, T, nx, T).mean(axis=(1, 3)) >= 0.5)
        nat = s[valid & tV]
        if len(nat) < 20: continue
        thr = max(a.tfloor, float(np.percentile(nat, a.pct)))
        flag = valid & fe & (s > thr); nH = int((valid & fe).sum())
        n_, lb, st, _ = cv2.connectedComponentsWithStats(flag.astype(np.uint8), connectivity=8)
        g = int(st[1:, 4].max()) if n_ > 1 else 0
        rate = float(flag.sum()) / max(nH, 1)
        res[sid] = {'thr': round(thr, 3), 'nat_tiles': int(len(nat)), 'nat_p50': round(float(np.median(nat)), 3), 'H_tiles': nH, 'flag': int(flag.sum()),
                    'rate': round(rate, 3), 'max_group': g, 'flag_xy': [[int(x * T), int(y * T)] for y, x in zip(*np.nonzero(flag))][:40],
                    'ok': bool(nH < 10 or (rate <= a.rate and g <= a.grp))}
        if a.calib:
            rng = np.random.default_rng(zlib.crc32(sid.encode())); Hh, Ww = V.shape; Lf = cv2.GaussianBlur(lp.to_lab(bgr), (0, 0), 3)
            J = tensor(bgr); out = {}
            for B in (16, 24):
                Vg = cv2.erode(V.astype(np.uint8), np.ones((B + 5 * T, B + 5 * T), np.uint8)) > 0
                sy, sx = np.nonzero(cv2.erode(V.astype(np.uint8), np.ones((B + 1, B + 1), np.uint8)) > 0)
                cy_, cx_ = np.nonzero(Vg)
                if not len(cy_) or not len(sy): continue
                neg = []; pos = {0: [], 2: []}; posm = {0: [], 2: []}
                for i in rng.choice(len(cy_), min(a.n, len(cy_)), replace=False):
                    # 方塊對齊 tile:中心 tile 左上 (ty*T, tx*T),方塊覆蓋中心 tile(B=16:中心 tile+2px 邊;B=24:跨 2×2 中 1 個)
                    ty, tx = int(cy_[i]) // T, int(cx_[i]) // T; y0 = ty * T - (B - T) // 2; x0 = tx * T - (B - T) // 2
                    if not (3 * T <= y0 < Hh - B - 3 * T and 3 * T <= x0 < Ww - B - 3 * T): continue
                    if not (s[ty, tx] >= 0 and valid[ty, tx]): continue
                    neg.append(float(s[ty, tx]))
                    m0 = Lf[ty * T + T // 2, tx * T + T // 2]; src = None
                    for j in rng.choice(len(sy), min(400, len(sy)), replace=False):
                        yy, xx = int(sy[j]) - B // 2, int(sx[j]) - B // 2
                        if not (0 <= yy < Hh - B and 0 <= xx < Ww - B): continue
                        if abs(yy - y0) + abs(xx - x0) < 2 * B: continue
                        if 4 <= np.linalg.norm(Lf[int(sy[j]), int(sx[j])] - m0) <= 12: src = (yy, xx); break
                    if src is None: continue
                    # 來源/目的方向差(雙角,B×B 張量和)
                    def vec(y, x):
                        return np.array([J[0][y:y + B, x:x + B].sum() - J[1][y:y + B, x:x + B].sum(), 2 * J[2][y:y + B, x:x + B].sum()]), J[0][y:y + B, x:x + B].sum() + J[1][y:y + B, x:x + B].sum()
                    vd, td = vec(y0, x0); vs_, ts_ = vec(*src)
                    cd, cs = np.linalg.norm(vd) / td, np.linalg.norm(vs_) / ts_
                    dang = np.degrees(np.arccos(np.clip(vd @ vs_ / max(np.linalg.norm(vd) * np.linalg.norm(vs_), 1e-9), -1, 1))) / 2
                    mean_ = dang >= 30 and min(cd, cs) >= 0.3
                    for fe_ in (0, 2):
                        img = bgr.copy(); patch = bgr[src[0]:src[0] + B, src[1]:src[1] + B].astype(np.float32); w = np.ones((B, B), np.float32)
                        if fe_: w = np.minimum(1, cv2.distanceTransform(np.pad(np.ones((B, B), np.uint8), 1), cv2.DIST_L2, 3)[1:-1, 1:-1] / (fe_ + 1))
                        reg = img[y0:y0 + B, x0:x0 + B].astype(np.float32)
                        img[y0:y0 + B, x0:x0 + B] = np.clip(reg * (1 - w[..., None]) + patch * w[..., None], 0, 255).astype(np.uint8)
                        K = RD + 1; wy = slice((ty - K) * T, (ty + K + 1) * T); wx = slice((tx - K) * T, (tx + K + 1) * T)
                        s2, v2, _ = run(img[wy, wx], al[wy, wx])
                        hit = bool(s2[K, K] > thr)
                        pos[fe_].append(hit)
                        if mean_: posm[fe_].append(hit)
                out[f'B{B}'] = {'n': len(neg), 'neg_hit': round(float(np.mean(np.array(neg) > thr)), 3) if neg else None,
                                **{f'f{k}': round(float(np.mean(v)), 3) for k, v in pos.items() if v},
                                **{f'f{k}_m': round(float(np.mean(v)), 3) for k, v in posm.items() if v}, 'n_m': len(posm[0])}
            cal[sid] = out
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True); m = np.zeros(al.shape, np.uint8)
            for y, x in zip(*np.nonzero(flag)): m[y * T:(y + 1) * T, x * T:(x + 1) * T] = 255
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}.png'), m)
        if vis is None: vis = np.zeros(bgr.shape, np.uint8)
        vis[al] = np.maximum(vis[al], (bgr[al] * 0.6).astype(np.uint8))
        for y, x in zip(*np.nonzero(flag)): cv2.rectangle(vis, (x * T, y * T), (x * T + T - 1, y * T + T - 1), (0, 0, 255), 1)
    worst = max(res, key=lambda k: (not res[k]['ok'], res[k]['rate']))
    out = {'AC5o': all(r['ok'] for r in res.values()), 'worst': worst, 'worst_rate': res[worst]['rate'], 'worst_group': res[worst]['max_group'],
           'sum_flag': sum(r['flag'] for r in res.values()), 'slots': res}
    if cal: out['calib'] = cal
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    if a.png and vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k not in ('slots', 'calib')}))
    for k, r in sorted(res.items(), key=lambda kv: -kv[1]['rate']):
        print(f"  {k:16s} thr {r['thr']:.3f} natp50 {r['nat_p50']:.3f} Htiles {r['H_tiles']:4d} flag {r['flag']:3d} rate {r['rate']:.3f} grp {r['max_group']} {'OK' if r['ok'] else 'FAIL'}"
              + (f"\n      calib {cal[k]}" if k in cal else ''))


if __name__ == '__main__':
    main()
