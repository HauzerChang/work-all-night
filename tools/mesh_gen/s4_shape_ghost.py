#!/usr/bin/env python3
"""chunk427 (i2d):形狀幽靈 AC5h —— 後件 H 內的 α 邊(切件剪影)沿蓋件輪廓 Γ 平行(= 切圖時沿遮擋物輪廓切、補 α 只外擴固定幾 px),
動畫曝光到該邊時,後件剪影 = 蓋件舊輪廓的平移(RGB 修補改不到;AC5g/AC5r 看 RGB 都看不到)。

  sil   = 件 α≥128 的 1px 邊;法線 n_α = α 有號距離梯度(σ1.5)
  Γ     = front(bake_census 遮罩,--opaque 250)邊界;法線 n_Γ = front 有號距離梯度(σ2)
  E     = sil ∩ front ∩ dilate(exposed, --edil)(動畫中會被看見的 H 內剪影)
  par   = d_Γ ≤ --dmax ∧ |n_α·n_Γ| > --cos(與 Γ 平行且貼近)
  test  = E 中 par 比例(count 加權 = 曝光幀數加權,--unweighted 取消)
  null  = 本件 V 剪影(sil \\ front)對「front 平移 (dd∈{8,16,24,40} × 12 向)」同樣量(sel = 平移 front 內、d ≤ dmax)→ 每個平移一個比例;
          thr = max(--floor, p{--pct}),零樣本平移略過。
  AC5h(每件 E ≥ --minpx 且 null 有效平移 ≥ 8 才判):test ≤ thr。合池:全部可判件 Σpar/ΣE 對各件 thr 的 E 加權均值。
--calib:trunc{k} = H 內 α 改成「front 侵蝕 k px 以外」(合成沿 Γ 切,正對照);perturb{s} = H 側剪影以平滑隨機場(σ 8px、振幅 s px)擾動(負對照:非 Γ 形狀);
        ext{k} = H 內 α 往外擴 k px(限 front 內,= 修法候選;E 應下降)。

python tools/mesh_gen/s4_shape_ghost.py <layers> --mask-dir <bc> [--parts] [--json] [--png] [--calib]
"""
import argparse, json, os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4_ridge_ghost import canvas, normal, W0, H0


def silnorm(al, s=1.5):
    a8 = al.astype(np.uint8); sil = al & (cv2.erode(a8, np.ones((3, 3), np.uint8)) == 0)
    sa = cv2.distanceTransform(1 - a8, cv2.DIST_L2, 5) - cv2.distanceTransform(a8, cv2.DIST_L2, 5)
    sa = cv2.GaussianBlur(sa.astype(np.float32), (0, 0), s); gy, gx = np.gradient(sa); nr = np.hypot(gx, gy) + 1e-6
    return sil, gx / nr, gy / nr


def par_map(fr, sx, sy, a, al=None):
    """chunk427 r2:只算「內部 Γ」= Γ 外側緊鄰本件可見 α(V)的段;Γ 外側是背景(角色外輪廓,前後件共用剪影)時
    後件剪影貼 Γ 是天然的(r1 perturb 負對照誤報主因)。al=None → 全 Γ(r1 行為)。"""
    f8 = fr.astype(np.uint8); d = cv2.distanceTransform(f8, cv2.DIST_L2, 5); nfx, nfy = normal(fr)
    if al is not None and a.interior:
        G = fr & (cv2.erode(f8, np.ones((3, 3), np.uint8)) == 0)
        Vn = cv2.dilate((al & ~fr).astype(np.uint8), np.ones((2 * a.gi + 1,) * 2, np.uint8)) > 0
        Gi = (G & Vn).astype(np.uint8)
        d = np.where(fr, cv2.distanceTransform(1 - Gi, cv2.DIST_L2, 5), 1e9)
    return (d <= a.dmax) & (np.abs(sx * nfx + sy * nfy) > a.cos), d


def measure(al, mk, a):
    fr = mk['front']; sil, sx, sy = silnorm(al)
    expd = cv2.dilate(mk['exposed'].astype(np.uint8), np.ones((2 * a.edil + 1,) * 2, np.uint8)) > 0
    par, d = par_map(fr, sx, sy, a, al)
    E = sil & fr & expd & (d <= a.dmax)  # r2:同 null 的選取(貼內部 Γ dmax 內)
    w = np.ones(E.shape, np.float32) if a.unweighted else np.maximum(1, mk['count']).astype(np.float32)
    if a.edil > 0 and not a.unweighted:  # 剪影像素本身可能在 exposed 外 1px:用鄰域最大曝光幀數
        w = np.maximum(w, cv2.dilate(mk['count'].astype(np.float32), np.ones((2 * a.edil + 1,) * 2, np.uint8)))
    n = int(E.sum()); test = float((par[E] * w[E]).sum() / max(1e-6, w[E].sum())) if n else 0.0
    return dict(E=n, par=int((par & E).sum()), test=round(test, 3)), E, par, sil, sx, sy


def null_fracs(al, mk, sil, sx, sy, a):
    fr = mk['front']; V = sil & ~fr; out = []
    for dd in (8, 16, 24, 40):
        for th in np.linspace(0, 2 * np.pi, 12, endpoint=False):
            M = np.float32([[1, 0, dd * np.cos(th)], [0, 1, dd * np.sin(th)]])
            fs = cv2.warpAffine(fr.astype(np.uint8), M, (W0, H0), flags=cv2.INTER_NEAREST) > 0
            par, d = par_map(fs, sx, sy, a, al)
            m = V & fs & (d <= a.dmax)
            if m.sum() < a.minpx: continue
            out.append(float(par[m].mean()))
    return np.array(out)


def judge(r, nul, a):
    if len(nul) < 8 or r['E'] < a.minpx: r.update(judged=False, n_null=int(len(nul)), pass_=True); return r
    thr = max(a.floor, float(np.percentile(nul, a.pct)))
    r.update(judged=True, n_null=int(len(nul)), null_p50=round(float(np.median(nul)), 3), thr=round(thr, 3), pass_=bool(r['test'] <= thr),
             margin=round(thr - r['test'], 3))
    return r


def variants(al, mk, a):
    fr = mk['front']; f8 = fr.astype(np.uint8); out = {}
    expd = cv2.dilate(mk['exposed'].astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
    zone = fr & expd  # 只改曝光附近的 H(其餘保持原樣)
    for k in a.trunc_k:
        core = cv2.erode(f8, np.ones((2 * k + 1,) * 2, np.uint8)) > 0  # 離 Γ ≥k 的 front
        # 正對照:沿 Γ 切後再補回「Γ 外擴 k」= H 內剪影恰為 Γ 平移 k(先把 H 內 α 擴滿到 zone,再切)
        full = al | (zone & (cv2.dilate(al.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0))
        out[f'trunc{k}'] = np.where(zone, full & ~core, al)
    sd = (cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(1 - al.astype(np.uint8), cv2.DIST_L2, 5)).astype(np.float32)
    for amp in (3, 6):
        for seed in (0, 1, 2):
            # r3:σ8 振幅 3px 斜率只 ~20°(仍多半 <18° = 平行)→ 不是「非 Γ 形狀」;改 σ --pert-sigma(預設 4)
            nz = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, al.shape).astype(np.float32), (0, 0), a.pert_sigma)
            nz *= amp / (nz.std() + 1e-6)
            out[f'perturb{amp}_s{seed}'] = np.where(zone, sd + nz > 0, al)
    for k in (4, 8):  # 全件 front 內膨脹(s4_shape_ghost_fix 只在旗標邊附近擴);只報告,不是正/負對照
        out[f'ext{k}'] = al | (fr & (cv2.dilate(al.astype(np.uint8), np.ones((2 * k + 1,) * 2, np.uint8)) > 0))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('--mask-dir', required=True)
    ap.add_argument('--parts', default=''); ap.add_argument('--json'); ap.add_argument('--png'); ap.add_argument('--calib', action='store_true')
    ap.add_argument('--dmax', type=float, default=6); ap.add_argument('--cos', type=float, default=0.95)
    ap.add_argument('--edil', type=int, default=1); ap.add_argument('--minpx', type=int, default=40)
    ap.add_argument('--pct', type=float, default=97); ap.add_argument('--floor', type=float, default=0.2)
    ap.add_argument('--unweighted', action='store_true')
    ap.add_argument('--no-interior', dest='interior', action='store_false'); ap.add_argument('--gi', type=int, default=2)
    ap.add_argument('--pert-sigma', type=float, default=4)
    ap.add_argument('--trunc-k', type=int, nargs='+', default=[1, 2, 3])
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = {p['id']: p for p in man['parts']}
    parts = a.parts.split(',') if a.parts else [p['id'] for p in man['parts'] if p['z'] > 0]
    res = {}; vis = None
    if a.png:
        src = cv2.imread('assets/jiuwei_yanlian_char_crop.png'); vis = (src * 0.5).astype(np.uint8)
    for pid in parts:
        f = os.path.join(a.mask_dir, f'{pid}.npz')
        if not os.path.exists(f): continue
        mk = dict(np.load(f)); al = canvas(a.layers, P[pid])[..., 3] >= 128
        r, E, par, sil, sx, sy = measure(al, mk, a)
        if r['E'] == 0: continue
        nul = null_fracs(al, mk, sil, sx, sy, a); judge(r, nul, a)
        if a.calib and r['judged']:
            rec = {}
            for k, al2 in variants(al, mk, a).items():
                r2 = measure(al2, mk, a)[0]; rec[k] = dict(E=r2['E'], test=r2['test'], flag=bool(r2['test'] > r['thr'] and r2['E'] >= a.minpx))
            r['calib'] = rec
        res[pid] = r
        if vis is not None:
            vis[E & ~par] = (0, 200, 0); vis[E & par] = (0, 0, 255) if not r['pass_'] else (0, 200, 255)
    J = {k: r for k, r in res.items() if r['judged']}
    SE = sum(r['E'] for r in J.values())
    pool = dict(n_parts=len(J), E=SE, test=round(sum(r['test'] * r['E'] for r in J.values()) / max(1, SE), 3),
                thr=round(sum(r['thr'] * r['E'] for r in J.values()) / max(1, SE), 3))
    pool['pass_'] = bool(pool['test'] <= pool['thr'])
    if a.calib and J:  # 合池校準:各案 Σ test·E / ΣE vs Σ thr·E / ΣE
        pc = {}
        for k in next(iter(J.values())).get('calib', {}):
            Ek = sum(r['calib'][k]['E'] for r in J.values()); t = sum(r['calib'][k]['test'] * r['calib'][k]['E'] for r in J.values()) / max(1, Ek)
            th = sum(r['thr'] * r['calib'][k]['E'] for r in J.values()) / max(1, Ek)
            pc[k] = dict(E=Ek, test=round(t, 3), thr=round(th, 3), flag=bool(t > th))
        pool['calib'] = pc
    worst = max(J, key=lambda k: (not J[k]['pass_'], -J[k]['margin'])) if J else None
    out = {'AC5h': all(r['pass_'] for r in J.values()), 'AC5h_pool': pool['pass_'], 'worst': worst,
           'worst_margin': J[worst]['margin'] if worst else 0, 'n_judged': len(J), 'n_flag': sum(not r['pass_'] for r in J.values()), 'pool': pool, 'parts': res}
    if a.json: json.dump(out, open(a.json, 'w'), indent=1, ensure_ascii=False)
    if vis is not None: cv2.imwrite(a.png, vis)
    print(json.dumps({k: v for k, v in out.items() if k != 'parts'}))
    for k, r in res.items(): print(f'{k:18s}', {kk: vv for kk, vv in r.items() if kk != 'calib'})
    if a.calib:
        for k, r in res.items():
            if 'calib' in r: print(f'  calib {k:16s}', ' '.join(f"{c}:{v['test']:.2f}{'X' if v['flag'] else '.'}({v['E']})" for c, v in r['calib'].items()))


if __name__ == '__main__':
    main()
