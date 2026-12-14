#!/usr/bin/env python3
"""chunk411 (i3b):異件孤島「改色不改 α」—— 用動畫曝光幀的「底下件合成」色取代島色(縫隙墊料保 α → 動畫破洞 = 0)。
chunk410 證明 leg_left 灰藍島清 α 會在 Arm_Sway 露背景(縫隙墊料),但島色(暗灰藍)在擺開幀浮成暗塊。
做法(兩步,渲染驅動;不需 mesh 反解):
  tag  : python s4_island_recolor.py tag <layers> <out_layers> --part leg_left --bbox 191,455,15,32
         把島像素 RGB 換成「件內座標碼」(B=20+10·ix, G=20+7·iy, R=0;α 不動)→ 用 quick_ac5t.sh 渲染(線性取樣下座標碼仍線性 → 次像素正確)
  apply: python s4_island_recolor.py apply <layers> <tag_q_dir> <out_layers> --part leg_left --bbox ... [--shade 0.0] [--json R]
         對 tag 渲染的每動畫每幀:leg_left slot 圖 R<8 & α≥250 的螢幕像素 → 解碼回件內座標;
         若該處 draw-order 前件合成 α<128(曝光)且底下件合成 α≥250 → 收集底下合成 Lab 樣本(依解碼座標四捨五入歸屬)。
         目標色 = 樣本中位數(Lab),L 乘 (1-shade)(縫隙陰影);無樣本的島像素 TELEA(半徑 3)從已改島色+島外鄰色補。
評估(同 apply 的 --eval <q_dir>):對任一 q 渲染(同 layers 版本)量「島曝光像素 vs 底下合成」ΔE(= 與 chunk410 r1 清 α 視覺的距離)。
"""
import argparse, glob, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('mode'); ap.add_argument('layers'); ap.add_argument('a2'); ap.add_argument('a3', nargs='?')
ap.add_argument('--part', default='leg_left'); ap.add_argument('--bbox', default='191,455,15,32')
ap.add_argument('--shade', type=float, default=0.0); ap.add_argument('--min-n', type=int, default=3); ap.add_argument('--agg', default='median', help='median | gmed(Weiszfeld 幾何中位,最小化 Σ ΔE) | eqw(各動畫等權幾何中位)'); ap.add_argument('--json'); ap.add_argument('--base-q', help='未 tag 版同 cfg 的 q dir:島像素 = tag 與 base slot 圖有差(chunk411 r3:belt 天然暗色 R<8 誤當碼)')
ap.add_argument('--min-sampled', type=float, default=0.5, help='有樣本島像素比 < 此值 → 不改此件(無證據;belt r3 TELEA 改 84px ΔE 24.6)')
ap.add_argument('--mask-npz', help='chunk412 (i6):改用 census mask(s4_bake_census --mask-dir 的 <part>.npz,畫布座標)∩ --bbox 當「島」(非孤島的緣帶 foreign 塊)')
ap.add_argument('--mask-key', default='foreign'); ap.add_argument('--gstep', type=int, default=7, help='G 座標碼步長(bbox 高 >33 時用 4)')
a = ap.parse_args(); H0, W0 = 898, 460
M = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in M['parts'] if p['id'] == a.part)
ox, oy = P['offset']; im = cv2.imread(os.path.join(a.layers, P['file']), -1); h, w = im.shape[:2]
bx, by, bw, bh = map(int, a.bbox.split(','))
al = (im[:, :, 3] >= 128).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(al, connectivity=8)
if a.mask_npz:
    mk = np.load(a.mask_npz)[a.mask_key][oy:oy + h, ox:ox + w]; bb = np.zeros((h, w), bool)
    bb[max(by - oy, 0):by - oy + bh, max(bx - ox, 0):bx - ox + bw] = True; isl = mk & bb & (im[:, :, 3] >= 128)
    assert isl.any(), 'empty mask'
    ring = (cv2.dilate(isl.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (im[:, :, 3] > 0) & (im[:, :, 3] < 128) & ~isl
else:
    k = [i for i in range(1, n) if st[i, 0] + ox == bx and st[i, 1] + oy == by and st[i, 2] == bw and st[i, 3] == bh]
    assert len(k) == 1, ('island not found', k); isl = lb == k[0]
    # AA 環(α 1–127,與島相鄰)一併改色(α 不動)
    ring = (cv2.dilate(isl.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (im[:, :, 3] > 0) & ~isl & (lb == 0)
M_ = isl | ring; ys, xs = np.nonzero(M_); ix = xs + ox - bx; iy = ys + oy - by
assert ix.min() >= 0 and iy.min() >= 0 and 20 + 10 * ix.max() <= 255 and 20 + a.gstep * iy.max() <= 255, ('code overflow', ix.max(), iy.max())
def comp(fr_dir, f, names):
    C = np.zeros((H0, W0, 3)); A = np.zeros((H0, W0))
    for q in names:
        s = cv2.imread(os.path.join(fr_dir, 'slots', f'{f}_{q}.png'), -1)
        if s is None: continue
        sa = s[:, :, 3:] / 255.; C = s[:, :, :3] * sa + C * (1 - sa); A = sa[:, :, 0] + A * (1 - sa[:, :, 0])
    return C, A
def marker(fp, A):
    s_ = cv2.imread(fp, -1); m = (s_[:, :, 2] < 8) & (s_[:, :, 3] >= 250)
    if a.base_q:
        b_ = cv2.imread(fp.replace(os.path.normpath(a.a2), os.path.normpath(a.base_q), 1), -1)
        if b_ is not None: m &= (np.abs(s_.astype(int) - b_.astype(int))[:, :, :3].max(2) > 6)
    return s_, m
def anims(qd): return [d for d in sorted(os.listdir(qd)) if os.path.isdir(os.path.join(qd, d, 'fr'))]
if a.mode == 'tag':
    out = a.a2; shutil.rmtree(out, ignore_errors=True); shutil.copytree(a.layers, out)
    t = im.copy(); t[ys, xs, 0] = 20 + 10 * ix; t[ys, xs, 1] = 20 + a.gstep * iy; t[ys, xs, 2] = 0
    cv2.imwrite(os.path.join(out, P['file']), t); print('tagged', len(ys), 'px (island', int(isl.sum()), 'ring', int(ring.sum()), ')'); raise SystemExit
if a.mode == 'eval':  # a2 = tag q dir(定位島螢幕像素), a3 = 待評 q dir(同 cfg 幾何)
    res = {}; allE = []
    for A in anims(a.a2):
        DO = [s_['name'] for s_ in json.load(open(os.path.join(a.a2, A, 'spine', 'jiuwei.json')))['slots']]; i_ = DO.index(a.part); E = []
        for fp in sorted(glob.glob(os.path.join(a.a2, A, 'fr', 'slots', f'f*_{a.part}.png'))):
            f = os.path.basename(fp).split('_')[0]; s_, m = marker(fp, A)
            if not m.any(): continue
            fd = os.path.join(a.a3, A, 'fr'); _, FA = comp(fd, f, DO[i_ + 1:]); UC, UA = comp(fd, f, DO[:i_]); m &= (FA < 0.5) & (UA >= 250 / 255.)
            if not m.any(): continue
            Fr = cv2.imread(os.path.join(fd, f + '.png'), -1)[:, :, :3]
            l1 = cv2.cvtColor(np.ascontiguousarray(Fr), cv2.COLOR_BGR2Lab)[m].astype(np.float32); l2 = cv2.cvtColor(UC.astype(np.uint8), cv2.COLOR_BGR2Lab)[m].astype(np.float32)
            E += list(np.linalg.norm(l1 - l2, axis=1))
        E = np.array(E); allE += list(E)
        res[A] = dict(n=len(E), dE_mean=round(float(E.mean()), 1) if len(E) else 0, dE_p90=round(float(np.percentile(E, 90)), 1) if len(E) else 0, gt20=int((E > 20).sum()))
    E = np.array(allE); res['all'] = dict(n=len(E), dE_mean=round(float(E.mean()), 1), dE_p90=round(float(np.percentile(E, 90)), 1), gt20=int((E > 20).sum()))
    print(json.dumps(res)); 
    if a.json: json.dump(res, open(a.json, 'w'), indent=1)
    raise SystemExit
qd = a.a2; S = {}; rep = {'part': a.part, 'bbox': a.a2 and a.bbox, 'shade': a.shade, 'anims': {}}
for A in anims(qd):
    DO = [s['name'] for s in json.load(open(os.path.join(qd, A, 'spine', 'jiuwei.json')))['slots']]; i_ = DO.index(a.part)
    fs = sorted(glob.glob(os.path.join(qd, A, 'fr', 'slots', f'f*_{a.part}.png'))); ns = 0
    for fp in fs:
        f = os.path.basename(fp).split('_')[0]; s, m = marker(fp, A)
        if not m.any(): continue
        _, FA = comp(os.path.join(qd, A, 'fr'), f, DO[i_ + 1:]); UC, UA = comp(os.path.join(qd, A, 'fr'), f, DO[:i_])
        m &= (FA < 0.5) & (UA >= 250 / 255.)
        if not m.any(): continue
        Y, X = np.nonzero(m); jx = np.rint((s[Y, X, 0] - 20) / 10.).astype(int); jy = np.rint((s[Y, X, 1] - 20) / float(a.gstep)).astype(int)
        lab = cv2.cvtColor(UC.astype(np.uint8)[None, Y, X], cv2.COLOR_BGR2Lab)[0].astype(np.float32)
        for u, v, c in zip(jx, jy, lab): S.setdefault((u, v), []).append(np.r_[c, len(rep['anims'])])
        ns += len(Y)
    rep['anims'][A] = ns
PR = {}; L0 = cv2.cvtColor(np.ascontiguousarray(im[:, :, :3]), cv2.COLOR_BGR2Lab).astype(np.float32); new = L0.copy(); got = np.zeros((h, w), bool)
for yy, xx, u, v in zip(ys, xs, ix, iy):
    c = S.get((u, v))
    if c is not None and len(c) >= a.min_n:
        c = np.array(c); X_ = c[:, :3]; an = c[:, 3]
        wt = np.ones(len(X_)) if a.agg != 'eqw' else np.array([1. / (an == q).sum() for q in an])
        t = np.median(X_, 0)
        if a.agg in ('gmed', 'eqw'):
            for _ in range(50):
                d = np.maximum(np.linalg.norm(X_ - t, axis=1), 1e-3); ww = wt / d; t = (X_ * ww[:, None]).sum(0) / ww.sum()
        for q in np.unique(an): PR.setdefault(int(q), []).extend(np.linalg.norm(X_[an == q] - t, axis=1))
        t = t.copy(); t[0] *= (1 - a.shade); new[yy, xx] = t; got[yy, xx] = True
out_bgr = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_Lab2BGR)
res = im.copy(); res[got, :3] = out_bgr[got]
miss = M_ & ~got
skip = got.sum() < a.min_sampled * M_.sum()
if skip: res = im.copy(); print('SKIP: sampled', int(got.sum()), '/', int(M_.sum()))
elif miss.any():  # 無樣本:TELEA 從已改島色 + 鄰色
    pad = res[:, :, :3].copy(); tl = cv2.inpaint(pad, miss.astype(np.uint8), 3, cv2.INPAINT_TELEA); res[miss, :3] = tl[miss]
assert (res[:, :, 3] == im[:, :, 3]).all()
dE = np.linalg.norm(new[got] - L0[got], axis=1)
rep['pred_dE'] = {k: round(float(np.mean(PR[i])), 1) for i, k in enumerate(rep['anims']) if i in PR}; rep.update(skipped=bool(skip), px=int(M_.sum()), sampled=int(got.sum()), telea=int(miss.sum()), dE_change_mean=round(float(dE.mean()), 1) if got.any() and not skip else 0)
out = a.a3; shutil.rmtree(out, ignore_errors=True); shutil.copytree(a.layers, out); cv2.imwrite(os.path.join(out, P['file']), res)
print(json.dumps(rep, ensure_ascii=False))
if a.json: json.dump(rep, open(a.json, 'w'), indent=1, ensure_ascii=False)
