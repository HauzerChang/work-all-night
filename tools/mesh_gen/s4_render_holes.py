"""S4 chunk344:AC9r 渲染空間封閉孔(per-slot 渲染 α<128、不連通畫面外部、面積 ≤ amax,且未被其他 slot α≥128 蓋)。
python tools/mesh_gen/s4_render_holes.py <fr_dir> [--slot tails_mass] [--amax 800] [--png vis.png] [--json out.json]
setup 幀(slots/setup_*.png)= 天然基準(原圖本來就看得到的孔);AC9r pass:每幀 ≤ max(setup×1.5, setup+30)。
需 PER_SLOT=1 渲染。孔 = 渲染時透底的暗點/裂縫(chunk343 log 稱「更深 α 洞孤點」)。"""
import sys, glob, os, json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--amax', type=int, default=800)
ap.add_argument('--png'); ap.add_argument('--json'); ap.add_argument('--ref', help='chunk378:REF fr_dir(同動畫同幀數,PER_SLOT)。AC9r_ref = 每幀「不在 REF 同幀孔 1px 內」新孔 ≤ --ref-tol;'
                'setup 孔被補(口袋/縫補實)會壓低 setup×1.5 門檻 → 絕對閘假性 fail。最終 AC9r_any = AC9r or AC9r_ref')
ap.add_argument('--ref-tol', type=int, default=30)
ap.add_argument('--ref-open-ok', action='store_true', help='chunk398:新孔像素若 REF 同幀合成 fNN.png 已透明(α<128)→ 不計(只是原本開放的透明區被延伸件圍成封閉孔 = 分類改變,非畫面回歸);new_raw 保留舊值')
ap.add_argument('--fp-src', default='', help='chunk420 (f2c):宣告移除碎屑件(需 --ref)→ 足跡內新孔不計(s4_fp_zone 驗歸因;失效退回原判,raw 在 fp.raw_AC9r_ref)')
ap.add_argument('--fp-max', type=int, default=600)
a = ap.parse_args()
if a.ref and not os.path.isdir(a.ref):  # chunk383 (i):REF 不存在 → 警告並略過(舊版崩)
    print(f'WARN --ref {a.ref} 不存在,略過 AC9r_ref', file=sys.stderr); a.ref = None


def holes(prefix, fr=None):
    fr = fr or a.fr
    t = cv2.imread(os.path.join(fr, 'slots', f'{prefix}_{a.slot}.png'), -1)[:, :, 3]
    lo = (t < 128).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(lo, connectivity=4)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
    ok = np.array([k not in border and st[k, 4] <= a.amax for k in range(n)]); ok[0] = False
    hm = ok[lab]
    cover = np.zeros_like(hm)
    for g in glob.glob(os.path.join(fr, 'slots', f'{prefix}_*.png')):
        if os.path.basename(g)[len(prefix) + 1:-4] != a.slot: cover |= cv2.imread(g, -1)[:, :, 3] >= 128
    return hm & ~cover


base = int(holes('setup').sum()); thr = max(base * 1.5, base + 30); per = []; acc = None
fs = sorted({os.path.basename(g)[:3] for g in glob.glob(os.path.join(a.fr, 'slots', 'f[0-9][0-9]_*.png'))})
for f in fs:
    h = holes(f); per.append(int(h.sum())); acc = h.astype(np.int32) if acc is None else acc + h
r = dict(slot=a.slot, setup=base, thr=thr, per_frame=per, max=max(per), mean=round(float(np.mean(per)), 1), AC9r=bool(max(per) <= thr))
FPZ = None
if a.ref and a.fp_src:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s4_fp_zone
    FPZ = s4_fp_zone.footprint(a.ref, a.fr, a.fp_src, fp_max=a.fp_max)
if a.ref:
    nw = []; raw = []; nfp0 = []
    for f in fs:
        R = cv2.dilate(holes(f, a.ref).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; nm = holes(f) & ~R; raw.append(int(nm.sum()))
        if a.ref_open_ok:
            rc = os.path.join(a.ref, f + '.png')
            if os.path.exists(rc): nm &= cv2.imread(rc, -1)[:, :, 3] >= 128   # REF 該幀本來就透明 → 非新透底
        nfp0.append(int(nm.sum()))
        if FPZ is not None and FPZ['valid'] and f in FPZ['masks']: nm &= ~FPZ['masks'][f]   # 純移除:足跡外 slot 孔/cover 不變 → 新孔只可能在 fp
        nw.append(int(nm.sum()))
    r.update(ref_setup=int(holes('setup', a.ref).sum()), new_per_frame=nw, new_max=max(nw), AC9r_ref=bool(max(nw) <= a.ref_tol))
    if a.ref_open_ok: r.update(new_raw_per_frame=raw, new_max_raw=max(raw), ref_open_ok=True)
    if FPZ is not None:
        r['fp'] = dict(s4_fp_zone.public(FPZ), raw_new_max=max(nfp0), raw_AC9r_ref=bool(max(nfp0) <= a.ref_tol),
                       raw_AC9r_any=bool(r['AC9r'] or max(nfp0) <= a.ref_tol))
    r['AC9r_any'] = bool(r['AC9r'] or r['AC9r_ref'])
print(json.dumps(r))
if a.json: open(a.json, 'w').write(json.dumps(r))
if a.png:
    v = cv2.imread(os.path.join(a.fr, 'f00.png'), -1)[:, :, :3].copy(); v[acc > 0] = (255, 0, 255); cv2.imwrite(a.png, v)
