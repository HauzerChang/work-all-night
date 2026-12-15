"""S4 chunk378:AC3g —— 每幀「透明縫」回歸閘(取代 AC3p 在補縫後的語意干擾)+ AC1g setup 縫。
透明縫 = close_k(合成 α≥128) ∩ α<128(y<ymax)。新縫 = 候選幀縫中「不在 REF 同幀縫 tol_px 內」的像素。
預設只算 REF 同幀 α≥128 的像素(chunk378 r8:補口袋使殘餘口袋變窄 <k 而被計入,但 α 未降 → 非新縫)。
pass:每幀新縫 ≤ --tol(預設 12;校準見 knowledge/s4-seam-regress-ac3g.md)。無 REF 時只出絕對量與 AC1g。
python tools/mesh_gen/s4_seam_regress.py <fr> [--ref <ref_fr>] [--k 9] [--tol 12] [--json o.json] [--png o.png]"""
import cv2, numpy as np, glob, os, json, argparse
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--ref'); ap.add_argument('--k', type=int, default=9)
ap.add_argument('--tol', type=int, default=12); ap.add_argument('--near', type=int, default=1); ap.add_argument('--ymax', type=int, default=888)
ap.add_argument('--any', action='store_true', help='舊定義:REF 已透明但口袋變窄而落入 close_k 的像素也算新縫(預設只算 REF 同幀 α≥128 → 候選透明縫 = 真的新打開)')
ap.add_argument('--ac1g-tol', type=int, default=300); ap.add_argument('--json'); ap.add_argument('--png')
# chunk418 (f2):--fp-src 宣告「移除碎屑」件 → 足跡內新縫不計(s4_fp_zone 驗證歸因;失效退回原判)。raw 判定留在 raw_AC3g。
ap.add_argument('--fp-src', default=''); ap.add_argument('--fp-max', type=int, default=600)
a = ap.parse_args()
FPZ = None
if a.ref and a.fp_src:
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s4_fp_zone
    FPZ = s4_fp_zone.footprint(a.ref, a.fr, a.fp_src, fp_max=a.fp_max)
def seam(p, k):
    al = cv2.imread(p, -1)[:, :, 3]; fa = (al >= 128).astype(np.uint8)
    g = (cv2.morphologyEx(fa, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0) & (fa == 0); g[a.ymax:] = 0; return g
out = dict(k=a.k, tol=a.tol)
su = os.path.join(a.fr, 'setup.png')
if os.path.exists(su):
    g5 = seam(su, 5); out['AC1g_px'] = int(g5.sum()); out['AC1g'] = bool(g5.sum() <= a.ac1g_tol)
tot, new, nany, worst, vis, nraw = [], [], [], None, None, []
ker = np.ones((2 * a.near + 1,) * 2, np.uint8)
for p in sorted(glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png'))):
    S = seam(p, a.k); tot.append(int(S.sum()))
    if a.ref:
        rp = os.path.join(a.ref, os.path.basename(p)); R = cv2.dilate(seam(rp, a.k).astype(np.uint8), ker) > 0
        N = S & ~R; nany.append(int(N.sum()))
        if not a.any: N &= cv2.imread(rp, -1)[:, :, 3] >= 128
        if FPZ is not None:
            nraw.append(int(N.sum()))
            if FPZ['valid']: N &= ~FPZ['masks'][os.path.basename(p)[:-4]]
        n = int(N.sum()); new.append(n)
        if worst is None or n > worst[0]:
            worst = (n, os.path.basename(p)[:-4]); ys, xs = np.nonzero(N); worst = worst + ((int(xs.mean()), int(ys.mean())) if n else None,)
            if a.png: vis = (p, N, S)
out['seam_sum'] = int(sum(tot)); out['seam_per_frame'] = tot
if a.ref:
    out.update(new_any_max=max(nany), new_per_frame=new, new_max=max(new), new_sum=int(sum(new)), worst=worst, AC3g=bool(max(new) <= a.tol))
    if FPZ is not None:
        import s4_fp_zone
        out['fp'] = dict(s4_fp_zone.public(FPZ), raw_new_max=max(nraw), raw_new_sum=int(sum(nraw)), raw_AC3g=bool(max(nraw) <= a.tol))
    rs = [int(seam(os.path.join(a.ref, os.path.basename(p)), a.k).sum()) for p in sorted(glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png')))]
    out['ref_seam_sum'] = int(sum(rs)); out['seam_ratio'] = round(sum(tot) / max(1, sum(rs)), 3)
    if a.png and vis:
        im = cv2.imread(vis[0], -1); bg = np.zeros(im.shape[:2] + (3,), np.uint8); bg[:] = (0, 160, 0)
        al = im[:, :, 3:4] / 255.; o = (im[:, :, :3] * al + bg * (1 - al)).astype(np.uint8); o[vis[2]] = (255, 255, 0); o[vis[1]] = (0, 0, 255)
        cv2.imwrite(a.png, o)
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.endswith('per_frame')}))
