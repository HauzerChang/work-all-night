#!/usr/bin/env python3
"""chunk379 AC1b:setup 局部錯色塊閘(AC1 全域平均色差 ≤6 對「局部整塊錯色」不敏感 —— 例:v40 leg_left 隱藏補料
畫在 boot_left 之上,靴口出現 ~300px 膚色透鏡,AC1 仍過)。

用法: python tools/mesh_gen/s4_setup_blob.py <fr_dir> [--src assets/jiuwei_yanlian_char_crop.png] [--thr 40] [--min-area 40]
        [--gate 0] [--json out.json] [--png out.png] [--synth N]
  fr_dir 需含 setup.png 與 slots/setup_<slot>.png(PER_SLOT=1 渲染)、../spine/jiuwei.json(取 draw order)。
判定:角色內(setup α≥128)像素 d = max_c |src − render|,3×3 median 後 > thr 的連通塊,面積 ≥ min_area 且
塊內平均 d ≥ thr 記為錯色塊;歸屬 = 塊內最上層可見 slot(per-slot α≥128 中 draw order 最後者)的多數決。
AC1b:wrong_top 錯色塊數 ≤ gate(預設 0)。wrong_top = 塊內 ≥30% 像素「其下有 α≥250 件比最上層更像原圖(差 > margin)」
= 上層隱藏補料蓋住下層可見內容(可修);其餘 no_under(下面沒件,只報告;改色會被件帶著走,見 AC12d)。
--synth N:自我校準 —— 在 setup 上隨機貼 N 個 18×10 的「他處像素」塊(正對照)應全抓;原 setup 的塊數為負對照基線。
"""
import argparse, json, os, sys
import cv2, numpy as np


def blobs(src, rgb, alpha, thr, min_area):
    inside = alpha >= 128
    d = np.abs(src.astype(np.int16) - rgb.astype(np.int16)).max(2).astype(np.uint8)
    d = cv2.medianBlur(d, 3)
    m = ((d > thr) & inside).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    out = []
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a < min_area:
            continue
        sel = lab == i
        md = float(d[sel].mean())
        if md < thr:
            continue
        x, y, w, h = st[i, :4]
        out.append({'bbox': [int(x), int(y), int(w), int(h)], 'area': int(a), 'mean_d': round(md, 1),
                    'cx': int(cen[i][0]), 'cy': int(cen[i][1]), '_sel': sel})
    return out, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fr')
    ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
    ap.add_argument('--thr', type=int, default=40)
    ap.add_argument('--min-area', type=int, default=40)
    ap.add_argument('--gate', type=int, default=0)
    ap.add_argument('--json')
    ap.add_argument('--png')
    ap.add_argument('--synth', type=int, default=0)
    ap.add_argument('--margin', type=int, default=15)
    a = ap.parse_args()
    src = cv2.imread(a.src)
    st = cv2.imread(os.path.join(a.fr, 'setup.png'), -1)
    rgb, al = st[:, :, :3], st[:, :, 3]
    order = []
    sp = os.path.join(a.fr, '..', 'spine', 'jiuwei.json')
    if os.path.exists(sp):
        order = [s['name'] for s in json.load(open(sp))['slots']]
    top = np.full(al.shape, -1, np.int16)
    srci = src.astype(np.int16)
    best_under = np.full(al.shape, 999, np.int16)   # chunk379:下層(非最上)α≥250 件的最小色差
    dtop = np.full(al.shape, 999, np.int16)
    for i, s in enumerate(order):
        f = os.path.join(a.fr, 'slots', f'setup_{s}.png')
        if os.path.exists(f):
            im = cv2.imread(f, -1); sa = im[:, :, 3]
            ds = np.abs(srci - im[:, :, :3].astype(np.int16)).max(2)
            # 目前 top 的件變成「下層」
            prev = dtop.copy(); had = top >= 0
            opq_prev = had & (prev < 999)
            best_under = np.where(opq_prev & (sa >= 128), np.minimum(best_under, prev), best_under)
            cov = sa >= 128
            top[cov] = i
            dtop = np.where(cov, np.where(sa >= 250, ds, 999), dtop)
            dtop = np.where(cov & (sa < 250), ds, dtop)
    bl, d = blobs(src, rgb, al, a.thr, a.min_area)
    for b in bl:
        t = top[b['_sel']]
        t = t[t >= 0]
        if len(t):
            v, c = np.unique(t, return_counts=True)
            b['top_slot'] = order[int(v[c.argmax()])]
            b['top_frac'] = round(float(c.max() / len(t)), 2)
        sel = b['_sel']
        fix = (best_under[sel] < dtop[sel] - a.margin).mean()
        b['fixable_frac'] = round(float(fix), 2)
        b['kind'] = 'wrong_top' if fix >= 0.3 else 'no_under'
    nwt = sum(1 for b in bl if b.get('kind') == 'wrong_top')
    r = {'n_blobs': len(bl), 'n_wrong_top': nwt, 'AC1b': nwt <= a.gate, 'gate': a.gate, 'thr': a.thr, 'min_area': a.min_area,
         'blob_px': int(sum(b['area'] for b in bl)),
         'blobs': [{k: v for k, v in b.items() if k != '_sel'} for b in sorted(bl, key=lambda b: -b['area'])]}
    if a.synth:
        rng = np.random.default_rng(379)
        ys, xs = np.where(cv2.erode((al >= 250).astype(np.uint8), np.ones((15, 25), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0)
        hit = 0
        for k in range(a.synth):
            for _ in range(200):
                j = rng.integers(len(ys)); y, x = ys[j], xs[j]
                j2 = rng.integers(len(ys)); y2, x2 = ys[j2], xs[j2]
                pt = rgb[y2 - 5:y2 + 5, x2 - 9:x2 + 9]
                if np.abs(pt.astype(int) - src[y - 5:y + 5, x - 9:x + 9]).max(2).mean() > a.thr + 20:
                    break
            r2 = rgb.copy(); r2[y - 5:y + 5, x - 9:x + 9] = pt
            b2, _ = blobs(src, r2, al, a.thr, a.min_area)
            if any(abs(b['cx'] - x) <= 9 and abs(b['cy'] - y) <= 5 for b in b2):
                hit += 1
        r['synth'] = {'n': a.synth, 'caught': hit}
    if a.png:
        vis = rgb.copy()
        for b in bl:
            x, y, w, h = b['bbox']; cv2.rectangle(vis, (x - 2, y - 2), (x + w + 1, y + h + 1), (0, 0, 255), 1)
        cv2.imwrite(a.png, np.hstack([src, vis]))
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    print(json.dumps({k: v for k, v in r.items() if k != 'blobs'} | {'top': [(b['bbox'], b['area'], b['mean_d'], b.get('top_slot'), b.get('kind')) for b in r['blobs'][:12]]}))


if __name__ == '__main__':
    main()
