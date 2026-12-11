#!/usr/bin/env python3
"""chunk385 (k):AC5p 平塊紋理閘 —— 曝光隱藏補料(H)「顏色對、紋理平」的方斑(patch_fill/TELEA 遺留)。

AC5t(s4_texture_gate)以全件可見區當參考、看全件 flag 比例 → 被稀釋;且全件天然平區(白毛)本身也 flag。
AC5w 只看色。本閘看「同色鄰域的紋理」:

python tools/mesh_gen/s4_flat_patch.py <layers> <work> --exp-cache d [--slots a,b] [--pad 48] [--tile 12] [--k 0] [--gate 0] [--calib] [--json out] [--png vis]
每個 tile(12px,只取曝光 H 像素 ≥40):
  E   = 局部高頻能量 sqrt(box9(hp²)),hp = Y − Gauss(σ1.5)(同 AC5t)
  ref = ring(「距 V 最近距離 + pad」半徑)內、與 tile 平均色 ΔLab ≤ 15 的本件 V 像素(≥60 個,否則略過 = 無同色參考)
  ratio = median(E_tile) / median(E_ref)  → 平 = ratio < k
旗標像素 = 平 tile 的曝光 H 像素;AC5p = 每件 最大連通塊(8 連通)≤ gate(576 = 4 tile)且 平 tile 率 ≤ 3×kpct%(天然 2% → 6%;tiles<10 只看塊)。
--calib:負對照 = V 內圓盤 r∈{20,28} 洞心 tile 方塊(與真 tile 同幾何;原像素,ring 用圓盤外 V)→ 天然 ratio 分布;正對照 = 同圓盤 TELEA 填 / 均色填 → 召回。
         k auto(--k 0)= min(--kmax 0.5, 天然 p--kpct 2)(各件,種子 = crc32(slot)),回報正召回。
"""
import argparse, json, os, sys, tempfile, zlib
import cv2, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_exposure_census import lab  # noqa: E402


def energy(bgr):
    Y = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hp = Y - cv2.GaussianBlur(Y, (0, 0), 1.5)
    return np.sqrt(np.maximum(cv2.blur(hp * hp, (9, 9)), 0))


class Ref:
    """V 像素 KD 樹(座標)+ 每 V 像素 Lab、E。"""
    def __init__(self, V, L, E):
        self.vy, self.vx = np.nonzero(V); self.L = L[self.vy, self.vx]; self.E = E[self.vy, self.vx]
        self.tree = cKDTree(np.column_stack([self.vx, self.vy])) if len(self.vy) else None
        self.dist = cv2.distanceTransform((~V).astype(np.uint8), cv2.DIST_L2, 5)

    def ratio(self, ys, xs, L, E, pad, cdist=15.0, minref=60, T=12, knn=False):
        """knn=True(chunk392 fallback):不設色距上限,取 ring 內色距最近的 minref 個 V 當參照。"""
        if self.tree is None: return None
        r = float(self.dist[ys, xs].max()) + T * 0.75 + pad
        idx = np.array(self.tree.query_ball_point([xs.mean(), ys.mean()], r), int)
        if len(idx) < minref: return None
        mc = L[ys, xs].mean(0); dc = np.linalg.norm(self.L[idx] - mc, axis=1)
        if knn:
            ok = np.zeros(len(idx), bool); ok[np.argsort(dc)[:minref]] = True
        else:
            ok = dc <= cdist
        if ok.sum() < minref: return None
        er = float(np.median(self.E[idx[ok]]))
        return float(np.median(E[ys, xs])) / max(er, 0.5)


def tile_ratios(Q, ref, L, E, pad, T, fallback='none', stat=None):
    """fallback='all'(chunk392):無同色參照(ratio None)改用 ring 內全部 V 能量 —— 修「色偏 >15 的平塊 tile 靜默略過」盲區。"""
    out = []; qy, qx = np.nonzero(Q)
    if not len(qy): return out
    tid = (qy // T) * 10000 + (qx // T)
    for t in np.unique(tid):
        s = tid == t
        if s.sum() < 40: continue
        r = ref.ratio(qy[s], qx[s], L, E, pad, T=T)
        if stat is not None: stat['tiles'] = stat.get('tiles', 0) + 1
        if r is None:
            if stat is not None: stat['noref'] = stat.get('noref', 0) + 1
            if fallback == 'all':
                r = ref.ratio(qy[s], qx[s], L, E, pad, cdist=1e9, T=T)
            elif fallback == 'knn':
                r = ref.ratio(qy[s], qx[s], L, E, pad, T=T, knn=True)
        if r is not None: out.append((qy[s], qx[s], r))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slots')
    ap.add_argument('--pad', type=int, default=48); ap.add_argument('--tile', type=int, default=12)
    ap.add_argument('--k', type=float, default=0); ap.add_argument('--kmax', type=float, default=0.5); ap.add_argument('--kpct', type=float, default=2); ap.add_argument('--n', type=int, default=80)
    ap.add_argument('--gate', type=int, default=576, help='最大平塊 px(4 tile)'); ap.add_argument('--rate-k', type=float, default=3, help='平 tile 率 ≤ rate_k × kpct%%(天然期望 kpct%%)'); ap.add_argument('--calib', action='store_true')
    ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--mask-dir')
    ap.add_argument('--fallback', default='none', choices=['none', 'all', 'knn'], help='chunk392:無同色參照 tile 改用全 ring V(k 仍由同色天然分布定)')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    slots = a.slots.split(',') if a.slots else [p['id'] for p in man['parts'] if not p['id'].startswith('hair_under')]
    A = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    tmp = tempfile.mkdtemp(); rng = np.random.default_rng(0); res = {}; cal = {}; vis = None
    for p in man['parts']:
        sid = p['id']
        if sid not in slots: continue
        C, L, hid, V, cnt = wf.slot_data(A, p, None, tmp); ex = cnt > 0
        if V.sum() < 300 or not ex.any():
            continue
        bgr = np.ascontiguousarray(C[:, :, :3]); E = energy(bgr)
        if vis is None: vis = np.zeros(bgr.shape, np.uint8)
        # 天然分布(負對照)+ 正對照
        nat, nat_fb, pos_t, pos_m = [], [], [], []; rng = np.random.default_rng(zlib.crc32(sid.encode()))  # 每件獨立種子(子集執行 k 不變)
        if a.calib or a.k <= 0:
            RR = (20, 28)
            ero = cv2.erode(V.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0
            if ero.sum() < 30:  # 細件(boot_right 等):退到小洞
                RR = (10, 14); ero = cv2.erode(V.astype(np.uint8), np.ones((21, 21), np.uint8)) > 0
            vy, vx = np.nonzero(ero)
            for i in (rng.choice(len(vy), min(a.n, len(vy)), replace=False) if len(vy) else []):
                for rr in RR:  # 洞半徑(模擬隱藏深度);量洞心 tile×tile 方塊 = 與真 tile 同幾何
                    disc = np.zeros(V.shape, np.uint8); cv2.circle(disc, (int(vx[i]), int(vy[i])), rr, 1, -1); disc = (disc > 0) & V
                    h2 = a.tile // 2; core = np.zeros_like(disc); cy, cx = int(vy[i]), int(vx[i]); core[cy - h2:cy + h2, cx - h2:cx + h2] = True; core &= disc
                    if core.sum() < 40: continue
                    Vd = V & ~disc; ref = Ref(Vd, L, E); ys, xs = np.nonzero(core)
                    r0 = ref.ratio(ys, xs, L, E, a.pad, T=a.tile)
                    if r0 is None: continue
                    nat.append(r0)
                    if a.fallback != 'none': nat_fb.append(ref.ratio(ys, xs, L, E, a.pad, cdist=1e9, T=a.tile, knn=a.fallback == 'knn'))  # 天然 FP(色不限參照)
                    if a.calib:
                        tel = cv2.inpaint(bgr, disc.astype(np.uint8), 5, cv2.INPAINT_TELEA); Et = energy(tel)
                        pos_t.append(ref.ratio(ys, xs, L, Et, a.pad, T=a.tile))
                        mf = bgr.copy(); mf[disc] = bgr[disc].mean(0).astype(np.uint8); Em = energy(mf)
                        pos_m.append(ref.ratio(ys, xs, L, Em, a.pad, T=a.tile))
        k = a.k if a.k > 0 else (min(a.kmax, float(np.percentile(nat, a.kpct))) if len(nat) >= 10 else a.kmax)
        ref = Ref(V, L, E); st_ = {}; tr = tile_ratios(ex, ref, L, E, a.pad, a.tile, a.fallback, st_)
        flat = np.zeros(V.shape, bool); rs = []
        for ys, xs, r in tr:
            rs.append(r)
            if r < k: flat[ys, xs] = True
        n, lb, st, _ = cv2.connectedComponentsWithStats(flat.astype(np.uint8), connectivity=8)
        bi = int(st[1:, 4].argmax()) + 1 if n > 1 else 0
        res[sid] = {'k': round(k, 3), 'exposed': int(ex.sum()), 'tiles': len(tr), 'flat_tiles': int(sum(r < k for r in rs)),
                    'flat_px': int(flat.sum()), 'flat_w': int(cnt[flat].sum()), 'max_blob': int(st[bi, 4]) if bi else 0,
                    'blob_bbox': [int(v) for v in st[bi, :4]] if bi else None,
                    'ratio_med': round(float(np.median(rs)), 3) if rs else None, 'noref_tiles': st_.get('noref', 0)}
        if a.fallback != 'none' and nat_fb:
            fb = [x for x in nat_fb if x is not None]; res[sid]['nat_fb_flag'] = round(float(np.mean(np.array(fb) < k)), 3) if fb else None
        if a.calib and nat:
            pt = [x for x in pos_t if x is not None]; pm = [x for x in pos_m if x is not None]
            cal[sid] = {'n': len(nat), 'nat_p1': round(float(np.percentile(nat, 1)), 3), 'nat_p5': round(float(np.percentile(nat, 5)), 3),
                        'nat_flag': round(float(np.mean(np.array(nat) < k)), 3),
                        'pos_telea_hit': round(float(np.mean(np.array(pt) < k)), 3) if pt else None,
                        'pos_mean_hit': round(float(np.mean(np.array(pm) < k)), 3) if pm else None,
                        'pos_telea_med': round(float(np.median(pt)), 3) if pt else None}
        if a.mask_dir:
            os.makedirs(a.mask_dir, exist_ok=True); cv2.imwrite(os.path.join(a.mask_dir, f'{sid}.png'), flat.astype(np.uint8) * 255)
        vis[ex & ~flat] = np.maximum(vis[ex & ~flat], (bgr[ex & ~flat] * 0.5).astype(np.uint8)); vis[flat] = (255, 0, 255)
    worst = max(res, key=lambda s: res[s]['max_blob'])
    for r in res.values():
        r['rate'] = round(r['flat_tiles'] / r['tiles'], 3) if r['tiles'] else 0.0
        r['ok'] = r['max_blob'] <= a.gate and (r['tiles'] < 10 or r['rate'] <= a.rate_k * a.kpct / 100)
    out = {'AC5p': all(r['ok'] for r in res.values()), 'fallback': a.fallback, 'sum_noref_tiles': sum(r['noref_tiles'] for r in res.values()), 'gate': a.gate, 'rate_gate': a.rate_k * a.kpct / 100, 'pad': a.pad, 'worst': worst,
           'worst_blob': res[worst]['max_blob'], 'sum_flat': sum(r['flat_px'] for r in res.values()),
           'sum_flat_w': sum(r['flat_w'] for r in res.values()), 'slots': res}
    if cal: out['calib'] = cal
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
    if a.png and vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k_: v for k_, v in out.items() if k_ not in ('slots', 'calib')}))
    for s, r in sorted(res.items(), key=lambda kv: -kv[1]['max_blob']):
        print(f"  {s:16s} k {r['k']:.3f} exp {r['exposed']:6d} tiles {r['tiles']:4d} flat {r['flat_tiles']:3d} px {r['flat_px']:5d} w {r['flat_w']:6d} "
              f"blob {r['max_blob']:4d} {r['blob_bbox']} rate {r['rate']} {'OK' if r['ok'] else 'FAIL'} med {r['ratio_med']} noref {r['noref_tiles']} natfb {r.get('nat_fb_flag')}" + (f"  calib {cal[s]}" if s in cal else ''))


if __name__ == '__main__':
    main()
