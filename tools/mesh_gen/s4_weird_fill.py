#!/usr/bin/env python3
"""chunk383 (h):曝光補料「怪補料」普查 + AC5w 閘(不像本件、也不像原圖)。

AC5x(s4_exposure_census)只抓「像蓋件、不像自己」的擬態。另一類錯:隱藏補料(H)顏色既不在本件附近的色域內、
也不是原圖色(例:TELEA 長距離外推混出的灰紫、別件色漏入)。動作中露出 = 一塊不屬於任何東西的顏色。

python tools/mesh_gen/s4_weird_fill.py <layers> <src.png> <work> [--json out] [--mask-dir d] [--png vis] [--exp-cache d]
      [--lam 0.15] [--thr 0(auto)|T] [--thr-floor 12] [--thr-k 1.5] [--leave-r 15] [--gate 40] [--calib]
判據(每個 H 像素,Lab):
  d_loc = min over 本件 V 像素 ‖ΔLab‖² + (λ·‖Δxy‖)² 的平方根 —— 「附近有沒有同色的本件可見像素」(局部色域距離;λ=0.15:100px 外 = 15 Lab)。
  d_cov = ‖Lab − 原圖‖。weird = d_loc > thr 且 d_cov ≥ 12(像原圖的歸 AC5x 管)。
  只計曝光(四動畫 count>0)、open 2×2,AC5w = 每件曝光怪塊最大連通塊 ≤ gate。
--calib:門檻校準。負對照 = 本件 V 像素留一圓盤(r=6)當假 H,以「圓盤外」V 算 d_loc → 天然分布(thr 取各件 p99.5 上限);
        正對照 = 曝光 H 區放 7×7 方塊,色取「別件 V 色」中與本件 V 色域最近距離 ≥ 30 者(且與原圖差 ≥ 12)→ 召回。
"""
import argparse, json, os, sys, tempfile
import cv2, numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from s4_exposure_census import exposure, lab, W0, H0  # noqa: E402


def load_part(layers, p):
    im = cv2.imread(os.path.join(layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    C = np.zeros((H0, W0, 4), np.uint8); C[y:y + h, x:x + w] = im
    return C


RING = {'on': True, 'tile': 24, 'pad': 48, 'pin': 0, 'pin_mode': 'both', 'pin_enc': 0.8, 'hl': 0.0, 'hl_cap': 0.0}


def pin_islands(V, al, P, enc=0.8):
    """chunk437 (p6):V 中「被本件 H 包住的小島」(8 連通 ≤P px,外圍 1px 中落在本件 α 內者 ≥enc 比例)。
    典型 = 前件針孔透出的後件像素;它是否可見只取決於前件有沒有收孔,不該決定後件深 H 的 ring 半徑/參照(chunk436 機制)。"""
    out = np.zeros_like(V)
    if P <= 0: return out
    n, lb, st, _ = cv2.connectedComponentsWithStats(V.astype(np.uint8), connectivity=8)
    k = np.ones((3, 3), np.uint8)
    for i in np.nonzero(st[1:, 4] <= P)[0] + 1:
        x, y, w, h = st[i, :4]; y0, x0 = max(y - 1, 0), max(x - 1, 0); y1, x1 = y + h + 1, x + w + 1
        c = (lb[y0:y1, x0:x1] == i).astype(np.uint8); ring = (cv2.dilate(c, k) > 0) & (c == 0)
        if ring.any() and al[y0:y1, x0:x1][ring].mean() >= enc:
            out[y0:y1, x0:x1] |= c.astype(bool)
    return out


def dloc(L, V, Q, lam, k=1, al=None):
    """Q: bool mask of query pixels;回傳 Q 處 d_loc(全畫布 float,非 Q = 0)。
    ring 模式(預設,chunk383 r2):每 tile 只看「距 V 最近距離 + pad」半徑內的 V 像素,純色距 —— 大隱藏區內部不因離 V 遠而被判怪
    (λ 模式在 tails_mass 袖下 60–100px 深的 H 光距離就貢獻 9–15)。"""
    if RING['on']:
        return dring(L, V, Q, al)
    vy, vx = np.nonzero(V); qy, qx = np.nonzero(Q)
    out = np.zeros(V.shape, np.float32)
    if len(vy) == 0 or len(qy) == 0:
        out[Q] = 999; return out
    Fv = np.column_stack([L[vy, vx], lam * vx, lam * vy]); Fq = np.column_stack([L[qy, qx], lam * qx, lam * qy])
    d, _ = cKDTree(Fv).query(Fq, k=1)
    out[qy, qx] = d
    return out


def dring(L, V, Q, al=None):
    out = np.zeros(V.shape, np.float32); qy, qx = np.nonzero(Q)
    if len(qy) == 0: return out
    Vr = V  # 半徑錨
    if RING['pin'] > 0 and al is not None:
        isl = pin_islands(V, al, RING['pin'], RING['pin_enc'])
        if isl.any() and (V & ~isl).any():
            Vr = V & ~isl
            if RING['pin_mode'] == 'both': V = Vr
    vy, vx = np.nonzero(V)
    if len(vy) == 0: out[Q] = 999; return out
    RING['_lmax'] = float(L[vy, vx, 0].max())
    dist = cv2.distanceTransform((~Vr).astype(np.uint8), cv2.DIST_L2, 5)
    T = RING['tile']; tid = (qy // T) * 10000 + (qx // T)
    tv = cKDTree(np.column_stack([vx, vy]))
    for t in np.unique(tid):
        sel = tid == t; ys, xs = qy[sel], qx[sel]
        cy, cx = ys.mean(), xs.mean(); r = float(dist[ys, xs].max()) + T * 0.75 + RING['pad']
        idx = tv.query_ball_point([cx, cy], r)
        cols = L[vy[idx], vx[idx]]
        d, _ = cKDTree(cols).query(L[ys, xs], k=1)
        if RING['hl'] > 0:  # chunk437 (p6b):只「比參照亮」方向的 L 打折(高光容忍);上限 = 本件 V 全域 L 最大 + hl_cap
            q = L[ys, xs].astype(np.float32); cf = cols.astype(np.float32)
            dk, ik = cKDTree(np.column_stack([cf[:, 0] * RING['hl'], cf[:, 1:]])).query(np.column_stack([q[:, 0] * RING['hl'], q[:, 1:]]), k=min(32, len(cf)))
            ik = np.atleast_2d(ik.T).T if ik.ndim == 1 else ik
            c = cf[ik]; dl = q[:, None, 0] - c[:, :, 0]; dl = np.where(dl > 0, dl * RING['hl'], -dl)
            da = np.sqrt(dl ** 2 + ((q[:, None, 1:] - c[:, :, 1:]) ** 2).sum(-1)).min(1)
            capok = q[:, 0] <= RING['_lmax'] + RING['hl_cap']
            d = np.where(capok, np.minimum(d, da), d)
        out[ys, xs] = d
    return out


def ring_gamut(L, V, Q, ex, thr, cmin, nsamp=2000):
    """chunk442 (p7):AC5w 結構盲區診斷(只報告)。每個含曝光的 H tile,用與 dring 相同的 ring(半徑錨 = 全 V)
    算「本件 V 全域色(抽樣)中,離 ring 內 V 色 < thr 的比例」= 覆蓋率 cov。cov ≥ cmin = 本件任何自身色搬到這裡都「局部合理」,
    AC5w 對錯位移植(自身遠處色)結構性盲 —— 只剩離色域色(紫/灰)抓得到,要目視。回傳 (盲 tile 數, 盲曝光 px, cov 中位, tile 清單)。"""
    qy, qx = np.nonzero(Q); vy, vx = np.nonzero(V)
    if len(qy) == 0 or len(vy) == 0: return 0, 0, None, []
    pal = L[vy, vx][np.random.default_rng(1).choice(len(vy), min(nsamp, len(vy)), replace=False)]
    dist = cv2.distanceTransform((~V).astype(np.uint8), cv2.DIST_L2, 5); T = RING['tile']
    tid = (qy // T) * 10000 + (qx // T); tv = cKDTree(np.column_stack([vx, vy])); covs = []; bt = 0; bp = 0; lst = []
    for t in np.unique(tid):
        sel = tid == t; ys, xs = qy[sel], qx[sel]; ne = int(ex[ys, xs].sum())
        if ne == 0: continue
        r = float(dist[ys, xs].max()) + T * 0.75 + RING['pad']; idx = tv.query_ball_point([xs.mean(), ys.mean()], r)
        cov = float((cKDTree(L[vy[idx], vx[idx]]).query(pal)[0] < thr).mean()); covs.append(cov)
        if cov >= cmin:
            bt += 1; bp += ne; lst.append([int(t // 10000) * T, int(t % 10000) * T, round(cov, 3), ne])
    return bt, bp, (round(float(np.median(covs)), 3) if covs else None), lst


def slot_data(a, p, src, tmp):
    sid = p['id']; C = load_part(a.layers, p); al = C[:, :, 3] >= 128
    cache = os.path.join(a.exp_cache, f'{sid}.npz') if a.exp_cache else None
    if cache and os.path.exists(cache):
        z = np.load(cache); front, cnt = z['front'], z['cnt']
    else:
        front, cnt = exposure(a.layers, a.work, a.anims, sid, tmp)
        if cache:
            os.makedirs(a.exp_cache, exist_ok=True); np.savez_compressed(cache, front=front, cnt=cnt)
    hid = al & front; cnt = cnt * hid; V = al & ~hid
    L = lab(np.ascontiguousarray(C[:, :, :3]))
    return C, L, hid, V, cnt


def analyse(a):
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); src = lab(cv2.imread(a.src))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    tmp = tempfile.mkdtemp(); res = {}; vis = cv2.imread(a.src).copy(); cal = {}
    rng = np.random.default_rng(0)
    data = {p['id']: slot_data(a, p, src, tmp) for p in man['parts'] if p['id'] in slots}
    for sid, (C, L, hid, V, cnt) in data.items():
        ex = cnt > 0
        nat = None
        if (a.calib or a.thr <= 0) and V.sum() > 200:
            # 負對照:V 內圓盤(r=leave_r)留一 → 天然 d_loc 分布
            vy, vx = np.nonzero(V); nat = []
            for i in rng.choice(len(vy), min(40, len(vy)), replace=False):
                disc = np.zeros_like(V); cv2.circle(disc.view(np.uint8), (int(vx[i]), int(vy[i])), a.leave_r, 1, -1); disc = disc.astype(bool) & V
                dd = dloc(L, V & ~disc, disc, a.lam, al=C[:, :, 3] >= 128); nat.extend(dd[disc].tolist())
        # 門檻:固定(--thr>0)或 auto = max(floor, k·天然 p99.5)(--thr 0)
        thr = a.thr if a.thr > 0 else max(a.thr_floor, a.thr_k * float(np.percentile(nat, 99.5))) if nat else a.thr_floor
        d = dloc(L, V, hid, a.lam, al=C[:, :, 3] >= 128); dc = np.linalg.norm(L - src, axis=2)
        weird = hid & (d > thr) & (dc >= a.cov); we = weird & ex
        we_c = cv2.morphologyEx(we.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n, lb, st, _ = cv2.connectedComponentsWithStats(we_c, connectivity=8)
        bi = int(st[1:, 4].argmax()) + 1 if n > 1 else 0
        res[sid] = {'thr': round(thr, 1), 'hidden': int(hid.sum()), 'exposed': int(ex.sum()), 'weird': int(weird.sum()), 'weird_exp': int(we.sum()),
                    'weird_exp_w': int(cnt[we].sum()), 'weird_max_blob': int(st[bi, 4]) if bi else 0,
                    'blob_bbox': [int(v) for v in st[bi, :4]] if bi else None,
                    'dloc_exp_med': round(float(np.median(d[ex])), 1) if ex.any() else None,
                    'dloc_exp_p95': round(float(np.percentile(d[ex], 95)), 1) if ex.any() else None}
        if a.pin_diag > 0 and res[sid]['weird_max_blob'] > a.gate:
            # chunk437 (p6):只在不過時加報 —— 把 V 針孔小島移出半徑錨/參照重算;翻成過 = 判讀取決於小島錨(前件收孔即翻),
            # 須目視裁定(不是豁免:島區深 20–70px 的錯位移植召回在 pin 下 0–3/12,見 knowledge/s4-ac5w-anchor-diag.md)
            sv = dict(RING); RING['pin'] = a.pin_diag
            d2 = dloc(L, V, hid, a.lam, al=C[:, :, 3] >= 128); RING.clear(); RING.update(sv)
            we2 = cv2.morphologyEx((hid & (d2 > thr) & (dc >= a.cov) & ex).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
            n2, _, st2, _ = cv2.connectedComponentsWithStats(we2, connectivity=8)
            bp = int(st2[1:, 4].max()) if n2 > 1 else 0
            isl = pin_islands(V, C[:, :, 3] >= 128, a.pin_diag)
            res[sid].update({'blob_pin': bp, 'anchor_sensitive': bp <= a.gate, 'islands_px': int(isl.sum())})
        if a.gamut_diag > 0:
            gb, gp, gm, gl = ring_gamut(L, V, hid, ex, thr, a.gamut_diag)
            res[sid].update({'gamut_blind_tiles': gb, 'gamut_blind_exp': gp, 'gamut_blind_frac': round(gp / max(int(ex.sum()), 1), 3),
                             'gamut_cov_med': gm, 'gamut_blind_yx': gl})
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True)
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}.png'), (lb > 0).astype(np.uint8) * 255)
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}_all.png'), weird.astype(np.uint8) * 255)
            cv2.imwrite(os.path.join(a.mask_dir, f'{sid}_H.png'), hid.astype(np.uint8) * 255)
        vis[ex & ~we] = (vis[ex & ~we] * 0.5 + np.array([0, 128, 0])).astype(np.uint8); vis[we] = (0, 255, 255)
        if a.calib and nat:
            # 正對照:曝光 H 中放 7×7 別件色方塊
            others = np.concatenate([data[o][1][data[o][3]][::50] for o in data if o != sid])
            vv = L[V][::5]; dd_o, _ = cKDTree(vv).query(others); cand = others[dd_o >= a.pos_gap]
            if len(cand) < 20:  # 本件色域太廣(tails_mass)→ 合成離色域色:本件 V 色 ± 偏移,取色域距離 ≥ pos_gap
                base = vv[rng.integers(len(vv), size=4000)]; off = rng.normal(0, 1, (4000, 3)); off /= np.linalg.norm(off, axis=1, keepdims=True)
                syn = np.clip(base + off * rng.uniform(a.pos_gap, 2 * a.pos_gap, (4000, 1)), [0, 0, 0], [255, 255, 255])
                dsy, _ = cKDTree(vv).query(syn); cand = syn[dsy >= a.pos_gap]
            ey, exx = np.nonzero(ex & (cv2.erode(hid.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)); hit = 0; tot = 0
            for i in (rng.choice(len(ey), min(16, len(ey)), replace=False) if len(ey) and len(cand) else []):
                col = cand[rng.integers(len(cand))]; L2 = L.copy(); y0, x0 = ey[i], exx[i]
                L2[y0 - 3:y0 + 4, x0 - 3:x0 + 4] = col; sq = np.zeros_like(V); sq[y0 - 3:y0 + 4, x0 - 3:x0 + 4] = True
                if (np.linalg.norm(src[sq] - col, axis=1) < a.cov).mean() > 0.5:
                    continue
                d2 = dloc(L2, V, sq, a.lam, al=C[:, :, 3] >= 128); tot += 1; hit += int(((d2 > thr) & sq).sum() >= 25)
            cal[sid] = {'nat_p99': round(float(np.percentile(nat, 99)), 1), 'nat_p995': round(float(np.percentile(nat, 99.5)), 1),
                        'nat_flag_frac': round(float(np.mean(np.array(nat) > thr)), 4), 'pos_hit': hit, 'pos_n': tot}
    worst = max(res, key=lambda k: res[k]['weird_max_blob'])
    out = {'AC5w': all(r['weird_max_blob'] <= a.gate for r in res.values()), 'gate': a.gate, 'thr': a.thr, 'lam': a.lam,
           'worst': worst, 'worst_blob': res[worst]['weird_max_blob'],
           'sum_weird_exp': sum(r['weird_exp'] for r in res.values()), 'sum_weird_exp_w': sum(r['weird_exp_w'] for r in res.values()),
           'slots': res}
    if cal:
        out['calib'] = cal
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
    if a.png:
        cv2.imwrite(a.png, np.hstack([cv2.imread(a.src), vis]))
    print(json.dumps({k: v for k, v in out.items() if k not in ('slots', 'calib')}))
    for k, r in sorted(res.items(), key=lambda kv: -kv[1]['weird_exp_w']):
        print(f"  {k:16s} hid {r['hidden']:6d} exp {r['exposed']:6d} weird {r['weird']:5d} weird_exp {r['weird_exp']:5d} "
              f"w {r['weird_exp_w']:6d} blob {r['weird_max_blob']:4d} {r['blob_bbox']} dloc med/p95 {r['dloc_exp_med']}/{r['dloc_exp_p95']}"
              + (f"  calib {cal[k]}" if k in cal else '')
              + (f"  GAMUT blind {r['gamut_blind_tiles']}t/{r['gamut_blind_exp']}px ({r['gamut_blind_frac']}) cov_med {r['gamut_cov_med']}" if 'gamut_blind_exp' in r else '')
              + (f"  ANCHOR blob_pin {r['blob_pin']} sensitive {r['anchor_sensitive']} islands {r['islands_px']}px" if 'blob_pin' in r else ''))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('src'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--slots'); ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--mask-dir'); ap.add_argument('--exp-cache')
    ap.add_argument('--lam', type=float, default=0.15); ap.add_argument('--no-ring', action='store_true', help='用舊 λ 時空距離(r1)')
    ap.add_argument('--ring-pad', type=int, default=48)
    ap.add_argument('--ref-pin', type=int, default=0, help='chunk437 (p6):>0 = 被本件 H 包住的 V 小島(≤N px,前件針孔透出)不當 ring 半徑錨/參照;0 = 舊行為(bit-exact)')
    ap.add_argument('--pin-mode', default='both', choices=['both', 'radius'], help='both = 小島同時不當參照;radius = 只不當半徑錨')
    ap.add_argument('--pin-enc', type=float, default=0.8)
    ap.add_argument('--pin-diag', type=int, default=0, help='chunk437:>0 = 不過的件另報 blob_pin/anchor_sensitive(V 針孔小島 ≤N px 移出錨後重算;只報告不改判)')
    ap.add_argument('--gamut-diag', type=float, default=0, help='chunk442 (p7):>0 = 每件另報 ring 色域覆蓋率 ≥ 此值的曝光 tile(錯位移植結構盲區;只報告不改判);0 = 舊行為(bit-exact)')
    ap.add_argument('--hl', type=float, default=0, help='chunk437 (p6b):>0 = 比 ring 參照亮的 ΔL 乘此權重(高光容忍);0 = 舊行為')
    ap.add_argument('--hl-cap', type=float, default=0, help='高光容忍只在 L ≤ 本件 V 全域最大 L + cap 時生效')
    ap.add_argument('--thr', type=float, default=0, help='>0 固定;0 = auto:每件 max(--thr-floor, --thr-k × 天然 p99.5)')
    ap.add_argument('--thr-floor', type=float, default=12); ap.add_argument('--thr-k', type=float, default=1.5)
    ap.add_argument('--cov', type=float, default=12); ap.add_argument('--gate', type=int, default=40)
    ap.add_argument('--calib', action='store_true'); ap.add_argument('--leave-r', type=int, default=15, help='負對照留一圓盤半徑(r=6 低估大隱藏區的天然距離)'); ap.add_argument('--pos-gap', type=float, default=30, help='正對照色與本件 V 色域最近距離下限')
    a = ap.parse_args(); RING['on'] = not a.no_ring; RING['pad'] = a.ring_pad
    RING['pin'] = a.ref_pin; RING['pin_mode'] = a.pin_mode; RING['pin_enc'] = a.pin_enc; RING['hl'] = a.hl; RING['hl_cap'] = a.hl_cap
    analyse(a)


if __name__ == '__main__':
    try:
        main()
    except BrokenPipeError:  # | head -1
        sys.stdout = None
