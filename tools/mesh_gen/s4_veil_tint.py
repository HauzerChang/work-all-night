#!/usr/bin/env python3
"""chunk390 (r):AC5v 紗罩色調閘(veil tint)—— 隱藏補料在半透明蓋件(紗袖)下若取到「透過紗看的原圖」,
露出時會像蒙一層白紗:**L 等級相同時對比壓縮 + 色度下降(偏白/偏藍)**。

python tools/mesh_gen/s4_veil_tint.py <layers> <work> --exp-cache d [--slots a,b] [--calib] [--json out]
特徵(T=16 tile,Lab 正規單位):sd = 5×5 局部 L 標準差中位;ch = 色度中位;L = tile 均值。
每個 tile 與「同件 V tile 中 |ΔL| ≤ 8 者」比:r_sd = sd / median(sd_ref)、Δch = ch − median(ch_ref)(≥8 個 ref 才算)。
veil 分數 v = median(r_sd) 於一個 tile 群(每件 sheer 下曝光 H tile;或其他曝光 H tile)。
門檻 = 天然:同件 V 內空間相鄰同數量 tile 群(leave-one-out 參照)的 median r_sd / median Δch 的 p5(--pct);
AC5v(每件,群 ≥10 tile 才判)= NOT(v_sd < p5_sd)(預設只看對比;--with-chroma 另要求 v_ch < p5_ch)。
c1 隨機抽樣 null 忽略空間相關 → 天然相鄰群 FP 0.25–0.35(棄);c2 空間相鄰 null + 色度 AND → 合成紗罩召回 0.08–0.4 非單調(色度隨 L 帶變化大,棄);
c3 空間相鄰 null + 只看 r_sd → 召回 t≥0.2 全 1.0、天然相鄰群 FP 0.05–0.10(≈p5 設計值)。
chunk391 c4:+ lift_frac(群內 L>V p99+3 且無同帶參照比例 > --lift-max 0.25 → veil;暗件紗罩出帶曾被靜默略過);--tile 8 --min-tiles 5 = AC5v_t8。
--calib:正對照 = V tile 群疊合成紗罩 lab·(1−t)+g·t(g = L88 a2 b−6,t 0.2/0.35/0.5)後的同統計,報召回。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_exposure_census as ec  # noqa: E402

T = 16; G = np.array([88, 2, -6.], np.float32)


def labu(bgr):
    l = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); l[:, :, 0] *= 100 / 255; l[:, :, 1:] -= 128; return l


def tiles(a, red):
    H, W = a.shape; ny, nx = H // T, W // T
    b = a[:ny * T, :nx * T].reshape(ny, T, nx, T).transpose(0, 2, 1, 3).reshape(ny, nx, -1)
    return b.mean(2) if red == 'mean' else np.median(b, 2)


def feats_lab(lab):
    Lc = lab[:, :, 0]; mu = cv2.blur(Lc, (5, 5)); sd = np.sqrt(np.maximum(cv2.blur(Lc * Lc, (5, 5)) - mu * mu, 0))
    return tiles(Lc, 'mean'), tiles(sd, 'med'), tiles(np.hypot(lab[:, :, 1], lab[:, :, 2]), 'med')


def rel(F, vt, idx, Fq=None):
    """idx 中每個 tile 對 V 參照(|ΔL|≤8,排除自身)→ (r_sd, Δch)。Fq = 被查 tile 的特徵(合成正對照用)。"""
    L, sd, ch = F; Lq, sdq, chq = Fq if Fq is not None else F; out = []
    for i, j in idx:
        m = vt & (np.abs(L - Lq[i, j]) <= 8); m[i, j] = False
        if m.sum() < 8:
            continue
        out.append((sdq[i, j] / max(np.median(sd[m]), 1e-3), chq[i, j] - np.median(ch[m])))
    return np.array(out).reshape(-1, 2)


def lift_frac(F, vt, idx, Fq=None, margin=3.0):
    """chunk391 c4:群內「比同件 V p99 L 還亮 margin 以上、且 |ΔL|≤8 找不到 ≥8 個 V 參照」的 tile 比例。
    暗件(boot,V L p99≈10)被紗罩 t≥0.2 抬到 L≈21+ → rel() 全無參照被靜默略過(c3 召回 t0.1 1.0 / t≥0.2 0.0 非單調)。"""
    L = F[0]; Lq = (Fq if Fq is not None else F)[0]; thr = np.percentile(L[vt], 99) + margin; n = 0
    for i, j in idx:
        m = vt & (np.abs(L - Lq[i, j]) <= 8); m[i, j] = False
        n += bool(Lq[i, j] > thr and m.sum() < 8)
    return n / max(len(idx), 1)


def noref_count(F, vt, idx, Fq=None, margin=3.0):
    """chunk394 (w):群內 |ΔL|≤8 找不到 ≥8 個 V 參照的 tile 數(rel() 靜默丟棄);分 lifted(>V p99+margin,c4 lift 接手)/ unlifted(盲)。"""
    L = F[0]; Lq = (Fq if Fq is not None else F)[0]; thr = np.percentile(L[vt], 99) + margin; nl = nu = 0
    for i, j in idx:
        m = vt & (np.abs(L - Lq[i, j]) <= 8); m[i, j] = False
        if m.sum() < 8:
            if Lq[i, j] > thr: nl += 1
            else: nu += 1
    return nl, nu


def grp_stats(r):
    return (float(np.median(r[:, 0])), float(np.median(r[:, 1]))) if len(r) else (None, None)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots'); ap.add_argument('--sheer', default='sleeve_left')
    ap.add_argument('--min-tiles', type=int, default=10); ap.add_argument('--nboot', type=int, default=200); ap.add_argument('--pct', type=float, default=5)
    ap.add_argument('--tile', type=int, default=16); ap.add_argument('--lift-max', type=float, default=0.25); ap.add_argument('--calib', action='store_true'); ap.add_argument('--with-chroma', action='store_true'); ap.add_argument('--json')
    a = ap.parse_args()
    global T; T = a.tile  # chunk391 (s):小 tile 讓暗色小件(boot/skirt 在 T16 群 <10)也能判
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); res = {}; ok_all = True; skipped = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in slots or sid in a.sheer.split(','):
            continue
        C, _, hid, V, cnt = wf.slot_data(A_, p, None, tmp)
        al = C[:, :, 3] >= 128; sh = ec.sheer_cover(a.work, a.anims[0], sid, a.sheer.split(','))
        fr = lambda m: tiles(m.astype(np.float32), 'mean')
        lab = labu(np.ascontiguousarray(C[:, :, :3])); F = feats_lab(lab)
        vt = (fr(V) >= 0.7) & (fr(al) >= 0.9); ht = (fr(hid & (cnt > 0)) >= 0.5) & (fr(al) >= 0.9)
        groups = {'sheer': ht & (fr(sh) >= 0.5)}; groups['other'] = ht & ~groups['sheer']
        vidx = list(zip(*np.nonzero(vt)))
        if len(vidx) < 20:
            nh = int(ht.sum())
            if nh: skipped[sid] = {'v_tiles': len(vidx), 'h_tiles': nh}   # chunk394 (w):V 太少整件不判
            continue
        rv = rel(F, vt, vidx)
        rng = np.random.default_rng(zlib.crc32(sid.encode()))
        out = {'v_tiles': len(vidx)}
        for gname, gm in groups.items():
            gidx = list(zip(*np.nonzero(gm))); n = len(gidx)
            if n < a.min_tiles:
                out[gname] = {'tiles': n, 'judged': False}; continue
            nl_, nu_ = noref_count(F, vt, gidx)
            k = min(n, len(rv))
            # 天然 null = V 內「空間相鄰」k 個 tile 的群(H 群本身也空間相鄰;隨機抽樣忽略空間相關 → p5 過緊,c1 誤判 FP 0.25–0.35)
            VA = np.array(vidx); boot = []
            for c in rng.integers(len(vidx), size=a.nboot):
                near = [tuple(q) for q in VA[np.argsort(((VA - VA[c]) ** 2).sum(1), kind='stable')[:k]]]
                boot.append(grp_stats(rel(F, vt, near)))
            boot = np.array([b for b in boot if b[0] is not None]); p5 = np.percentile(boot, a.pct, axis=0)
            v_sd, v_ch = grp_stats(rel(F, vt, gidx)); lf = lift_frac(F, vt, gidx)
            veil_sd = v_sd is not None and v_sd < p5[0] and (not a.with_chroma or v_ch < p5[1])
            veil = veil_sd or lf > a.lift_max
            out[gname] = {'tiles': n, 'judged': True, 'r_sd': None if v_sd is None else round(v_sd, 3), 'd_ch': None if v_ch is None else round(v_ch, 2),
                          'p5_r_sd': round(float(p5[0]), 3), 'p5_d_ch': round(float(p5[1]), 2), 'lift': round(lf, 3), 'veil_sd': bool(veil_sd), 'veil': bool(veil),
                          'noref_lifted': nl_, 'noref_unlifted': nu_}
            ok_all &= not veil
            if a.calib:
                rec = {}
                for t in (0.1, 0.2, 0.35, 0.5):
                    Fv = feats_lab(lab * (1 - t) + G * t); hits = 0
                    for _ in range(40):
                        ci, cj = vidx[rng.integers(len(vidx))]
                        near = sorted(vidx, key=lambda q: (q[0] - ci) ** 2 + (q[1] - cj) ** 2)[:k]
                        s, c = grp_stats(rel(F, vt, near, Fv))
                        hits += (s is not None and s < p5[0] and (not a.with_chroma or c < p5[1])) or lift_frac(F, vt, near, Fv) > a.lift_max
                    rec[str(t)] = hits / 40
                # 負對照:V 空間相鄰群本身被判 veil 的比例(新 seed 群,≈pct² 量級)
                fp = 0
                for _ in range(40):
                    ci, cj = vidx[rng.integers(len(vidx))]
                    near = sorted(vidx, key=lambda q: (q[0] - ci) ** 2 + (q[1] - cj) ** 2)[:k]
                    s, c = grp_stats(rel(F, vt, near)); fp += (s is not None and s < p5[0] and (not a.with_chroma or c < p5[1])) or lift_frac(F, vt, near) > a.lift_max
                out[gname]['calib_recall'] = rec; out[gname]['calib_fp_spatial'] = fp / 40
        res[sid] = out
    worst = None
    for sid, o in res.items():
        for g in ('sheer', 'other'):
            q = o.get(g, {})
            if q.get('judged') and q['r_sd'] is not None and (worst is None or q['r_sd'] - q['p5_r_sd'] < worst[2]):
                worst = (sid, g, q['r_sd'] - q['p5_r_sd'])
    summ = {'tile': T, 'AC5v': bool(ok_all), 'worst': worst[0] if worst else None, 'worst_group': worst[1] if worst else None,
            'worst_margin_sd': round(worst[2], 3) if worst else None,
            'sum_noref_unlifted': sum(o[g].get('noref_unlifted', 0) for o in res.values() for g in ('sheer', 'other') if g in o),
            'sum_noref_lifted': sum(o[g].get('noref_lifted', 0) for o in res.values() for g in ('sheer', 'other') if g in o),
            'unjudged_h_tiles': sum(o[g]['tiles'] for o in res.values() for g in ('sheer', 'other') if g in o and not o[g]['judged']),
            'skipped_parts': skipped, 'parts': res}
    print(json.dumps({k: v for k, v in summ.items() if k != 'parts'}))
    for sid, o in res.items():
        print(sid, json.dumps(o, ensure_ascii=False))
    if a.json:
        json.dump(summ, open(a.json, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
