#!/usr/bin/env python3
"""chunk385 (k):平塊「紋理注入」修補 —— 保留補料低頻色(AC5w/AC5x 色判據不動),只把本件可見區(V)同色處的高頻細節搬進來。

python tools/mesh_gen/s4_hf_inject.py <layers> <slot> <mask.png(全畫布,>0 = 目標)> <out_full_canvas.png>
      --exp-cache d [--sigma 2.5] [--radius 140] [--grow 4] [--feather 3] [--gain 1.0] [--seed 0]
每個目標連通塊(外擴 grow px、限本件 α≥128):
  搜尋位移 (dx,dy)(|d| ≤ radius,步 3px):位移後整塊落在 V(侵蝕 2px)內;
  代價 = 色差(塊低頻均值 vs 來源低頻均值 ΔLab)+ 0.5×邊能量不足懲罰 → 取最佳。
  out = LP_σ(現補料) + gain × (src − LP_σ(src))(位移後);羽化 feather px 與原圖混合。
輸出全畫布 RGBA(只改目標像素;之後交 s4_hidden_merge 只收 setup 被蓋的 H 像素)。
"""
import argparse, json, os, sys, tempfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
from s4_exposure_census import lab  # noqa: E402
from s4_flat_patch import energy  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('slot'); ap.add_argument('mask'); ap.add_argument('out')
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--work', default='')
    ap.add_argument('--sigma', type=float, default=2.5); ap.add_argument('--radius', type=int, default=140)
    ap.add_argument('--grow', type=int, default=4); ap.add_argument('--feather', type=int, default=3); ap.add_argument('--gain', type=float, default=1.0); ap.add_argument("--ew", type=float, default=8.0, help="來源紋理不足懲罰權重")
    ap.add_argument('--ef-hi', type=float, default=0.0, help='chunk407 (h2):>0 時來源能量比 > ef_hi 也罰(ew×超出量);AC5t_r crack = 搬來的毛尖 HF 過強(預設 0 = 舊行為逐位元同)')
    ap.add_argument('--split', type=int, default=0, help='chunk392:>0 時把 > split² 像素的塊切成 split×split 格各自搜尋(大塊整體放不進 V → src null)')
    ap.add_argument('--full', action='store_true', help='chunk421 (i2):整塊搬移(含低頻)+ 塊均色平移;同材質烤入的幽靈輪廓在低頻(σ2.5 LP 保留 → HF 注入無效)')
    ap.add_argument('--ow', type=float, default=0.0, help='chunk421:>0 時代價加 ow×sin²(來源塊方向 − 目標周邊 V 期望方向)(結構張量,倍角)')
    ap.add_argument('--max-dlab', type=float, default=0.0, help='chunk421:>0 時最佳來源 ΔLab > 此值的塊不動(無同色來源 → 搬了反而出 crack)')
    ap.add_argument('--e-cap', type=float, default=0.0, help='chunk431 (i7):>0 時注入後逐像素能量限幅 —— 目標像素 E_out > e_cap×Eref 處把 HF 縮成 e_cap×Eref/E_out(縮放圖 σ2 平滑);gain 撐 AC5p_knn、cap 壓 AC5t_r crack(預設 0 = 舊行為逐位元同)')
    ap.add_argument('--hf-clip', type=float, default=0.0, help='chunk431 (i7):>0 時注入的 gain×HF 逐像素逐通道限幅到 ±(本件 V 的 |HF| 第 hf_clip 百分位);砍來源塊內單點高反差筆觸(暗白條 = crack),保留一般毛紋(預設 0 = 關)')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == a.slot)
    A = argparse.Namespace(layers=a.layers, work=a.work, anims=['Idle', 'Head_Tilt', 'Arm_Sway', 'Tail_Swish'], exp_cache=a.exp_cache)
    C, L, hid, V, cnt = wf.slot_data(A, P, None, tempfile.mkdtemp()); al = C[:, :, 3] >= 128
    bgr = C[:, :, :3].astype(np.float32); H, W = V.shape
    LP = cv2.GaussianBlur(bgr, (0, 0), a.sigma); HF = bgr - LP; Llp = lab(np.clip(LP, 0, 255).astype(np.uint8)); E = energy(C[:, :, :3].copy())
    Vok = cv2.erode(V.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    tgt = cv2.imread(a.mask, 0) > 0
    tgt = (cv2.dilate(tgt.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.grow + 1,) * 2)) > 0) & hid & al
    n, lb = cv2.connectedComponents(tgt.astype(np.uint8), connectivity=8)
    if a.split > 0:  # 大塊依格切開,重新編號
        g = (np.arange(H)[:, None] // a.split) * 1000 + (np.arange(W)[None, :] // a.split); lb2 = np.zeros_like(lb); k = 0
        for c in range(1, n):
            m = lb == c
            if m.sum() <= a.split * a.split: k += 1; lb2[m] = k; continue
            for gv in np.unique(g[m]): k += 1; lb2[m & (g == gv)] = k
        lb, n = lb2, k + 1
    out = bgr.copy(); Eref = float(np.median(E[V])); log = []
    hcl = float(np.percentile(np.abs(HF[V]), a.hf_clip)) if a.hf_clip > 0 else 0.0
    if a.ow > 0:  # 結構張量(倍角)— 期望方向取目標塊周邊 V(r=30)
        Lg = cv2.GaussianBlur(L[..., 0].astype(np.float32), (0, 0), 1.0)
        gx = cv2.Sobel(Lg, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Lg, cv2.CV_32F, 0, 1, ksize=3)
        J1, J2 = gx * gx - gy * gy, 2 * gx * gy
        def odir(m):
            v = np.array([J1[m].sum(), J2[m].sum()]); return v / (np.linalg.norm(v) + 1e-6)
    for c in range(1, n):
        ys, xs = np.nonzero(lb == c)
        if len(ys) < 20: continue
        mc = Llp[ys, xs].mean(0); best = None
        if a.ow > 0:
            blk = np.zeros((H, W), np.uint8); blk[ys, xs] = 1
            ring = (cv2.dilate(blk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))) > 0) & V
            oexp = odir(ring)
        for dy in range(-a.radius, a.radius + 1, 3):
            for dx in range(-a.radius, a.radius + 1, 3):
                sy, sx = ys + dy, xs + dx
                if sy.min() < 0 or sx.min() < 0 or sy.max() >= H or sx.max() >= W: continue
                if not Vok[sy, sx].all(): continue
                dc = float(np.linalg.norm(Llp[sy, sx].mean(0) - mc)); ef = float(np.median(E[sy, sx])) / Eref
                cost = dc + a.ew * max(0.0, 0.8 - ef) + (a.ew * max(0.0, ef - a.ef_hi) if a.ef_hi > 0 else 0.0)
                if a.ow > 0:
                    v = np.array([J1[sy, sx].sum(), J2[sy, sx].sum()]); v /= (np.linalg.norm(v) + 1e-6)
                    cost += a.ow * 0.5 * (1 - float(v @ oexp))  # = sin²(Δθ)
                if best is None or cost < best[0]: best = (cost, dy, dx, dc, ef)
        if best is None:
            log.append({'comp': c, 'px': len(ys), 'src': None}); continue
        _, dy, dx, dc, ef = best
        if a.max_dlab > 0 and dc > a.max_dlab:
            log.append({'comp': c, 'px': int(len(ys)), 'src': None, 'skip_dLab': round(dc, 1)}); tgt[ys, xs] = False; continue
        if a.full:
            out[ys, xs] = bgr[ys + dy, xs + dx] + (LP[ys, xs].mean(0) - LP[ys + dy, xs + dx].mean(0))
        else:
            hf = a.gain * HF[ys + dy, xs + dx]
            out[ys, xs] = LP[ys, xs] + (np.clip(hf, -hcl, hcl) if hcl > 0 else hf)
        log.append({'comp': c, 'px': int(len(ys)), 'dy': dy, 'dx': dx, 'dLab': round(dc, 1), 'E_src': round(ef, 2), 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]})
    if a.e_cap > 0:
        Eo = energy(np.clip(out, 0, 255).astype(np.uint8)); lim = a.e_cap * Eref
        sc = np.where(tgt & (Eo > lim), lim / np.maximum(Eo, 1e-6), 1.0).astype(np.float32)
        sc = np.minimum(cv2.GaussianBlur(sc, (0, 0), 2.0), np.where(tgt, 1.0, 1.0)).astype(np.float32)
        sc = np.where(tgt, sc, 1.0)[..., None]; LPo = cv2.GaussianBlur(out, (0, 0), a.sigma)
        out = LPo + sc * (out - LPo)
        print(json.dumps({'e_cap': a.e_cap, 'Eref': round(Eref, 2), 'capped_px': int((tgt & (Eo > lim)).sum())}), file=sys.stderr)
    if a.feather > 0:
        w = cv2.GaussianBlur(tgt.astype(np.float32), (0, 0), a.feather) * tgt; w = np.where(tgt, np.maximum(w, 0.0), 0)
        w = np.clip(w / max(w.max(), 1e-6) * 2, 0, 1)[..., None]
        out = bgr * (1 - w) + out * w
    R = C.copy(); R[:, :, :3] = np.clip(out, 0, 255).astype(np.uint8); cv2.imwrite(a.out, R)
    print(json.dumps({'slot': a.slot, 'target_px': int(tgt.sum()), 'comps': log}))


if __name__ == '__main__':
    main()
