#!/usr/bin/env python3
"""chunk388 (o):AC5o 相干崩塌(mosaic)區的「大塊相干」重補 —— 每格整塊搬一片相干毛束 + Poisson 接色。

mosaic 成因:patch_fill/EM 以 13px 小 patch 逐塊貼,毛束被切成碎塊(相干崩塌)。修法反過來:
目標格 cell(32px)整塊從同件 V 搬一片(帶 10px 已知邊框做遮罩 SSD 匹配 + 來源相干 ≥ V 相干 p40),
再以 cv2.seamlessClone(NORMAL)把來源梯度接進現況(邊界色由周圍定 → 無色階)。逐格 raster,已補格當已知。
python tools/mesh_gen/s4_coh_refill.py <layers> <slot> <low_mask.png> <hid.npz> <out.png> [--cell 32] [--margin 10] [--close 13] [--grow 4]
low_mask:s4_tex_coh --mask-dir 輸出(tile 遮罩);hid.npz:hidden(bool)。只改 hidden 像素;out = 全畫布 BGRA。
"""
import argparse, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_lp_step as lp  # noqa: E402
from s4_tex_coh import coherence  # noqa: E402


def ofield(bgr, sg=0.7, rho=4.0):
    L = cv2.GaussianBlur(lp.to_lab(bgr)[:, :, 0].astype(np.float32), (0, 0), sg)
    gx = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3) / 8
    Jxx, Jyy, Jxy = [cv2.GaussianBlur(j, (0, 0), rho) for j in (gx * gx, gy * gy, gx * gy)]
    tr = np.maximum(Jxx + Jyy, 1e-6)
    return np.ascontiguousarray(np.stack([(Jxx - Jyy) / tr, 2 * Jxy / tr], -1).astype(np.float32))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('slot'); ap.add_argument('mask'); ap.add_argument('hid'); ap.add_argument('out')
    ap.add_argument('--cell', type=int, default=32); ap.add_argument('--margin', type=int, default=10)
    ap.add_argument('--close', type=int, default=13); ap.add_argument('--grow', type=int, default=4)
    ap.add_argument('--cpct', type=float, default=40); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--blend', default='poisson', choices=['poisson', 'membrane', 'raw']); ap.add_argument('--ow', type=float, default=0, help='方向場(雙角相干向量)SSD 權重:讓搬來的毛束流向接上周圍(r2b:無此項時新舊方向在接縫 tile 相衝 → 新 low tile)'); ap.add_argument('--reuse', type=int, default=24, help='已用來源左上 ±此 px 內禁止再用(避免同一片重複)')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == a.slot)
    C = wf.load_part(a.layers, P); al = C[:, :, 3] >= 128; hid = np.load(a.hid)['hidden'] & al; V = al & ~hid
    K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.close, a.close))
    m = cv2.morphologyEx((cv2.imread(a.mask, 0) > 0).astype(np.uint8), cv2.MORPH_CLOSE, K)
    tgt = (cv2.dilate(m, np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0) & hid
    bgr = np.ascontiguousarray(C[:, :, :3]).copy(); Hh, Ww = al.shape
    coh = coherence(bgr); cthr = float(np.percentile(coh[V], a.cpct))
    rem = tgt.copy(); Z = a.cell; M = a.margin; S = Z + 2 * M; n_cells = 0; log = []
    # 來源窗必須整窗在 V 內(積分圖)
    ii = cv2.integral(V.astype(np.uint8)); okpos = (ii[S:, S:] - ii[:-S, S:] - ii[S:, :-S] + ii[:-S, :-S]) == S * S  # [y,x] = 窗左上
    ci = cv2.integral(coh.astype(np.float64)); cmean = (ci[S:, S:] - ci[:-S, S:] - ci[S:, :-S] + ci[:-S, :-S]) / (S * S)
    okpos &= cmean >= cthr
    ys, xs = np.nonzero(tgt); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    for cy in range(y0, y1, Z):
        for cx in range(x0, x1, Z):
            cell = np.zeros_like(rem); cell[cy:cy + Z, cx:cx + Z] = True; cell &= rem
            if not cell.any(): continue
            wy0, wx0 = cy - M, cx - M
            if wy0 < 1 or wx0 < 1 or wy0 + S >= Hh - 1 or wx0 + S >= Ww - 1: continue
            lab = lp.to_lab(bgr).astype(np.float32)
            tpl = lab[wy0:wy0 + S, wx0:wx0 + S]; known = (al & ~rem)[wy0:wy0 + S, wx0:wx0 + S]
            if known.sum() < S * S * 0.15: continue
            msk = np.repeat(known[..., None].astype(np.float32), 3, 2)
            R = cv2.matchTemplate(lab, tpl, cv2.TM_SQDIFF, mask=msk)  # (Hh−S+1, Ww−S+1)
            if a.ow:
                of = ofield(bgr); R = R + a.ow * cv2.matchTemplate(of, of[wy0:wy0 + S, wx0:wx0 + S].copy(), cv2.TM_SQDIFF, mask=np.repeat(known[..., None].astype(np.float32), 2, 2))
            R = np.where(okpos[:R.shape[0], :R.shape[1]] & np.isfinite(R), R, np.inf)
            for (_, _, uy, ux, _, _) in log:
                R[max(0, uy - a.reuse):uy + a.reuse + 1, max(0, ux - a.reuse):ux + a.reuse + 1] = np.inf
            if not np.isfinite(R).any(): continue
            sy, sx = np.unravel_index(np.argmin(R), R.shape)
            src = bgr[sy:sy + S, sx:sx + S].copy(); cm = cell[wy0:wy0 + S, wx0:wx0 + S]
            mk = (cm * 255).astype(np.uint8); by, bx = np.nonzero(cm)
            # seamlessClone:mask bbox 中心對到 dst 點
            ry0, ry1, rx0, rx1 = by.min(), by.max() + 1, bx.min(), bx.max() + 1
            if a.blend == 'membrane':
                # 平滑膜修正:邊界環(已知、緊鄰 cell 3px)上 dst−src 差,正規化卷積(σ=Z/3)外推到 cell 內 = Poisson NORMAL 的近似(只加低頻,不動來源紋理)
                ring = (cv2.dilate(cm.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~cm & known
                d = (bgr[wy0:wy0 + S, wx0:wx0 + S].astype(np.float32) - src.astype(np.float32)) * ring[..., None]
                sg = Z / 3; num = cv2.GaussianBlur(d, (0, 0), sg); den = cv2.GaussianBlur(ring.astype(np.float32), (0, 0), sg)[..., None]
                fix = num / np.maximum(den, 1e-4); blk = np.clip(src.astype(np.float32) + fix, 0, 255).astype(np.uint8)
                win = bgr[wy0:wy0 + S, wx0:wx0 + S]; win[cm] = blk[cm]
            elif a.blend == 'raw' or min(ry0, rx0) < 1 or ry1 > S - 1 or rx1 > S - 1:
                bgr[cell] = src[cm]
            else:
                p = (int(wx0 + rx0 + (rx1 - rx0) // 2), int(wy0 + ry0 + (ry1 - ry0) // 2))
                out = cv2.seamlessClone(src, bgr, mk, p, cv2.NORMAL_CLONE)
                bgr[cell] = out[cell]
            rem &= ~cell; n_cells += 1; log.append([int(cy), int(cx), int(sy), int(sx), round(float(R[sy, sx] / max(known.sum(), 1)), 1), int(cell.sum())])
    o = C.copy(); o[:, :, :3] = bgr; o[~tgt, :3] = C[~tgt, :3]
    cv2.imwrite(a.out, o)
    json.dump({'target_px': int(tgt.sum()), 'unfilled': int(rem.sum()), 'cells': n_cells, 'cthr': round(cthr, 3), 'log': log}, open(a.out + '.json', 'w'), indent=1)
    print(f'target {int(tgt.sum())} unfilled {int(rem.sum())} cells {n_cells} cthr {cthr:.3f}')


if __name__ == '__main__':
    main()
