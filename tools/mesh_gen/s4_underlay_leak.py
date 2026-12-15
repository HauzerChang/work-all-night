"""S4 chunk371 AC14u:底墊件外漏閘。底墊(*_under)只該「補在部件之間」;若它在某幀露出在其他件合成輪廓之外 = 外漏暗塊(殘影)。
每幀:vis = 底墊 α≥128 且無上層件 α≥128;closure = close(其他所有件 α≥128 聯集, ellipse k);leak = vis & ~closure。
只計 ≥ --min 的連通塊。報 per_frame 總量/最大塊;--ref 給參考 fr_dir 時 AC14u = 每幀 leak ≤ ref 同幀 leak + tol。
python tools/mesh_gen/s4_underlay_leak.py <fr_dir> --part hair_under --order a,b,... [--k 15] [--ref <fr_dir>] [--tol 20] [--json out] [--map out.npz]"""
import argparse, glob, json, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('d'); ap.add_argument('--part', required=True); ap.add_argument('--order', required=True)
ap.add_argument('--k', type=int, default=15); ap.add_argument('--min', type=int, default=4); ap.add_argument('--ref', default=None)
ap.add_argument('--tol', type=int, default=20); ap.add_argument('--json', default=None); ap.add_argument('--map', default=None)
# chunk397:--interior-ok —— 底墊露出處若落在「其他件聯集的封閉內洞」(fill holes,不連到畫面外背景)內 = 補件內口袋,不算外漏(pocket_under:袖|裙|腿口袋 >15px 寬,close15 蓋不住)
ap.add_argument('--interior-ok', action='store_true')
# chunk418 (f2):--fp-src 宣告「移除碎屑」件(s4_fp_zone 驗歸因)→ 排除區 = dilate(足跡, k)(closure 重分類半徑),
#   另需 u_new_out == 0(足跡 +1px 外無新可見底墊);失效則退回原判。raw 判定留在 fp.raw_AC14u。
ap.add_argument('--fp-src', default=''); ap.add_argument('--fp-max', type=int, default=600); a = ap.parse_args()
def fill_holes(m):
    h, w = m.shape; ff = np.zeros((h + 2, w + 2), np.uint8); inv = (~m).astype(np.uint8)
    cv2.floodFill(inv, ff, (0, 0), 0); return m | (inv > 0)
order = a.order.split(','); above = order[order.index(a.part) + 1:]; K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k))
def leak(d):
    out = []; maps = []; viss = []
    for fi in range(len(glob.glob(f'{d}/f[0-9][0-9].png') + glob.glob(f'{d}/f[0-9][0-9][0-9].png'))):
        up = f'{d}/slots/f{fi:02d}_{a.part}.png'
        if not os.path.exists(up): out.append([0, 0]); maps.append(None); viss.append(None); continue
        U = cv2.imread(up, -1)[:, :, 3] >= 128; O = np.zeros_like(U); A = np.zeros_like(U)
        for s in order:
            if s == a.part: continue
            q = f'{d}/slots/f{fi:02d}_{s}.png'
            if not os.path.exists(q): continue
            m = cv2.imread(q, -1)[:, :, 3] >= 128; O |= m
            if s in above: A |= m
        cl = cv2.morphologyEx(O.astype(np.uint8), cv2.MORPH_CLOSE, K) > 0
        if a.interior_ok: cl = fill_holes(cl)
        viss.append(U & ~A); L = U & ~A & ~cl; n, lab, st, _ = cv2.connectedComponentsWithStats(L.astype(np.uint8))
        keep = np.zeros_like(L)
        for k in range(1, n):
            if st[k, 4] >= a.min: keep |= lab == k
        n2, _, st2, _ = cv2.connectedComponentsWithStats(keep.astype(np.uint8))
        out.append([int(keep.sum()), int(st2[1:, 4].max()) if n2 > 1 else 0]); maps.append(keep)
    return out, maps, viss
cur, maps, cvis = leak(a.d); rep = {'part': a.part, 'per_frame': cur, 'max': max(x[0] for x in cur), 'sum': sum(x[0] for x in cur)}
if a.ref:
    ref, rmaps, rvis = leak(a.ref); rep['ref_per_frame'] = ref; rep['ref_sum'] = sum(x[0] for x in ref)
    rep['excess'] = [max(0, c[0] - r[0]) for c, r in zip(cur, ref)]; rep['AC14u'] = all(e <= a.tol for e in rep['excess'])
    if a.fp_src:
        import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s4_fp_zone
        Z = s4_fp_zone.footprint(a.ref, a.d, a.fp_src, fp_max=a.fp_max); un, exf = 0, []
        for fi, (cm, rm, cv, rv) in enumerate(zip(maps, rmaps, cvis, rvis)):
            fp = Z['masks'].get(f'f{fi:02d}')
            if fp is None or cv is None: exf.append(0); continue
            nv = cv & ~(rv if rv is not None else np.zeros_like(cv)); un += int((nv & ~fp).sum())
            zone = cv2.dilate(fp.astype(np.uint8), K) > 0
            ex = int((cm & ~zone).sum()) - (int((rm & ~zone).sum()) if rm is not None else 0); exf.append(max(0, ex))
        valid = Z['valid'] and un == 0
        rep['fp'] = dict(s4_fp_zone.public(Z), valid=valid, u_new_out=un, reason=Z['reason'] if not Z['valid'] else ('ok' if un == 0 else f'u_new_out {un}>0'),
                         raw_excess_max=max(rep['excess']), raw_AC14u=rep['AC14u'], excess_fp=exf)
        if valid: rep['excess'] = exf; rep['AC14u'] = all(e <= a.tol for e in exf)
if a.map: np.savez_compressed(a.map, m=np.array([m if m is not None else np.zeros((1, 1), bool) for m in maps]))
if a.json: json.dump(rep, open(a.json, 'w'), indent=1)
print(json.dumps({k: v for k, v in rep.items() if 'per_frame' not in k}), 'per_frame_max', [x[0] for x in cur])
