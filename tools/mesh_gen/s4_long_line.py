#!/usr/bin/env python3
"""chunk387 (n):AC5L 長直軸向軟接縫閘 —— AC5b(1px 硬階梯)的第二尺度。

patch_fill 方塊經 Poisson/羽化後成「軟方塊邊」:1px 銳利度消失(AC5b 盲區),但仍是 **≥32px 的水平/垂直直線**。
繪製毛束/布紋的邊多為斜向或彎曲,同件可見區(V)很少出現 32px 軸向直線 → 以「同件 V 天然密度」為對照。
python tools/mesh_gen/s4_long_line.py <layers> <work> --exp-cache d [--slots a,b] [--calib] [--json out] [--mask-dir d] [--png vis]

線像素:σ1.5 Lab 梯度 ≥ tmin(1.0),方向距軸 ≤ ang(15°),沿法向非極大(1px 脊,容 ±1 位移、沿邊縫隙 ≤2px),沿邊連續 ≥ run(32)px;離 α 邊 ≥3px。
AC5L(每件)= 曝光 H 內線像素(扣除「線元件 ≥25% 在 V」的天然延續) ≤ max(nmin 8, k(3)× 同件 V 天然密度 × |H|)。
--calib:V 內貼同件他處 B×B(48)方塊(LP ΔLab 4–12、羽化 0–3px),窗內線像素 ≥ nmin → 召回;原窗 → 假陽性。
探索負結果(chunk387,勿重走):σ1 平台階梯(兩側 4px 平穩)紋理件召回 ≈0;沿邊相干均差(毛束 median 14 > 方塊 4–12)召回 0.03;
  B8–B24 小方塊的方向選擇梯度 run10 召回 ≤0.06 —— 小軟方塊在毛紋中本質不可分,只做長邊。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_lp_step as lp  # noqa: E402


def axis_lines(bgr, al, sig=1.5, run=32, ang=15, tmin=1.0, gap=2):
    L = cv2.GaussianBlur(lp.to_lab(bgr), (0, 0), sig)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3) / 8
    Gx = np.linalg.norm(gx, axis=2); Gy = np.linalg.norm(gy, axis=2); G = np.hypot(Gx, Gy); a = np.degrees(np.arctan2(Gy, Gx))
    m = cv2.erode(al.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; out = np.zeros(G.shape, bool); Gp = np.pad(G, 1)
    for vert, sel in ((True, a < ang), (False, a > 90 - ang)):
        nm = (G >= Gp[1:-1, :-2]) & (G >= Gp[1:-1, 2:]) if vert else (G >= Gp[:-2, 1:-1]) & (G >= Gp[2:, 1:-1])
        e = (sel & (G >= tmin) & m & nm).astype(np.uint8)
        e = cv2.dilate(e, np.ones((1, 3), np.uint8) if vert else np.ones((3, 1), np.uint8))
        if gap: e = cv2.morphologyEx(e, cv2.MORPH_CLOSE, np.ones((gap * 2 + 1, 1), np.uint8) if vert else np.ones((1, gap * 2 + 1), np.uint8))
        k = np.ones((run, 1), np.uint8) if vert else np.ones((1, run), np.uint8)
        out |= (cv2.dilate(cv2.erode(e, k), k) > 0) & m
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--run', type=int, default=32); ap.add_argument('--nmin', type=int, default=8); ap.add_argument('--k', type=float, default=3); ap.add_argument('--cont', type=float, default=0.25, help='線元件 V 比例 ≥ 此值 → 天然延續豁免(1.01 = 不豁免)')
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--B', type=int, default=48); ap.add_argument('--n', type=int, default=40)
    ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--mask-dir')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); res = {}; cal = {}; vis = None
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, _, hid, V, cnt = wf.slot_data(A_, p, None, tmp); ex = cnt > 0
        if V.sum() < 300 or not ex.any(): continue
        bgr = np.ascontiguousarray(C[:, :, :3]); al = C[:, :, 3] >= 128
        S = axis_lines(bgr, al, run=a.run); sh = S & ex
        # 延續豁免:線元件 ≥ cont 比例落在 V = 天然線延伸進補料(補料正確延續,chunk387 r3 hair_front_left run24 案例)
        n_, lb_ = cv2.connectedComponents(S.astype(np.uint8), connectivity=8); cont = np.zeros_like(sh)
        if n_ > 1:
            tot = np.bincount(lb_.ravel(), minlength=n_); inV = np.bincount(lb_[V], minlength=n_)
            okc = inV >= a.cont * np.maximum(tot, 1); okc[0] = False; cont = sh & okc[lb_]
        sh_all = sh; sh = sh & ~cont
        dV = float(S[V].mean()); allow = max(a.nmin, a.k * dV * ex.sum())
        res[sid] = {'exposed': int(ex.sum()), 'line_V': int(S[V].sum()), 'dens_V': round(dV, 5), 'line_H': int(sh.sum()), 'line_H_cont': int(cont.sum()), 'line_H_all': int(sh_all.sum()),
                    'line_H_w': int(cnt[sh].sum()), 'allow': round(allow, 1), 'ok': bool(sh.sum() <= allow)}
        if a.calib:
            B = a.B; P = 8; Hh, Ww = V.shape; rng = np.random.default_rng(zlib.crc32(sid.encode())); Lf = cv2.GaussianBlur(lp.to_lab(bgr), (0, 0), 3)
            vy, vx = np.nonzero(cv2.erode(V.astype(np.uint8), np.ones((B + 2 * P, B + 2 * P), np.uint8)) > 0)
            sy, sx = np.nonzero(cv2.erode(V.astype(np.uint8), np.ones((B + 1, B + 1), np.uint8)) > 0)
            neg = []; pos = {}
            if len(vy) and len(sy):
                for i in rng.choice(len(vy), min(a.n, len(vy)), replace=False):
                    cy, cx = int(vy[i]), int(vx[i])
                    if not (B // 2 + P <= cy < Hh - B // 2 - P and B // 2 + P <= cx < Ww - B // 2 - P): continue
                    win = (slice(cy - B // 2 - P, cy + B // 2 + P), slice(cx - B // 2 - P, cx + B // 2 + P)); inner = (slice(P, -P), slice(P, -P))
                    neg.append(int(S[win][inner].sum())); m0 = Lf[cy, cx]; src = None
                    for j in rng.choice(len(sy), min(400, len(sy)), replace=False):
                        if not (B <= sy[j] < Hh - B and B <= sx[j] < Ww - B): continue
                        if abs(int(sy[j]) - cy) + abs(int(sx[j]) - cx) < B: continue
                        if 4 <= np.linalg.norm(Lf[sy[j], sx[j]] - m0) <= 12: src = (int(sy[j]) - B // 2, int(sx[j]) - B // 2); break
                    if src is None: continue
                    y0, x0 = cy - B // 2, cx - B // 2
                    for fe in (0, 1, 2, 3):
                        img = bgr.copy(); patch = bgr[src[0]:src[0] + B, src[1]:src[1] + B].astype(np.float32); w = np.ones((B, B), np.float32)
                        if fe: w = np.minimum(1, cv2.distanceTransform(np.pad(np.ones((B, B), np.uint8), 1), cv2.DIST_L2, 3)[1:-1, 1:-1] / (fe + 1))
                        reg = img[y0:y0 + B, x0:x0 + B].astype(np.float32)
                        img[y0:y0 + B, x0:x0 + B] = np.clip(reg * (1 - w[..., None]) + patch * w[..., None], 0, 255).astype(np.uint8)
                        pos.setdefault(f'f{fe}', []).append(int(axis_lines(img[win], al[win], run=a.run)[inner].sum()))
            cal[sid] = {'n': len(neg), 'neg_hit': round(float(np.mean(np.array(neg) >= a.nmin)), 3) if neg else None,
                        **{k: round(float(np.mean(np.array(v) >= a.nmin)), 3) for k, v in pos.items()}}
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True); cv2.imwrite(os.path.join(a.mask_dir, f'{sid}.png'), sh.astype(np.uint8) * 255)
        if vis is None: vis = np.zeros(bgr.shape, np.uint8)
        vis[ex] = np.maximum(vis[ex], (bgr[ex] * 0.5).astype(np.uint8)); vis[S & V] = (255, 128, 0); vis[sh] = (0, 0, 255)
    worst = max(res, key=lambda s: res[s]['line_H'] / max(res[s]['allow'], 1))
    out = {'AC5L': all(r['ok'] for r in res.values()), 'run': a.run, 'worst': worst, 'worst_line_H': res[worst]['line_H'],
           'sum_line_H': sum(r['line_H'] for r in res.values()), 'sum_line_H_w': sum(r['line_H_w'] for r in res.values()), 'slots': res}
    if cal: out['calib'] = cal
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    if a.png and vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k not in ('slots', 'calib')}))
    for s, r in sorted(res.items(), key=lambda kv: -kv[1]['line_H'] / max(kv[1]['allow'], 1)):
        print(f"  {s:16s} H {r['exposed']:6d} lineH {r['line_H']:4d} (w {r['line_H_w']:6d}) allow {r['allow']:7.1f} lineV {r['line_V']:4d} dV {r['dens_V']:.5f} {'OK' if r['ok'] else 'FAIL'}"
              + (f"  calib {cal[s]}" if s in cal else ''))


if __name__ == '__main__':
    main()
