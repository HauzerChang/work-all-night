#!/usr/bin/env python3
"""chunk390 (r):紗罩對比回復 —— AC5v 判出(或貼近門檻)的「半透明蓋件下曝光 H」群,只放大 L 高頻細節,把 r_sd 拉回同件 V 天然中位。

python tools/mesh_gen/s4_veil_restore.py <layers_in> <work> <layers_out> --exp-cache d --slot tails_mass [--target 1.0] [--sigma 2] [--feather 6]
L' = LP_σ(L) + k·(L − LP_σ(L)),只在 (H ∩ 曝光 ∩ sheer 蓋住) 內、邊界 feather 漸變(避免 AC5b/AC5L 直線接縫);a/b 不動;α 不動。
k 由二分搜尋使 s4_veil_tint 的群 r_sd ≈ target。
"""
import argparse, json, os, shutil, sys, tempfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import s4_weird_fill as wf  # noqa: E402
import s4_exposure_census as ec  # noqa: E402
import s4_veil_tint as vt_  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('work'); ap.add_argument('out')
    ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish', type=lambda s: s.split(','))
    ap.add_argument('--exp-cache', required=True); ap.add_argument('--slot', required=True); ap.add_argument('--sheer', default='sleeve_left')
    ap.add_argument('--target', type=float, default=1.0); ap.add_argument('--sigma', type=float, default=2.0); ap.add_argument('--feather', type=int, default=6)
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json'))); p = next(q for q in man['parts'] if q['id'] == a.slot)
    A_ = argparse.Namespace(layers=a.layers, work=a.work, anims=a.anims, exp_cache=a.exp_cache)
    C, _, hid, V, cnt = wf.slot_data(A_, p, None, tempfile.mkdtemp())
    al = C[:, :, 3] >= 128; sh = ec.sheer_cover(a.work, a.anims[0], a.slot, a.sheer.split(','))
    M = hid & (cnt > 0) & sh
    # feather:距 M 外緣的距離 0→feather 線性升到 1,且只在 M 內(V 一像素不動)
    w = np.clip(cv2.distanceTransform(M.astype(np.uint8), cv2.DIST_L2, 5) / a.feather, 0, 1).astype(np.float32)
    bgr = np.ascontiguousarray(C[:, :, :3]); lab8 = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab8[:, :, 0]; LP = cv2.GaussianBlur(L, (0, 0), a.sigma); HF = L - LP
    fr = lambda m: vt_.tiles(m.astype(np.float32), 'mean')
    vtm = (fr(V) >= 0.7) & (fr(al) >= 0.9); ht = (fr(hid & (cnt > 0)) >= 0.5) & (fr(al) >= 0.9) & (fr(sh) >= 0.5)
    F0 = vt_.feats_lab(vt_.labu(bgr)); gidx = list(zip(*np.nonzero(ht)))

    def apply(k):
        l2 = lab8.copy(); l2[:, :, 0] = np.clip(LP + (1 + (k - 1) * w) * HF, 0, 255)
        return cv2.cvtColor(np.round(l2).astype(np.uint8), cv2.COLOR_LAB2BGR)

    def rsd(k):
        Fq = vt_.feats_lab(vt_.labu(apply(k)))
        return vt_.grp_stats(vt_.rel(F0, vtm, gidx, Fq))[0]
    r0 = rsd(1.0); lo, hi = 1.0, 2.5
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if rsd(mid) < a.target else (lo, mid)
    k = (lo + hi) / 2; new = apply(k)
    shutil.copytree(a.layers, a.out, dirs_exist_ok=True)
    x, y = p['offset']; im = cv2.imread(os.path.join(a.layers, p['file']), -1); h, ww = im.shape[:2]
    chg = (w[y:y + h, x:x + ww] > 0) & (im[:, :, 3] > 0)
    im[:, :, :3][chg] = new[y:y + h, x:x + ww][chg]
    cv2.imwrite(os.path.join(a.out, p['file']), im)
    rep = {'slot': a.slot, 'k': round(k, 3), 'r_sd_before': round(r0, 3), 'r_sd_after': round(rsd(k), 3), 'target': a.target,
           'sigma': a.sigma, 'feather': a.feather, 'px_mask': int(M.sum()), 'px_changed': int(chg.sum())}
    json.dump(rep, open(os.path.join(a.out, 'veil_restore_report.json'), 'w'), indent=1); print(json.dumps(rep))


if __name__ == '__main__':
    main()
