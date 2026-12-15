"""S4 chunk358:AC9c 攜帶缺口閘(改歸/切件在下層件留下、隨該件擺開才露出的凹口/洞)。
python tools/mesh_gen/s4_carry_hole.py <fr_dir> [--k 15] [--slots a,b] [--json out.json] [--png vis.png]
每 slot s、每幀:H = close(α_s≥128, 橢圓 k×k) ∧ α_s<128 ∧ 未被其他 slot α≥128 蓋 ∧ 合成 α<128(真的透底)。
setup 幀 = 基準(天然凹口);pass:每 slot 每幀 H ≤ max(setup×1.5, setup+tol)。
與 AC9r 差異:AC9r 只看封閉孔(不連外部),改歸挖掉的是「開口凹槽」→ 只有 close 才看得到(chunk357 r3 教訓)。需 PER_SLOT=1 渲染。"""
import glob, os, json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--k', type=int, default=15); ap.add_argument('--tol', type=int, default=60)
ap.add_argument('--slots'); ap.add_argument('--ref', help='參考 rig 的 fr_dir(同動畫同幀數):回歸模式'); ap.add_argument('--amax', type=int, default=80); ap.add_argument('--no-self-notch', dest='self_notch', action='store_false'); ap.add_argument('--json'); ap.add_argument('--png')
ap.add_argument('--fp-src', default='', help='chunk420 (f2c):宣告移除碎屑件(需 --ref)→ 足跡內新孔不計(close 對移除單調 → 純移除新孔 ⊆ fp;s4_fp_zone 驗歸因,失效退回原判)')
ap.add_argument('--fp-max', type=int, default=600); a = ap.parse_args()

def comp_holes(fr, f):
    t = cv2.imread(os.path.join(fr, f + '.png'), -1)[:, :, 3] >= 128
    H = (cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, KER) > 0) & ~t
    H[:a.k] = H[-a.k:] = False; H[:, :a.k] = H[:, -a.k:] = False; return H


def self_notch(fr, f):   # 任一 slot 自身 close 凹口(洞屬於「某件被挖」;兩件分開的縫不算)
    U = None
    for g in glob.glob(os.path.join(fr, 'slots', f'{f}_*.png')):
        A = cv2.imread(g, -1)[:, :, 3] >= 128; C = (cv2.morphologyEx(A.astype(np.uint8), cv2.MORPH_CLOSE, KER) > 0) & ~A
        U = C if U is None else U | C
    return U


KER = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k))
FPZ = None
if a.ref and a.fp_src:
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s4_fp_zone
    FPZ = s4_fp_zone.footprint(a.ref, a.fr, a.fp_src, fp_max=a.fp_max)
if a.ref:   # 回歸模式:候選合成透底 close 孔 − 參考(膨脹 2px)→ 最大新孔連通塊
    per = []; acc = None; rawbig = []
    for g in sorted(glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png'))):
        f = os.path.basename(g)[:-4]; Hc = comp_holes(a.fr, f); Hr = cv2.dilate(comp_holes(a.ref, f).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        SN = self_notch(a.fr, f) if a.self_notch else True
        N = (Hc & ~Hr & SN)
        if FPZ is not None:
            n0, _, st0, _ = cv2.connectedComponentsWithStats(N.astype(np.uint8), connectivity=8); rawbig.append(int(st0[1:, 4].max()) if n0 > 1 else 0)
            if FPZ['valid'] and f in FPZ['masks']: N = N & ~FPZ['masks'][f]
        N = N.astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(N, connectivity=8)
        big = int(st[1:, 4].max()) if n > 1 else 0; k = 1 + int(st[1:, 4].argmax()) if n > 1 else 0
        cx, cy = (np.argwhere(lab == k).mean(0)[::-1].round().astype(int).tolist() if k else [0, 0])
        per.append([f, big, int(N.sum()), cx, cy]); acc = N.astype(bool) if acc is None else acc | N.astype(bool)
    w = max(per, key=lambda r: r[1]); r = dict(AC9c=bool(w[1] <= a.amax), mode='ref', amax=a.amax, worst=w, per_frame=per)
    if FPZ is not None: r['fp'] = dict(s4_fp_zone.public(FPZ), raw_big_max=max(rawbig), raw_AC9c=bool(max(rawbig) <= a.amax))
    print(json.dumps(dict(AC9c=r['AC9c'], worst=w)))
    if a.json: open(a.json, 'w').write(json.dumps(r))
    if a.png:
        v = cv2.imread(os.path.join(a.fr, 'f00.png'), -1)[:, :, :3].copy(); v[acc] = (255, 0, 255); cv2.imwrite(a.png, v)
    raise SystemExit
SD = os.path.join(a.fr, 'slots')
names = sorted({os.path.basename(g)[6:-4] for g in glob.glob(os.path.join(SD, 'setup_*.png'))})
sel = a.slots.split(',') if a.slots else names
fs = ['setup'] + sorted({os.path.basename(g)[:3] for g in glob.glob(os.path.join(SD, 'f[0-9][0-9]_*.png'))})


def load(f):
    al = {}
    for n in names:
        p = os.path.join(SD, f'{f}_{n}.png')
        if os.path.exists(p): al[n] = cv2.imread(p, -1)[:, :, 3] >= 128
    return al


res = {s: [] for s in sel}; acc = None
for f in fs:
    al = load(f); tot = np.zeros(next(iter(al.values())).shape, np.uint16)
    for v in al.values(): tot += v
    for s in sel:
        if s not in al: res[s].append(0); continue
        A = al[s]; C = cv2.morphologyEx(A.astype(np.uint8), cv2.MORPH_CLOSE, KER) > 0
        H = C & ~A & (tot == 0)   # 其他 slot 都沒蓋、合成透底
        H[:a.k] = H[-a.k:] = False; H[:, :a.k] = H[:, -a.k:] = False   # 畫布邊緣 close 假凹口
        res[s].append(int(H.sum()))
        if f != 'setup' and a.png: acc = H.copy() if acc is None else acc | H
out = {}; ok = True; worst = None
for s in sel:
    b = res[s][0]; thr = max(b * 1.5, b + a.tol); m = max(res[s][1:]); p = m <= thr; ok &= p
    out[s] = dict(setup=b, max=m, thr=thr, pass_=p)
    ex = m - thr
    if worst is None or ex > worst[1]: worst = (s, ex, m, b)
r = dict(AC9c=bool(ok), k=a.k, worst=worst, slots=out)
print(json.dumps(dict(AC9c=r['AC9c'], worst=worst)))
if a.json: open(a.json, 'w').write(json.dumps(r))
if a.png and acc is not None:
    v = cv2.imread(os.path.join(a.fr, 'f00.png'), -1)[:, :, :3].copy(); v[acc] = (255, 0, 255); cv2.imwrite(a.png, v)
