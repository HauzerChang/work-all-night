#!/usr/bin/env python3
"""chunk395 (x):AC5s 細條曝光閘 —— AC5b/AC5p/AC5o 等 tile 型閘對「小曝光 tile(<60px)」靜默不判(v53 共 6235px);
端到端注入(s4_untiled_inject)證實 rim±10 / flat / blur 注入在 hair/skirt/choker/leg 細條上**沒有任何閘**抓到。

每件 U = untiled 曝光(16px tile 內曝光 <60px 的像素);每個 U 連通塊 b(≥ --minpx):
  band = 同件 V ∩ dilate(b, r) \\ b(< --minband 時 r 加倍一次,仍不足 → noref 計數,不判)
  dL  = median L(b) − median L(band)                  (光暈 / 暗邊)
  dab = ‖median ab(b) − median ab(band)‖               (色偏)
  hf  = log( sd(L − G_σ1.5 L)|b / sd(...)|band )       (變平 / 糊)
  形狀匹配 null:b 的形狀平移到「形狀全在 V(erode inset)」的 K 個位置,用同法(band 取 V)算三量 → 每塊自己的 null。
  旗標 = |dL| > max(--fl, q_hi(|dL|null)) 或 dab > max(--fab, q_hi) 或 hf < min(−--fhf, q_lo(hf null))(q = --q,預設 99.5/0.5)。
AC5s = 每件旗標塊最大面積 ≤ --gate(40,同 AC5w/AC5x blob 閘)。
--calib:正 = 每個真塊就地注入 rim±10/±20、flat、blur、chroma+20(ab 沿 b* 偏移),同 null 判 → 召回;
         負 = 每塊抽一個 null 外的新平移位置(偽塊)→ 假陽性率。
python tools/mesh_gen/s4_strip_gate.py <layers> <work> --exp-cache d [--slots] [--calib] [--json]
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_untiled_step import small_tiles  # noqa: E402


def lab(bgr):
    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); L[..., 0] *= 100 / 255.; L[..., 1:] -= 128
    return L


def stats(Lab, HF, ys, xs, by, bx):
    a = Lab[ys, xs]; b = Lab[by, bx]
    dL = float(np.median(a[:, 0]) - np.median(b[:, 0]))
    dab = float(np.linalg.norm(np.median(a[:, 1:], 0) - np.median(b[:, 1:], 0)))
    hf = float(np.log((HF[ys, xs].std() + 0.3) / (HF[by, bx].std() + 0.3)))
    return dL, dab, hf


def band_of(ys, xs, V, r, shape, De=None, dr=None, u=None):
    y0, x0 = max(0, ys.min() - r), max(0, xs.min() - r); y1, x1 = min(shape[0], ys.max() + r + 1), min(shape[1], xs.max() + r + 1)
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); m[ys - y0, xs - x0] = 1
    d = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0
    bd = d & (m == 0) & V[y0:y1, x0:x1]
    if De is not None: dd = De[y0:y1, x0:x1]; bd &= (dd >= dr[0]) & (dd <= dr[1])   # 等邊距:只取與塊同「離 alpha 邊緣距離」的 V
    by, bx = np.nonzero(bd); by, bx = by + y0, bx + x0
    if u is not None and len(by):   # 單側帶:只取塊質心往 u 方向的半平面(模擬真細條「一側 V、一側更深 H」)
        k = (by - ys.mean()) * u[0] + (bx - xs.mean()) * u[1] > 0; by, bx = by[k], bx[k]
    return by, bx


def drange(De, ys, xs, tol):
    d = De[ys, xs]; return (float(np.percentile(d, 10)) - tol, float(np.percentile(d, 90)) + tol)


def null_of(ys, xs, Vin, V, Lab, HF, r, rng, K, minband, De=None, tol=1.0, kmin=30, cover=1.0, u=None):
    oy, ox = ys - ys.min(), xs - xs.min(); hh, ww = oy.max() + 1, ox.max() + 1; H, W = V.shape
    if H <= hh + 2 * r or W <= ww + 2 * r: return None
    vy, vx = np.nonzero(Vin[r:H - hh - r, r:W - ww - r]); out = []; tries = 0
    if not len(vy): return None
    md = float(np.median(De[ys, xs])) if De is not None else None
    if De is not None:   # 錨點預篩:錨點 + 形狀中位點的邊距 ≈ md
        cy, cx = int(np.median(oy)), int(np.median(ox)); dd = De[vy + r + cy, vx + r + cx]; k = np.abs(dd - md) <= tol + 1
        vy, vx = vy[k], vx[k]
        if not len(vy): return None
    while len(out) < K and tries < K * 30:
        tries += 1; j = rng.integers(len(vy)); y0, x0 = vy[j] + r, vx[j] + r
        ny, nx = y0 + oy, x0 + ox
        inV = Vin[ny, nx]
        if inV.mean() < cover: continue
        ny, nx = ny[inV], nx[inV]
        if De is not None and abs(float(np.median(De[ny, nx])) - md) > tol: continue
        Vm = V.copy(); Vm[ny, nx] = False
        by, bx = band_of(ny, nx, Vm, r, V.shape, De, drange(De, ny, nx, tol) if De is not None else None, u)
        if len(by) < minband: continue
        out.append(stats(Lab, HF, ny, nx, by, bx))
    return np.array(out) if len(out) >= kmin else None


def flag(s, nl, a):
    thL = max(a.fl, np.percentile(np.abs(nl[:, 0]), a.q)); thab = max(a.fab, np.percentile(nl[:, 1], a.q)); thhf = min(-a.fhf, np.percentile(nl[:, 2], 100 - a.q))
    why = []
    if abs(s[0]) > thL: why.append('L')
    if s[1] > thab: why.append('ab')
    if s[2] < thhf: why.append('hf')
    return why, (round(thL, 2), round(thab, 2), round(thhf, 3))


def zs(s, nl, a):
    """相對 null 中心的標準化偏離(1 = 到達絕對門檻寬度)。"""
    c = np.median(nl, 0)
    wL = max(a.fl, np.percentile(np.abs(nl[:, 0] - c[0]), a.q)); wab = max(a.fab, np.percentile(nl[:, 1], a.q) - c[1]); whf = max(a.fhf, c[2] - np.percentile(nl[:, 2], 100 - a.q))
    return (abs(s[0] - c[0]) / wL, max(0., s[1] - c[1]) / wab, max(0., c[2] - s[2]) / whf)


def worse(z, z0, a, hf=None, hf0=None):
    """回歸判定:任一量 z 比基線增加 ≥ --dz 且新 z ≥ --zmin;另 hf(log HF sd 比)比基線降 ≥ --dhf-raw → 'flat'(紋理流失,不論絕對位置)。"""
    w = [k for k, n, o in zip(('L', 'ab', 'hf'), z, z0) if n - o >= a.dz and n >= a.zmin]
    if hf is not None and hf0 is not None and hf0 - hf >= a.dhf_raw: w.append('flat')
    return w


def inject(bgr, ys, xs, d):
    im = bgr.copy()
    if d.startswith('rim') or d == 'chroma':
        L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
        if d == 'chroma': L[ys, xs, 2] = np.clip(L[ys, xs, 2] + 20, 0, 255)
        else: L[ys, xs, 0] = np.clip(L[ys, xs, 0] + float(d[3:]) * 2.55, 0, 255)
        im[ys, xs] = cv2.cvtColor(L.astype(np.uint8), cv2.COLOR_LAB2BGR)[ys, xs]
    elif d == 'flat': im[ys, xs] = im[ys, xs].mean(0)
    elif d == 'blur': im[ys, xs] = cv2.GaussianBlur(im, (0, 0), 3)[ys, xs]
    return im


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--tile', type=int, default=16); ap.add_argument('--tminpx', type=int, default=60)
    ap.add_argument('--minpx', type=int, default=20); ap.add_argument('--r', type=int, default=6); ap.add_argument('--minband', type=int, default=15)
    ap.add_argument('--inset', type=int, default=1); ap.add_argument('--K', type=int, default=150); ap.add_argument('--q', type=float, default=99.5)
    ap.add_argument('--fl', type=float, default=4); ap.add_argument('--fab', type=float, default=4); ap.add_argument('--fhf', type=float, default=0.25)
    ap.add_argument('--oneside', type=int, default=1); ap.add_argument('--cover', type=float, default=0.85, help='偽塊至少此比例落在 V(只用那部分)'); ap.add_argument('--iso', type=float, default=-1, help='等邊距容差 px(<0 關閉 = r1 版)')
    ap.add_argument('--gate', type=int, default=40); ap.add_argument('--all-exposed', action='store_true', help='U = 全部曝光(不限小 tile)')
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--defects', default='rim+10,rim-10,rim+20,rim-20,flat,blur,chroma')
    ap.add_argument('--baseline', help='基線 json(同工具輸出);有則 AC5s = 無「新旗標且惡化」塊 > gate(回歸閘),絕對旗標只報告')
    ap.add_argument('--dhf-raw', type=float, default=0.5); ap.add_argument('--dz', type=float, default=0.5); ap.add_argument('--zmin', type=float, default=0.75)
    ap.add_argument('--json'); ap.add_argument('--key', default='AC5s')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); res = {}; cal = {'pos': {}, 'neg': [], 'dpos': {}}; calp = {}
    base = {}
    if a.baseline:
        for sid, v in json.load(open(a.baseline))['slots'].items():
            for b in v['blob_list']: base[(sid, tuple(b['bbox']), b['px'])] = (b['z'], b['s'][2])
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, _, hid, V, cnt = wf.slot_data(A_, p, None, tmp); ex = cnt > 0
        if not ex.any(): continue
        U = np.zeros(V.shape, bool)
        if a.all_exposed: U = ex.copy()
        else:
            for ys, xs in small_tiles(ex, a.tile, a.tminpx).values(): U[ys, xs] = True
        if not U.any(): continue
        bgr = np.ascontiguousarray(C[:, :, :3]); Lb = lab(bgr); HF = Lb[..., 0] - cv2.GaussianBlur(Lb[..., 0], (0, 0), 1.5)
        al = C[:, :, 3] >= 128
        De = cv2.distanceTransform(np.pad(al, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1] if a.iso >= 0 else None
        Vin = cv2.erode(V.astype(np.uint8), np.ones((2 * a.inset + 1,) * 2, np.uint8)) > 0
        n, lb, st, _ = cv2.connectedComponentsWithStats(U.astype(np.uint8), connectivity=8)
        rng = np.random.default_rng(zlib.crc32(sid.encode()))
        blobs = []; noref = 0; noref_px = 0; nonull = 0; small_px = 0
        for i in range(1, n):
            if st[i, 4] < a.minpx: small_px += int(st[i, 4]); continue
            ys, xs = np.nonzero(lb == i)
            dr = drange(De, ys, xs, a.iso) if De is not None else None
            r = a.r; by, bx = band_of(ys, xs, V, r, V.shape, De, dr)
            if len(by) < a.minband: r = 2 * a.r; by, bx = band_of(ys, xs, V, r, V.shape, De, dr)
            if len(by) < a.minband: noref += 1; noref_px += len(ys); continue
            u = None
            if a.oneside:
                v = np.array([by.mean() - ys.mean(), bx.mean() - xs.mean()]); nv = np.linalg.norm(v)
                if nv > 0.5: u = v / nv; by, bx = band_of(ys, xs, V, r, V.shape, De, dr, u)
            rng = np.random.default_rng(zlib.crc32(f'{sid}:{st[i, 0]}:{st[i, 1]}:{st[i, 4]}'.encode()))   # 每塊固定種子
            nl = null_of(ys, xs, Vin, V, Lb, HF, r, rng, a.K, a.minband, De, max(a.iso, 0), cover=a.cover, u=u)
            if nl is None: nonull += 1; noref_px += len(ys); continue
            s = stats(Lb, HF, ys, xs, by, bx); why, th = flag(s, nl, a)
            z = zs(s, nl, a)
            bb = {'px': len(ys), 'bbox': [int(v) for v in st[i, :4]], 's': [round(v, 3) for v in s], 'z': [round(v, 3) for v in z], 'th': th, 'why': why, 'r': r}
            z0 = base.get((sid, tuple(bb['bbox']), bb['px']))
            bb['base'] = 'match' if z0 is not None else ('new' if a.baseline else None)
            bb['worse'] = (worse(z, z0[0], a, s[2], z0[1]) if z0 is not None else []) if a.baseline else None   # 新塊(無基線對應)只報告:絕對判 null 失準(真塊 ~40% 旗標、目視多天然)
            blobs.append(bb)
            if a.calib:
                cL = float(np.median(nl[:, 0])); sg = '+' if s[0] >= cL else '-'
                for d in a.defects.split(',') + ['away10', 'away20', 'rim+3', 'rim-3', 'noise2']:
                    dd = ('rim' + sg + d[4:]) if d.startswith('away') else d
                    if dd == 'noise2':
                        im = bgr.copy(); nz = np.random.default_rng(len(ys)).normal(0, 2, (len(ys), 1)); im[ys, xs] = np.clip(im[ys, xs] + nz, 0, 255).astype(np.uint8)
                    else: im = inject(bgr, ys, xs, dd)
                    L2 = Lb.copy(); L2[ys, xs] = lab(im[ys, xs].reshape(-1, 1, 3)).reshape(-1, 3)
                    H2 = L2[..., 0] - cv2.GaussianBlur(L2[..., 0], (0, 0), 1.5)
                    s2 = stats(L2, H2, ys, xs, by, bx); w2, _ = flag(s2, nl, a)
                    cal['dpos'].setdefault(d, []).append(bool(worse(zs(s2, nl, a), z, a, s2[2], s[2])))
                    cal['pos'].setdefault(d, []).append(bool(w2)); calp.setdefault(sid, {}).setdefault(d, []).append(bool(w2))
                nl2 = null_of(ys, xs, Vin, V, Lb, HF, r, np.random.default_rng(rng.integers(1 << 30)), 8, a.minband, De, max(a.iso, 0), kmin=4, cover=a.cover, u=u)
                if nl2 is not None:
                    for s2 in nl2: cal['neg'].append(bool(flag(tuple(s2), nl, a)[0]))
        fl = [b for b in blobs if b['why']]
        gl = [b for b in blobs if b['worse']] if a.baseline else fl
        worst = max([b['px'] for b in gl], default=0)
        res[sid] = {'U': int(U.sum()), 'blobs': len(blobs), 'flagged': len(fl), 'flag_px': sum(b['px'] for b in fl), 'worst_blob': worst,
                    'worse_blobs': len(gl) if a.baseline else None, 'worse_px': sum(b['px'] for b in gl) if a.baseline else None, 'new_blobs': sum(b['base'] == 'new' for b in blobs) if a.baseline else None, 'new_flag_abs': sum(b['base'] == 'new' and bool(b['why']) for b in blobs) if a.baseline else None, 'noref_blobs': noref, 'noref_px': noref_px, 'nonull_blobs': nonull, 'small_px': small_px, 'ok': bool(worst <= a.gate),
                    'flags': [b for b in fl], 'blob_list': blobs}
    worst = max(res, key=lambda s: res[s]['worst_blob']) if res else None
    out = {a.key: all(r['ok'] for r in res.values()), 'mode': 'delta' if a.baseline else 'abs', 'gate': a.gate,
           'n_judged': sum(r['blobs'] for r in res.values()), 'n_flag_abs': sum(r['flagged'] for r in res.values()), 'worst': worst, 'worst_blob': res[worst]['worst_blob'] if worst else 0,
           'sum_flag_px': sum(r['flag_px'] for r in res.values()), 'sum_U': sum(r['U'] for r in res.values()),
           'sum_noref_px': sum(r['noref_px'] for r in res.values()), 'sum_small_px': sum(r['small_px'] for r in res.values()), 'slots': res}
    if a.calib:
        out['calib'] = {'recall': {k: round(float(np.mean(v)), 3) for k, v in cal['pos'].items()},
                        'recall_delta': {k: round(float(np.mean(v)), 3) for k, v in cal['dpos'].items()}, 'n_pos': len(next(iter(cal['pos'].values()), [])),
                        'fp_blob': round(float(np.mean(cal['neg'])), 4) if cal['neg'] else None, 'n_neg': len(cal['neg']),
                        'per_slot': {s: {k: round(float(np.mean(v)), 2) for k, v in d.items()} for s, d in calp.items()}}
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ('slots', 'calib')}))
    if a.baseline: print('delta', json.dumps({'worse_blobs': sum(r['worse_blobs'] for r in res.values()), 'worse_px': sum(r['worse_px'] for r in res.values()), 'new_blobs': sum(r['new_blobs'] for r in res.values()), 'new_flag_abs': sum(r['new_flag_abs'] for r in res.values())}))
    if a.calib: print('calib', json.dumps({k: v for k, v in out['calib'].items() if k != 'per_slot'}))
    for s, r in res.items():
        print(f"  {s:16s} U {r['U']:5d} blobs {r['blobs']:3d} flag {r['flagged']} ({r['flag_px']}px, worst {r['worst_blob']}) noref {r['noref_blobs']}/{r['noref_px']}px nonull {r['nonull_blobs']} small {r['small_px']} {'OK' if r['ok'] else 'FAIL'}"
              + (f"  {out['calib']['per_slot'].get(s)}" if a.calib else ''))
        for b in r['flags'][:8]: print(f"      flag {b['px']}px {b['bbox']} s={b['s']} th={b['th']} {b['why']}")


if __name__ == '__main__':
    main()
