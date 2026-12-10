#!/usr/bin/env python3
"""chunk388 (o):AC5o 紋理相干崩塌閘(mosaic 小方塊)—— 「紋理不連續」判據的可用版本。

chunk387:≤24px 軟方塊在毛紋中靠「邊緣統計」不可分。chunk388 r1:結構張量**方向差**(tile vs 外環,s4_tex_break.py)召回也只 0.1–0.48 → 負結果。
可分的是**相干度**:天然毛束/布紋在 ρ≈4 尺度方向一致(tails V tile 相干 p50 0.58),
小方塊拼貼(patch_fill/EM 的 4–12px 碎塊)把連續毛束切斷 → 相干崩到 0.23–0.40(合成 B4–B12 召回 0.85–1.0)。
python tools/mesh_gen/s4_tex_coh.py <layers> <work> --exp-cache d [--slots a,b] [--calib] [--json out] [--mask-dir d] [--png vis]

相干 c = |(Jxx−Jyy, 2Jxy)| / (Jxx+Jyy),J = G_ρ(4) * ∇L∇Lᵀ(Lab-L,σ_g 0.7);T×T(12)tile 平均。
thr = 同件 V tile(≥70% V、≥90% α)相干的 p5。曝光 H tile(≥50% 曝光、≥90% α)c<thr → low。
AC5o(每件,H tile ≥10 才判)= low 比例 ≤ rate(0.10,= 2×天然 5%)且最大相連群 ≤ max(grp 4, 同件 V low 最大群)。
--calib:V 內 36×36 窗做合成 mosaic(B 4/6/8/12 px 塊各自 ±16px 隨機位移複製),窗內 3×3 tile 中 ≥5 個 low → 召回;原窗 → 假陽性。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_lp_step as lp  # noqa: E402


def coherence(bgr, sg=0.7, rho=4.0):
    L = cv2.GaussianBlur(lp.to_lab(bgr)[:, :, 0].astype(np.float32), (0, 0), sg)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3) / 8
    Jxx, Jyy, Jxy = [cv2.GaussianBlur(j, (0, 0), rho) for j in (gx * gx, gy * gy, gx * gy)]
    return np.hypot(Jxx - Jyy, 2 * Jxy) / np.maximum(Jxx + Jyy, 1e-6)


def tile_mean(a, T, oy=0, ox=0):
    H, W = a.shape; ny, nx = (H - oy) // T, (W - ox) // T
    return a[oy:oy + ny * T, ox:ox + nx * T].astype(np.float32).reshape(ny, T, nx, T).mean(axis=(1, 3))


def maxgrp(m):
    n, _, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return int(st[1:, 4].max()) if n > 1 else 0


def mosaic(img, y0, x0, rng, B, N=36, R=16):
    out = img.copy()
    for by in range(0, N, B):
        for bx in range(0, N, B):
            dy, dx = rng.integers(-R, R + 1, 2); hb = min(B, N - by); wb = min(B, N - bx)
            out[y0 + by:y0 + by + hb, x0 + bx:x0 + bx + wb] = img[y0 + by + dy:y0 + by + dy + hb, x0 + bx + dx:x0 + bx + dx + wb]
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--tile', type=int, default=12); ap.add_argument('--pct', type=float, default=5)
    ap.add_argument('--rate', type=float, default=0.10); ap.add_argument('--grp', type=int, default=4)
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--n', type=int, default=40)
    ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--mask-dir')
    a = ap.parse_args(); T = a.tile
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
        c = coherence(bgr); ct = tile_mean(c, T); fa = tile_mean(al, T)
        vt = (tile_mean(V, T) >= 0.7) & (fa >= 0.9); ht = (tile_mean(ex, T) >= 0.5) & (fa >= 0.9)
        if vt.sum() < 20: continue
        thr = float(np.percentile(ct[vt], a.pct)); low = ct < thr
        fh = ht & low; gV = maxgrp(vt & low); gH = maxgrp(fh); nH = int(ht.sum()); rate = float(fh.sum()) / max(nH, 1)
        glim = max(a.grp, gV)
        res[sid] = {'thr': round(thr, 3), 'V_tiles': int(vt.sum()), 'V_p50': round(float(np.median(ct[vt])), 3), 'V_grp': gV,
                    'H_tiles': nH, 'H_p50': round(float(np.median(ct[ht])), 3) if nH else None, 'low': int(fh.sum()), 'rate': round(rate, 3),
                    'max_group': gH, 'grp_lim': glim,
                    'low_xy': [[int(x * T), int(y * T)] for y, x in zip(*np.nonzero(fh))][:80],
                    'ok': bool(nH < 10 or (rate <= a.rate and gH <= glim))}
        if a.calib:
            rng = np.random.default_rng(zlib.crc32(sid.encode())); Vin = cv2.erode(V.astype(np.uint8), np.ones((84, 84), np.uint8)) > 0
            vy, vx = np.nonzero(Vin); out = {}
            if len(vy):
                idx = rng.choice(len(vy), min(a.n, len(vy)), replace=False)
                cases = [((int(vy[i]) - 18) // T * T, (int(vx[i]) - 18) // T * T) for i in idx]
                def hit(img, y0, x0):
                    wy, wx = slice(y0 - 24, y0 + 60), slice(x0 - 24, x0 + 60)
                    cc = coherence(img[wy, wx])[24:60, 24:60]
                    return int((tile_mean(cc, T) < thr).sum()) >= 5
                out['neg_hit'] = round(float(np.mean([hit(bgr, y, x) for y, x in cases])), 3)
                for B in (4, 6, 8, 12):
                    out[f'B{B}'] = round(float(np.mean([hit(mosaic(bgr, y, x, rng, B), y, x) for y, x in cases])), 3)
                out['n'] = len(cases)
            cal[sid] = out
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True)
            m = np.zeros(al.shape, np.uint8); ny, nx = fh.shape; m[:ny * T, :nx * T] = np.kron(fh, np.ones((T, T))).astype(np.uint8) * 255
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}.png'), m)
        if vis is None: vis = np.zeros(bgr.shape, np.uint8)
        vis[al] = np.maximum(vis[al], (bgr[al] * 0.6).astype(np.uint8))
        for y, x in zip(*np.nonzero(fh)): cv2.rectangle(vis, (x * T, y * T), (x * T + T - 1, y * T + T - 1), (0, 0, 255), 1)
    worst = max(res, key=lambda k: (not res[k]['ok'], res[k]['rate']))
    out = {'AC5o': all(r['ok'] for r in res.values()), 'worst': worst, 'worst_rate': res[worst]['rate'], 'worst_group': res[worst]['max_group'],
           'sum_low': sum(r['low'] for r in res.values()), 'slots': res}
    if cal: out['calib'] = cal
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    if a.png and vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k not in ('slots', 'calib')}))
    for k, r in sorted(res.items(), key=lambda kv: -kv[1]['rate']):
        print(f"  {k:16s} thr {r['thr']:.3f} Vp50 {r['V_p50']:.3f} Vgrp {r['V_grp']} | Ht {r['H_tiles']:4d} Hp50 {r['H_p50']} low {r['low']:3d} rate {r['rate']:.3f} grp {r['max_group']}/{r['grp_lim']} {'OK' if r['ok'] else 'FAIL'}"
              + (f"\n      calib {cal[k]}" if k in cal else ''))


if __name__ == '__main__':
    main()
