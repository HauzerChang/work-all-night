#!/usr/bin/env python3
"""chunk422 (i2c):補料毛流方向修正 —— 保留低頻(LP_σ,色判據不動),HF 沿「本件 V 期望方向場」做 LIC 平滑再回補能量。

背景(chunk421):AC5g(s4_orient_ghost)在 tails_mass 旗標 44 tile,29 落在補料(非 baked)= 先前補圖紋理方向沒順毛流;
tile 形整塊搬移(s4_hf_inject --full)會出方塊補丁 / AC5t_r crack 升 → 改成「原地」重定向:不搬塊、不動 LP。

期望場:同 s4_orient_ghost(Lab L 結構張量 σg=1、12px tile、本件 V = α 侵蝕 3px ∧ ~front;coh 加權倍角平均 σ=--sigma)。
  θg = 梯度方向;毛流(筆觸)方向 = θg + 90°。tile 場 → 倍角分量 bicubic 放大到像素。
LIC:HF_s(p) = Σ_k w_k·HF(p + k·step·t̂(p)) / Σ w_k·α(…),k∈[−L,L],w 高斯(σ=L/2),只取件內(α≥128)樣本。
能量:g = clip( sqrt(G*(HF²)/G*(HF_s²)), 1, --gmax )(G = 高斯 σ4),out = LP + --gain·g·HF_s;羽化與原圖混合。
python tools/mesh_gen/s4_hf_reorient.py <layers> <slot> <mask.png 全畫布 >0=目標> <out_full_canvas.png> --mask-dir <bake_census dir>
      [--lp-L 0 --lp-iters 1 --lp-mix 1](chunk423 (i2e):LP 也沿期望毛流 LIC,各向異性平滑;--L 0 = HF 不動)
      [--L 6] [--step 1] [--sigma 2.5] [--osigma 24] [--gmax 2.5] [--feather 2] [--iters 1] [--mix 1.0] [--erefine 0] [--aclip 0] [--aneg 0] [--lp-guard 0 --lp-coh 0.5]
"""
import argparse, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_orient_ghost as og  # noqa: E402

H0, W0 = og.H0, og.W0


def field(C, V, T, osigma, cmin):
    J = og.tensor(C); vt = og.tile_feats(V, J, T, 60)
    ref = og.Ref(vt, T, osigma, 0, cmin)
    gh, gw = (H0 + T - 1) // T, (W0 + T - 1) // T; F = np.zeros((gh, gw, 2), np.float32); R = np.zeros((gh, gw), np.float32)
    for ty in range(gh):
        for tx in range(gw):
            m, r = ref.at(ty * T + T / 2, tx * T + T / 2)
            if m is not None: F[ty, tx] = m / max(np.hypot(*m), 1e-6); R[ty, tx] = r
    Fp = cv2.resize(F, (gw * T, gh * T), interpolation=cv2.INTER_CUBIC)[:H0, :W0]
    Rp = cv2.resize(R, (gw * T, gh * T), interpolation=cv2.INTER_LINEAR)[:H0, :W0]
    thg = 0.5 * np.arctan2(Fp[..., 1], Fp[..., 0])  # 梯度方向
    ts = thg + np.pi / 2  # 毛流方向
    return np.cos(ts).astype(np.float32), np.sin(ts).astype(np.float32), Rp


def lic(HF, al, tx, ty, L, step):
    yy, xx = np.mgrid[0:H0, 0:W0].astype(np.float32); acc = np.zeros_like(HF); wsum = np.zeros((H0, W0, 1), np.float32)
    alf = al.astype(np.float32)
    for k in range(-L, L + 1):
        w = np.exp(-0.5 * (k / max(L / 2, 1e-3)) ** 2)
        mx = xx + k * step * tx; my = yy + k * step * ty
        s = cv2.remap(HF, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        sa = cv2.remap(alf, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)[..., None]
        acc += w * sa * s; wsum += w * sa
    return acc / np.maximum(wsum, 1e-6)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('slot'); ap.add_argument('mask'); ap.add_argument('out')
    ap.add_argument('--mask-dir', required=True); ap.add_argument('--L', type=int, default=6); ap.add_argument('--step', type=float, default=1.0)
    ap.add_argument('--sigma', type=float, default=2.5); ap.add_argument('--osigma', type=float, default=24); ap.add_argument('--T', type=int, default=12)
    ap.add_argument('--cmin', type=float, default=0.35); ap.add_argument('--gmax', type=float, default=2.5); ap.add_argument('--gain', type=float, default=1.0)
    ap.add_argument('--feather', type=float, default=2.0); ap.add_argument('--iters', type=int, default=1); ap.add_argument('--mix', type=float, default=1.0)
    ap.add_argument('--aclip', type=float, default=0.0, help='>0:|out−LP| ≤ aclip × 原 |HF| 局部最大(chunk422 r5)')
    ap.add_argument('--aneg', type=float, default=0.0, help='>0:變暗方向另用此倍率(暗紋被 LIC 抹成黑斑;chunk422 r7)')
    ap.add_argument('--lp-guard', type=float, default=0.0, help='>0:LP 方向與期望場差 > 此角度(且 LP 相干 ≥ --lp-coh)的像素不動(chunk422 r9)')
    ap.add_argument('--lp-coh', type=float, default=0.5)
    ap.add_argument('--lp-L', type=int, default=0, help='>0:LP 沿期望毛流 LIC 半長(chunk423 (i2e):LP 尺度方向錯,只平滑不搬)')
    ap.add_argument('--lp-iters', type=int, default=1); ap.add_argument('--lp-mix', type=float, default=1.0)
    ap.add_argument('--coh-guard', type=float, default=0.0, help='>0:AC5o 相干門檻(tails 0.417);修後新掉到門檻下的 tile 撤回(chunk423 r4)')
    ap.add_argument('--cg-pad', type=int, default=12); ap.add_argument('--cg-iters', type=int, default=3)
    ap.add_argument('--erefine', type=int, default=0, help='輸出頻帶能量迭代修正次數(chunk422 r3)')
    ap.add_argument('--aerode', type=int, default=3); ap.add_argument('--rmin', type=float, default=0.3, help='期望場 R < rmin 的像素不動')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == a.slot)
    C = og.canvas(a.layers, P); al = C[..., 3] >= 128; mk = np.load(os.path.join(a.mask_dir, f'{a.slot}.npz'))
    ale = cv2.erode(al.astype(np.uint8), np.ones((2 * a.aerode + 1,) * 2, np.uint8)) > 0
    V = ale & ~mk['front']
    tx, ty, Rp = field(C, V, a.T, a.osigma, a.cmin)
    tgt = (cv2.imread(a.mask, 0) > 0) & al & (Rp >= a.rmin)
    bgr = C[..., :3].astype(np.float32); LP0 = cv2.GaussianBlur(bgr, (0, 0), a.sigma); HF = bgr - LP0; LPs = LP0
    if a.lp_L > 0:
        for _ in range(a.lp_iters): LPs = lic(LPs, al, tx, ty, a.lp_L, a.step)

    def run(tgt):
        LP = LP0  # chunk423 (i2e):--lp-L>0 → LP 沿期望毛流 LIC(只在目標內替換;亮帶被拉成順向)。之後 lp-guard 量測的是平滑後 LP
        if a.lp_L > 0: LP = np.where(tgt[..., None], a.lp_mix * LPs + (1 - a.lp_mix) * LP0, LP0)
        if a.lp_guard > 0:  # chunk422 r9:LP 自身方向強(相干 ≥ lp_coh)且與期望場差 > lp_guard° → 不動(HF 改向會與保留的 LP 交叉 → AC5o 相干崩)
            Lq = cv2.cvtColor(np.clip(LP, 0, 255).astype(np.uint8), cv2.COLOR_BGR2Lab)[..., 0].astype(np.float32)
            gx = cv2.Sobel(Lq, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Lq, cv2.CV_32F, 0, 1, ksize=3)
            j1, j2, je = [cv2.GaussianBlur(q, (0, 0), 4) for q in (gx * gx - gy * gy, 2 * gx * gy, gx * gx + gy * gy)]
            lcoh = np.hypot(j1, j2) / np.maximum(je, 1e-6); lth = 0.5 * np.arctan2(j2, j1)
            rth = np.arctan2(ty, tx) - np.pi / 2  # 期望梯度方向
            dd = np.degrees(np.abs((lth - rth + np.pi / 2) % np.pi - np.pi / 2))
            guard = (lcoh >= a.lp_coh) & (dd > a.lp_guard)
            tgt = tgt & ~guard
        HFs = HF.copy()
        if a.L > 0:
            for _ in range(a.iters): HFs = lic(HFs, al, tx, ty, a.L, a.step)
        e0 = cv2.GaussianBlur((HF ** 2).sum(2), (0, 0), 4); e1 = cv2.GaussianBlur((HFs ** 2).sum(2), (0, 0), 4)
        g = np.clip(np.sqrt(e0 / np.maximum(e1, 1e-3)), 1.0, a.gmax)[..., None]
        new = LP + a.gain * g * HFs
        for _ in range(a.erefine):  # 在輸出上重量測 σ 頻帶能量(LIC 後 HF_s 帶低頻成分,一次增益估不準)
            hn = new - cv2.GaussianBlur(new, (0, 0), a.sigma); en = cv2.GaussianBlur((hn ** 2).sum(2), (0, 0), 4)
            g = np.clip(g * np.sqrt(e0 / np.maximum(en, 1e-3))[..., None], 1.0, a.gmax); new = LP + a.gain * g * HFs
        if a.aclip > 0:  # chunk422 r5:振幅上限 = 原 HF 局部(5px)最大絕對值 × aclip(增益放大既有暗結構 → 黑斑)
            cap = cv2.dilate(np.abs(HF).max(2), np.ones((5, 5), np.uint8))[..., None] * a.aclip
            capn = cap * (a.aneg / a.aclip if a.aneg > 0 else 1.0)
            new = LP + np.clip(new - LP, -capn, cap)
        new = a.mix * new + (1 - a.mix) * bgr
        w = cv2.GaussianBlur(tgt.astype(np.float32), (0, 0), a.feather) if a.feather > 0 else tgt.astype(np.float32)
        w = np.where(tgt, np.clip(w * 2, 0, 1), 0)[..., None]
        out = bgr * (1 - w) + new * w
        return out, g, tgt

    out, g, tgt1 = run(tgt); cg = {}
    if a.coh_guard > 0:  # chunk423 r4:tile(12px 格,同 AC5o)相干由 ≥thr 掉到 <thr → 撤回該 tile ±--cg-pad 內目標,重算
        import s4_tex_coh as tc
        T = 12; tm = lambda c: cv2.resize(c[:H0 // T * T, :W0 // T * T], (W0 // T, H0 // T), interpolation=cv2.INTER_AREA)
        fa = tm(al.astype(np.float32)); c0 = tm(tc.coherence(np.ascontiguousarray(bgr.astype(np.uint8))))
        for it in range(a.cg_iters):
            c1 = tm(tc.coherence(np.ascontiguousarray(np.clip(out, 0, 255).astype(np.uint8))))
            bad = (c0 >= a.coh_guard) & (c1 < a.coh_guard) & (fa >= 0.9)
            cg[f"it{it}"] = int(bad.sum())
            if not bad.any(): break
            rm = np.zeros((H0, W0), bool)
            for y, x in zip(*np.nonzero(bad)): rm[max(0, y * T - a.cg_pad):y * T + T + a.cg_pad, max(0, x * T - a.cg_pad):x * T + T + a.cg_pad] = True
            tgt = tgt & ~rm; out, g, tgt1 = run(tgt)
    tgt = tgt1
    Rr = C.copy(); Rr[..., :3] = np.clip(out, 0, 255).astype(np.uint8); cv2.imwrite(a.out, Rr)
    d = (Rr[..., :3] != C[..., :3]).any(2)
    print(json.dumps({'slot': a.slot, 'target_px': int(tgt.sum()), 'changed_px': int(d.sum()), 'g_med': round(float(np.median(g[tgt])), 2) if tgt.any() else None, **({'coh_guard': cg} if cg else {})}))


if __name__ == '__main__':
    main()
