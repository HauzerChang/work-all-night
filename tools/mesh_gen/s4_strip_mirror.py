#!/usr/bin/env python3
"""chunk396 (z):AC5s 絕對判 null 改良 —— 「V 側鏡像條」null。
chunk395 證實:V 內部平移的偽塊重現不了真細條處境(單側 V、另一側更深 H、常在材質交界)→ 真塊 36–74% 被旗標、目視多天然。
本工具改用「同處境」null:對每個真 untiled 塊 b,沿 b→V 方向(單側半平面 u),取 V 內與 b 等寬的同心殼
  M_o = V ∩ {o < d_b ≤ o+w} ∩ 半平面,band_o = V ∩ {o+w < d_b ≤ o+w+r} ∩ 半平面,o = 0, w, 2w, …(--shells)
(d_b = 到 b 的歐氏距離,w = b 估計條寬)。stats(M_o vs band_o) 就是「緊鄰同一邊界、同寬、同方向的天然條 vs 其外側 V」。
null 池 = 同件(--pool slot)或全件(--pool all)所有殼樣本;真塊 stats(b vs band) 用 s4_strip_gate.flag/zs 判。
--calib:正 = 真塊就地注入(同 s4_strip_gate);負 = 每塊 shell0 對「扣掉自己殼樣本」的池 → 偽陽性(留一)。
python tools/mesh_gen/s4_strip_mirror.py <layers> <work> --exp-cache d [--slots] [--calib] [--json]
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_untiled_step import small_tiles  # noqa: E402
from s4_strip_gate import lab, stats, band_of, flag, zs, inject  # noqa: E402


def shells(ys, xs, V, w, r, u, n_sh, minM, minband, shape, side=True):
    R = (n_sh + 1) * w + r + 2
    y0, x0 = max(0, ys.min() - R), max(0, xs.min() - R); y1, x1 = min(shape[0], ys.max() + R + 1), min(shape[1], xs.max() + R + 1)
    m = np.ones((y1 - y0, x1 - x0), np.uint8); m[ys - y0, xs - x0] = 0
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5); Vl = V[y0:y1, x0:x1].copy()
    if side and u is not None:
        gy, gx = np.mgrid[y0:y1, x0:x1]; Vl &= ((gy - ys.mean()) * u[0] + (gx - xs.mean()) * u[1]) > 0
    out = []
    for k in range(n_sh):
        o = k * w
        My, Mx = np.nonzero(Vl & (d > o) & (d <= o + w)); By, Bx = np.nonzero(Vl & (d > o + w) & (d <= o + w + r))
        if len(My) < minM or len(By) < minband: continue
        out.append(((My + y0, Mx + x0), (By + y0, Bx + x0)))
    return out


def rim_null(ys, xs, V, De, wb, r, K, rng, minband, excl):
    """r3:輪廓緣 null —— V ∩ {De ≤ wb}(同件剪影緣帶,扣掉受檢塊周邊 excl)上隨機取種子,取離種子最近的 |b| 個緣帶像素為一段,
    band = 該段 dilate r 後的 V ∩ {De > wb}(只取內側)。回傳 K×3 stats 陣列。"""
    R = V & (De <= wb) & ~excl; ry, rx = np.nonzero(R); n = len(ys); out = []
    if len(ry) < 3 * n: return None, R
    for _ in range(K * 4):
        if len(out) >= K: break
        j = rng.integers(len(ry)); d2 = (ry - ry[j]) ** 2 + (rx - rx[j]) ** 2
        idx = np.argpartition(d2, n)[:n]; sy, sx = ry[idx], rx[idx]
        if np.sqrt(d2[idx].max()) > 3 * np.sqrt(n): continue   # 段不連續(緣帶太碎)
        by, bx = band_of(sy, sx, V & (De > wb), r, V.shape)
        if len(by) < minband: continue
        out.append((sy, sx, by, bx))
    return out, R


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--tile', type=int, default=16); ap.add_argument('--tminpx', type=int, default=60)
    ap.add_argument('--minpx', type=int, default=20); ap.add_argument('--r', type=int, default=6); ap.add_argument('--minband', type=int, default=15)
    ap.add_argument('--shells', type=int, default=4); ap.add_argument('--wmax', type=int, default=8); ap.add_argument('--side', type=int, default=1)
    ap.add_argument('--pool', default='slot', choices=['slot', 'all']); ap.add_argument('--minpool', type=int, default=40)
    ap.add_argument('--q', type=float, default=99.5); ap.add_argument('--fl', type=float, default=4); ap.add_argument('--fab', type=float, default=4); ap.add_argument('--fhf', type=float, default=0.25)
    ap.add_argument('--gate', type=int, default=40); ap.add_argument('--calib', action='store_true')
    ap.add_argument('--defects', default='rim+10,rim-10,rim+20,rim-20,flat,blur,chroma')
    ap.add_argument('--paired', action='store_true', help='r2:統計量 = s(b) − s(shell0),null = 相鄰殼差 s(k+1) − s(k)(消去塊所在材質脈絡)')
    ap.add_argument('--rim', action='store_true', help='r3:貼剪影緣的塊(median De ≤ --rim-de)改用輪廓緣段 null(每塊 K 段)')
    ap.add_argument('--rim-de', type=float, default=4); ap.add_argument('--K', type=int, default=80)
    ap.add_argument('--json'); ap.add_argument('--key', default='AC5s_mirror')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); per = {}
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, _, hid, V, cnt = wf.slot_data(A_, p, None, tmp); ex = cnt > 0
        if not ex.any(): continue
        U = np.zeros(V.shape, bool)
        for ys, xs in small_tiles(ex, a.tile, a.tminpx).values(): U[ys, xs] = True
        if not U.any(): continue
        bgr = np.ascontiguousarray(C[:, :, :3]); Lb = lab(bgr); HF = Lb[..., 0] - cv2.GaussianBlur(Lb[..., 0], (0, 0), 1.5)
        n, lb, st, _ = cv2.connectedComponentsWithStats(U.astype(np.uint8), connectivity=8)
        De = cv2.distanceTransform(np.pad(C[:, :, 3] >= 128, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
        blobs = []; noref_px = 0; small_px = 0; nomir = 0
        for i in range(1, n):
            if st[i, 4] < a.minpx: small_px += int(st[i, 4]); continue
            ys, xs = np.nonzero(lb == i)
            r = a.r; by, bx = band_of(ys, xs, V, r, V.shape)
            if len(by) < a.minband: r = 2 * a.r; by, bx = band_of(ys, xs, V, r, V.shape)
            if len(by) < a.minband: noref_px += len(ys); continue
            v = np.array([by.mean() - ys.mean(), bx.mean() - xs.mean()]); nv = np.linalg.norm(v); u = v / nv if nv > 0.5 else None
            if u is not None: by, bx = band_of(ys, xs, V, r, V.shape, None, None, u)
            m = np.zeros((st[i, 3] + 2, st[i, 2] + 2), np.uint8); m[ys - st[i, 1] + 1, xs - st[i, 0] + 1] = 1
            din = cv2.distanceTransform(m, cv2.DIST_L2, 3); w = int(np.clip(round(2 * np.median(din[m > 0])), 2, a.wmax))
            sh = shells(ys, xs, V, w, r, u, a.shells, max(5, len(ys) // 3), a.minband, V.shape, bool(a.side))
            if not sh: nomir += 1
            s = stats(Lb, HF, ys, xs, by, bx)
            ms = [stats(Lb, HF, M[0], M[1], B[0], B[1]) for M, B in sh]
            bd = {'px': len(ys), 'bbox': [int(t) for t in st[i, :4]], 'w': w, 'r': r, 's': s, 'mir': ms, 'yx': (ys, xs), 'band': (by, bx), 'rimnull': None}
            if a.rim and float(np.median(De[ys, xs])) <= a.rim_de:
                wb = float(np.percentile(De[ys, xs], 90)) + 0.5
                ry0, rx0 = max(0, ys.min() - 3 * r), max(0, xs.min() - 3 * r); excl = np.zeros(V.shape, bool); excl[ry0:ys.max() + 3 * r + 1, rx0:xs.max() + 3 * r + 1] = True
                segs, _ = rim_null(ys, xs, V, De, wb, r, a.K + 8, np.random.default_rng(zlib.crc32(f'{sid}:{st[i, 0]}:{st[i, 1]}'.encode())), a.minband, excl)
                bi_, bj_ = band_of(ys, xs, V & (De > wb), r, V.shape)
                if segs is not None and len(segs) >= 30 + 8 and len(bi_) >= a.minband:
                    rs = np.array([stats(Lb, HF, sy, sx, sby, sbx) for sy, sx, sby, sbx in segs])
                    bd.update(rimnull=rs[:-8], rimneg=rs[-8:], band=(bi_, bj_), s=stats(Lb, HF, ys, xs, bi_, bj_), wb=wb)
                else: bd['rim_noref'] = True
            blobs.append(bd)
        per[sid] = {'blobs': blobs, 'Lb': Lb, 'HF': HF, 'bgr': bgr, 'U': int(U.sum()), 'noref_px': noref_px, 'small_px': small_px, 'nomir': nomir}
    def samp(b):   # 每塊 null 樣本
        m = [np.array(t) for t in b['mir']]
        return [m[k + 1] - m[k] for k in range(len(m) - 1)] if a.paired else m
    def stat(b, s):   # 受檢統計量
        return tuple(np.array(s) - np.array(b['mir'][0])) if a.paired else s
    if a.paired: per = {k: dict(v, blobs=[b for b in v['blobs'] if len(b['mir']) >= 1]) for k, v in per.items()}
    allpool = np.array([m for d in per.values() for b in d['blobs'] for m in samp(b)]) if per else np.zeros((0, 3))
    res = {}; cal = {'pos': {}, 'neg': []}; calp = {}
    for sid, d in per.items():
        own = np.array([m for b in d['blobs'] for m in samp(b)])
        pool = own if (a.pool == 'slot' and len(own) >= a.minpool) else allpool
        src = 'slot' if pool is own else 'all'
        fl = []; out = []
        for bi, b in enumerate(d['blobs']):
            P = b['rimnull'] if b['rimnull'] is not None else pool
            why, th = flag(stat(b, b['s']), P, a); z = zs(stat(b, b['s']), P, a)
            bb = {'px': b['px'], 'bbox': b['bbox'], 'w': b['w'], 's': [round(t, 3) for t in b['s']], 'z': [round(t, 3) for t in z], 'why': why, 'th': th, 'n_mir': len(b['mir']), 'null': 'rim' if b['rimnull'] is not None else ('rim_noref' if b.get('rim_noref') else 'mirror')}
            bb['s'] = [round(float(t), 3) for t in stat(b, b['s'])]
            out.append(bb)
            if why: fl.append(bb)
            if a.calib:
                ys, xs = b['yx']; by, bx = b['band']; Lb, HF, bgr = d['Lb'], d['HF'], d['bgr']
                cL = float(np.median(pool[:, 0])); sg = '+' if b['s'][0] >= cL else '-'
                for df in a.defects.split(',') + ['away10', 'away20', 'rim+3', 'rim-3']:
                    dd = ('rim' + sg + df[4:]) if df.startswith('away') else df
                    im = inject(bgr, ys, xs, dd)
                    L2 = Lb.copy(); L2[ys, xs] = lab(im[ys, xs].reshape(-1, 1, 3)).reshape(-1, 3)
                    H2 = L2[..., 0] - cv2.GaussianBlur(L2[..., 0], (0, 0), 1.5)
                    w2, _ = flag(stat(b, stats(L2, H2, ys, xs, by, bx)), P, a)
                    cal['pos'].setdefault(df, []).append(bool(w2)); calp.setdefault(sid, {}).setdefault(df, []).append(bool(w2))
                if b['rimnull'] is not None:
                    for s2 in b['rimneg']: cal['neg'].append(bool(flag(tuple(s2), P, a)[0])); cal.setdefault('neg_rim', []).append(cal['neg'][-1])
                    continue
                sb = samp(b)
                if sb:   # 留一負對照:本塊第一個 null 樣本對扣掉本塊樣本的池
                    keep = np.ones(len(pool), bool)
                    off = sum(len(samp(x)) for x in d['blobs'][:bi])
                    if src == 'all': off += sum(len(samp(x)) for k2, d2 in per.items() if k2 != sid and list(per).index(k2) < list(per).index(sid) for x in d2['blobs'])
                    keep[off:off + len(sb)] = False
                    cal['neg'].append(bool(flag(tuple(sb[0]), pool[keep], a)[0]))
        worst = max([b['px'] for b in fl], default=0)
        res[sid] = {'U': d['U'], 'blobs': len(out), 'flagged': len(fl), 'flag_px': sum(b['px'] for b in fl), 'worst_blob': worst, 'pool': src, 'n_pool': int(len(pool)),
                    'nomir_blobs': d['nomir'], 'noref_px': d['noref_px'], 'small_px': d['small_px'], 'ok': bool(worst <= a.gate), 'flags': fl, 'blob_list': out}
    worst = max(res, key=lambda s: res[s]['worst_blob']) if res else None
    nj = sum(r['blobs'] for r in res.values()); nf = sum(r['flagged'] for r in res.values())
    o = {a.key: all(r['ok'] for r in res.values()), 'pool': a.pool, 'n_judged': nj, 'n_flag': nf, 'flag_rate': round(nf / max(nj, 1), 4), 'worst': worst,
         'worst_blob': res[worst]['worst_blob'] if worst else 0, 'sum_flag_px': sum(r['flag_px'] for r in res.values()),
         'n_pool_all': int(len(allpool)), 'nomir_blobs': sum(r['nomir_blobs'] for r in res.values()), 'sum_noref_px': sum(r['noref_px'] for r in res.values()), 'slots': res}
    if a.calib:
        o['calib'] = {'recall': {k: round(float(np.mean(v)), 3) for k, v in cal['pos'].items()}, 'n_pos': len(next(iter(cal['pos'].values()), [])),
                      'fp_blob': round(float(np.mean(cal['neg'])), 4) if cal['neg'] else None, 'fp_rim': round(float(np.mean(cal['neg_rim'])), 4) if cal.get('neg_rim') else None,
                      'n_rim': sum(b['null'] == 'rim' for r in res.values() for b in r['blob_list']), 'n_rim_noref': sum(b['null'] == 'rim_noref' for r in res.values() for b in r['blob_list']),
                      'flag_rate_rim': round(float(np.mean([bool(b['why']) for r in res.values() for b in r['blob_list'] if b['null'] == 'rim'] or [0])), 3),
                      'flag_rate_other': round(float(np.mean([bool(b['why']) for r in res.values() for b in r['blob_list'] if b['null'] != 'rim'] or [0])), 3), 'n_neg': len(cal['neg']),
                      'per_slot': {s: {k: round(float(np.mean(v)), 2) for k, v in dd.items()} for s, dd in calp.items()}}
    if a.json: json.dump(o, open(a.json, 'w'), indent=1)
    print(json.dumps({k: v for k, v in o.items() if k not in ('slots', 'calib')}))
    if a.calib: print('calib', json.dumps({k: v for k, v in o['calib'].items() if k != 'per_slot'}))
    for s, r in res.items():
        print(f"  {s:16s} U {r['U']:5d} blobs {r['blobs']:3d} flag {r['flagged']} ({r['flag_px']}px, worst {r['worst_blob']}) pool {r['pool']}:{r['n_pool']} nomir {r['nomir_blobs']} noref {r['noref_px']}px {'OK' if r['ok'] else 'FAIL'}"
              + (f"  {o['calib']['per_slot'].get(s)}" if a.calib else ''))
        for b in r['flags'][:6]: print(f"      flag {b['px']}px {b['bbox']} w{b['w']} s={b['s']} th={b['th']} {b['why']}")


if __name__ == '__main__':
    main()
