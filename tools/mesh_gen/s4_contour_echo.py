#!/usr/bin/env python3
"""chunk389 (p):AC5e 蓋件輪廓回聲閘 —— 隱藏補料(H)沿「蓋件輪廓」留下的殘影線 / 色帶。

症狀(v50 目視):tails_mass 袖下 H 內,沿 sleeve_left 袖口外緣殘留一條暗/橘輪廓線 + 薰衣草紗色帶;
動作時袖口移開,露出「袖子形狀的影子」。AC5x 對 sleeve_left 紗袖豁免、AC5w 色在 ring 色域內、紋理閘看不到方向 → 盲區。

判據:輪廓 Γ = 本件 alpha 內、蓋件聯集(front)的邊界。每個 Γ 像素沿法線取剖面 t∈[-R,R](t<0 = 蓋件內 = H 側)。
  16px tile 內平均剖面(Lab)→ 特徵:
    step  = ‖mean(t∈[-6,-1]) − mean(t∈[1,6])‖(輪廓兩側色帶落差;蓋件形狀色帶)
    ridge = |L(t∈[-2,0]) − ½(L(t∈[-8,-4]) + L(t∈[2,6]))|(貼輪廓的細線)
  null(天然):同一組 Γ 平移到本件 V 內(整條剖面在 V)→ 同特徵分布;thr = max(floor, p99)。
  flagged tile = step>thr_s 或 ridge>thr_r,且 H 側曝光(count>0 的 H 佔剖面 H 段 ≥50%)。
  AC5e(每件,Γ tile ≥5):flag 率 ≤ max(0.05, 3×null 率) 且最大相連群 ≤ 3。
--calib:正對照 = (a) H 側 t∈[-8,0] 換回原圖(蓋件被抄進補料)、(b) 合成 2px 暗線 ΔL −15 於 t∈[-2,-1] → 召回。

python tools/mesh_gen/s4_contour_echo.py <layers> <work> --exp-cache d [--slots a,b] [--json out] [--png vis] [--calib] [--src assets/..png]
"""
import argparse, json, os, sys, tempfile
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_exposure_census import lab  # noqa: E402

R = 8; T = 16


def contour(front, al):
    """Γ:front 邊界(front 內側 1px)∩ 本件 alpha;法線指向 front 外。"""
    f = front.astype(np.uint8)
    din = cv2.distanceTransform(f, cv2.DIST_L2, 5); dout = cv2.distanceTransform(1 - f, cv2.DIST_L2, 5)
    sd = cv2.GaussianBlur((dout - din).astype(np.float32), (0, 0), 2.0)
    gy, gx = np.gradient(sd); nrm = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
    G = front & (cv2.erode(f, np.ones((3, 3), np.uint8)) == 0) & al
    return G, gx / nrm, gy / nrm


def profiles(Lab, ys, xs, nx, ny):
    ts = np.arange(-R, R + 1, dtype=np.float32)
    X = (xs[:, None] + nx[:, None] * ts[None]).astype(np.float32); Y = (ys[:, None] + ny[:, None] * ts[None]).astype(np.float32)
    P = np.stack([cv2.remap(Lab[..., c], X, Y, cv2.INTER_LINEAR) for c in range(3)], -1)
    return P, X, Y


def feats(P):
    i0 = R
    A = P[:, i0 - 6:i0].mean(1); B = P[:, i0 + 1:i0 + 7].mean(1)
    step = np.linalg.norm(A - B, axis=-1)
    Lr = P[:, i0 - 2:i0 + 1, 0].mean(1); Lb = 0.5 * (P[:, i0 - 8:i0 - 3, 0].mean(1) + P[:, i0 + 2:i0 + 7, 0].mean(1))
    return step, np.abs(Lr - Lb)


def tile_feats(P, ys, xs, ok, min_px=8):
    tid = (ys // T) * 10000 + (xs // T); out = []
    for t in np.unique(tid[ok]):
        s = ok & (tid == t)
        if s.sum() < min_px: continue
        st, rd = feats(P[s].mean(0, keepdims=True))
        out.append((int(t // 10000), int(t % 10000), float(st[0]), float(rd[0]), np.nonzero(s)[0]))
    return out


def valid(mask, X, Y, sl):
    xi = np.clip(np.round(X[:, sl]).astype(int), 0, mask.shape[1] - 1); yi = np.clip(np.round(Y[:, sl]).astype(int), 0, mask.shape[0] - 1)
    return mask[yi, xi]


def groups(cells):
    S = set(cells); seen = set(); best = 0
    for c in S:
        if c in seen: continue
        st = [c]; seen.add(c); n = 0
        while st:
            a = st.pop(); n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    b = (a[0] + dy, a[1] + dx)
                    if b in S and b not in seen: seen.add(b); st.append(b)
        best = max(best, n)
    return best


def analyse_slot(sid, C, Lab, hid, V, cnt, src=None, calib=False, floor_s=6.0, floor_r=4.0, rng=None):
    al = C[..., 3] >= 128; front = hid.copy()  # 本件 alpha 內被蓋 = H;front 邊界 ∩ alpha = H/V 交界 + H 內蓋件洞
    # 蓋件聯集在 alpha 外的部分不影響剖面(alpha 外 → 剖面無效)
    G, nx, ny = contour(front, al)
    ys, xs = np.nonzero(G)
    if len(ys) < 40: return None
    P, X, Y = profiles(Lab, ys, xs, nx[ys, xs], ny[ys, xs])
    inH = valid(hid, X, Y, slice(0, R)).mean(1) >= 0.7          # H 側(t<0)在 H
    inV = valid(V, X, Y, slice(R + 1, 2 * R + 1)).mean(1) >= 0.7  # 外側在本件 V(H/V 交界)
    inH2 = valid(hid, X, Y, slice(R + 1, 2 * R + 1)).mean(1) >= 0.7  # 外側仍在 H(H 內蓋件洞輪廓)
    ex = valid(cnt > 0, X, Y, slice(0, R)).mean(1) >= 0.5
    ok = inH & (inV | inH2)
    # null:Γ 平移進 V
    nulls = []
    for dx, dy in [(a * np.cos(th), a * np.sin(th)) for a in (24, 40, 64) for th in np.linspace(0, 2 * np.pi, 12, endpoint=False)]:
        ys2 = ys + dy; xs2 = xs + dx
        P2, X2, Y2 = profiles(Lab, ys2.astype(np.float32), xs2.astype(np.float32), nx[ys, xs], ny[ys, xs])
        okn = valid(V, X2, Y2, slice(0, 2 * R + 1)).mean(1) >= 0.95
        for ty, tx, st, rd, _ in tile_feats(P2, np.round(ys2).astype(int), np.round(xs2).astype(int), okn):
            nulls.append((st, rd))
    nulls = np.array(nulls) if nulls else np.zeros((0, 2))
    if len(nulls) >= 30:
        ts = max(floor_s, float(np.percentile(nulls[:, 0], 99))); tr = max(floor_r, float(np.percentile(nulls[:, 1], 99)))
        nrate = float(((nulls[:, 0] > ts) | (nulls[:, 1] > tr)).mean())
    else:
        ts, tr, nrate = 12.0, 8.0, 0.0
    tiles = tile_feats(P, ys, xs, ok & ex)
    flag = [(ty, tx, st, rd) for ty, tx, st, rd, _ in tiles if st > ts or rd > tr]
    rate = len(flag) / max(1, len(tiles)); grp = groups([(a, b) for a, b, _, _ in flag])
    lim = max(0.05, 3 * nrate)
    r = {'n_tiles': len(tiles), 'n_null': int(len(nulls)), 'thr_step': round(ts, 2), 'thr_ridge': round(tr, 2), 'null_rate': round(nrate, 4),
         'flag': len(flag), 'rate': round(rate, 3), 'group': grp, 'lim': round(lim, 3),
         'flag_tiles': [[a * T, b * T, round(c, 1), round(d, 1)] for a, b, c, d in flag],
         'pass': bool(len(tiles) < 5 or (rate <= lim and grp <= 3))}
    if calib and src is not None:
        rec = {}
        for kind in ('orig', 'line'):
            L2 = Lab.copy()
            if kind == 'orig':
                band = np.zeros(hid.shape, np.uint8)
                for t in range(0, R + 1):
                    xi = np.clip(np.round(xs - nx[ys, xs] * t).astype(int), 0, hid.shape[1] - 1); yi = np.clip(np.round(ys - ny[ys, xs] * t).astype(int), 0, hid.shape[0] - 1)
                    band[yi, xi] = 1
                band = cv2.dilate(band, np.ones((2, 2), np.uint8)).astype(bool) & hid
                L2[band] = src[band]
            else:
                band = np.zeros(hid.shape, np.uint8)
                for t in (1, 2):
                    xi = np.clip(np.round(xs - nx[ys, xs] * t).astype(int), 0, hid.shape[1] - 1); yi = np.clip(np.round(ys - ny[ys, xs] * t).astype(int), 0, hid.shape[0] - 1)
                    band[yi, xi] = 1
                band = band.astype(bool) & hid; L2[band, 0] -= 15
            P3, _, _ = profiles(L2, ys, xs, nx[ys, xs], ny[ys, xs])
            tt = tile_feats(P3, ys, xs, ok)
            rec[kind] = round(sum(1 for *_, st, rd, _i in [(a, b, c, d, e) for a, b, c, d, e in tt] if st > ts or rd > tr) / max(1, len(tt)), 3)
        # 負:現狀全 Γ(不限曝光)
        r['recall'] = rec
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work'); ap.add_argument('--exp-cache', required=True)
    ap.add_argument('--slots', default=''); ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--calib', action='store_true')
    ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    A = argparse.Namespace(layers=a.layers, work=a.work, anims=['Idle', 'Head_Tilt', 'Arm_Sway', 'Tail_Swish'], exp_cache=a.exp_cache)
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    src = lab(cv2.imread(a.src)) if a.calib else None
    tmp = tempfile.mkdtemp(); res = {}
    vis = cv2.imread(a.src) if a.png else None
    for p in man['parts']:
        if p['id'] not in slots: continue
        C, Lab, hid, V, cnt = wf.slot_data(A, p, None, tmp)
        r = analyse_slot(p['id'], C, Lab.astype(np.float32), hid, V, cnt, src.astype(np.float32) if src is not None else None, a.calib)
        if r is None: continue
        res[p['id']] = r
        if vis is not None:
            for x, y, *_ in [(b, a_, c, d) for a_, b, c, d in r['flag_tiles']]:
                cv2.rectangle(vis, (x, y), (x + T - 1, y + T - 1), (0, 0, 255), 1)
    worst = max(res, key=lambda k: (not res[k]['pass'], res[k]['rate'])) if res else None
    out = {'AC5e': all(r['pass'] for r in res.values()), 'worst': worst, 'worst_rate': res[worst]['rate'] if worst else 0,
           'worst_group': res[worst]['group'] if worst else 0, 'sum_flag': sum(r['flag'] for r in res.values()), 'slots': res}
    s = json.dumps(out, ensure_ascii=False, indent=1)
    if a.json: open(a.json, 'w').write(s)
    if vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k != 'slots'}))
    for k, r in res.items():
        print(k, {kk: vv for kk, vv in r.items() if kk != 'flag_tiles'})


if __name__ == '__main__':
    main()
