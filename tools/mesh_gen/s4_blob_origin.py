#!/usr/bin/env python3
"""chunk405 (c2):AC1b 錯色塊「來源分類」—— 判天然(渲染取樣 / 切邊半透明)vs 補料(件自身像素被改)。

用法: python tools/mesh_gen/s4_blob_origin.py <layers_dir> <fr_dir(PER_SLOT setup)> <ac1b.json> [--thr 20] [--json out]
對每塊每像素(render 與原圖 max_c 差 > thr):
  top   = setup 最上層可見件(per-slot α≥128 中 draw order 最後)
  self_edit : top 件 layer α==255 且 |layer−src| > thr     → 件自身像素被改(補料/增強),s4_setup_restore rgb 可修
  edge_mix  : top 件 layer α<255(切邊半透明)              → 與下層混色;under_edit 細分下層件像素 ≠ 原圖(補料透出)
  resample  : top 件 layer==src(≤thr)但渲染≠原圖          → 網格紋理取樣/頂點位移(天然,不修)
塊的 verdict = 多數類;self_edit ≥50% → 'fill'(可修),否則 'natural'(edge_mix 中下層 ≠ src 佔多 → 'fill_under')。
"""
import argparse, json, os
import cv2, numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('fr'); ap.add_argument('blobs')
    ap.add_argument('--thr', type=int, default=20)
    ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
    ap.add_argument('--json')
    ap.add_argument('--scan', action='store_true', help='不靠 ac1b 塊:直接掃全 setup 的 self_edit 像素(無 median,抓細斑),連通塊 ≥ --min-area 輸出成 blob 格式')
    ap.add_argument('--min-area', type=int, default=4)
    ap.add_argument('--occl-px', type=int, default=0, help='--scan:距本件 setup 被蓋區(layer α≥128 但非最上)≤N px 的 self_edit 不判閘(遮擋輪廓暗線刻意提亮,chunk405 r3:寫回 → AC5t crack 6→14)')
    ap.add_argument('--gate-px', type=int, default=-1, help='--scan 閘:最大 self_edit 塊 ≤ gate-px(-1 = 只報告)')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    parts = {p['id']: p for p in man['parts']}
    src = cv2.imread(a.src).astype(np.int16)
    rend = cv2.imread(os.path.join(a.fr, 'setup.png'), -1)
    d = np.abs(src - rend[:, :, :3].astype(np.int16)).max(2)
    order = [s['name'] for s in json.load(open(os.path.join(a.fr, '..', 'spine', 'jiuwei.json')))['slots']]
    H0, W0 = d.shape
    lay = {}   # slot -> full-canvas (rgb, alpha) of the layer image placed at offset (setup 座標)
    stack = []
    for i, s in enumerate(order):
        f = os.path.join(a.fr, 'slots', f'setup_{s}.png')
        if not os.path.exists(f):
            continue
        stack.append((i, s, cv2.imread(f, -1)))
        if s in parts:
            p = parts[s]; im = cv2.imread(os.path.join(a.layers, p['file']), -1)
            ox, oy = p['offset']; C = np.zeros((H0, W0, 4), np.uint8)
            h, w = im.shape[:2]; y0, x0 = max(0, oy), max(0, ox); y1, x1 = min(H0, oy + h), min(W0, ox + w)
            if y1 > y0 and x1 > x0:
                C[y0:y1, x0:x1] = im[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
            lay[s] = C
    top = np.full(d.shape, -1, np.int16); under = np.full(d.shape, -1, np.int16)
    for i, s, im in stack:
        cov = im[:, :, 3] >= 128
        under[cov] = top[cov]; top[cov] = i
    if a.scan:
        se = np.zeros(d.shape, np.uint8); occl = np.zeros(d.shape, np.uint8)
        for i, s in enumerate(order):
            if s not in lay:
                continue
            m = (top == i) & (lay[s][:, :, 3] == 255)
            ld = np.abs(lay[s][:, :, :3].astype(np.int16) - src).max(2)
            hit = m & (ld > a.thr) & (d > a.thr)
            if a.occl_px:
                cov = ((lay[s][:, :, 3] >= 128) & (top != i) & (top >= 0)).astype(np.uint8)
                near = cv2.dilate(cov, np.ones((2 * a.occl_px + 1,) * 2, np.uint8)) > 0
                occl[hit & near] = 1; hit = hit & ~near
            se[hit] = 1
        n, lab, st, cen = cv2.connectedComponentsWithStats(se, connectivity=8)
        sb = []
        for i in range(1, n):
            ar = int(st[i, cv2.CC_STAT_AREA])
            if ar < a.min_area:
                continue
            sel = lab == i; tt = top[sel]; v, c = np.unique(tt, return_counts=True)
            sb.append({'bbox': [int(q) for q in st[i, :4]], 'area': ar, 'mean_d': round(float(d[sel].mean()), 1),
                       'top_slot': order[int(v[c.argmax()])], 'kind': 'no_under'})
        sb.sort(key=lambda b: -b['area'])
        r = {'scan': True, 'thr': a.thr, 'min_area': a.min_area, 'self_edit_px': int(se.sum()), 'occl_px': a.occl_px, 'occl_edit_px': int(occl.sum()), 'n_blobs': len(sb),
             'max_area': max([b['area'] for b in sb], default=0), 'blobs': sb}
        if a.gate_px >= 0:
            r['AC1f'] = r['max_area'] <= a.gate_px; r['gate_px'] = a.gate_px
        if a.json:
            json.dump(r, open(a.json, 'w'), indent=1)
        print(json.dumps({k: v for k, v in r.items() if k != 'blobs'} | {'top': [(b['bbox'], b['area'], b['mean_d'], b['top_slot']) for b in sb[:10]]}))
        return
    out = []
    for b in json.load(open(a.blobs))['blobs']:
        x, y, w, h = b['bbox']
        cnt = {'self_edit': 0, 'edge_mix': 0, 'edge_under_edit': 0, 'resample': 0, 'no_layer': 0}
        slots = {}
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if d[yy, xx] <= a.thr or top[yy, xx] < 0:
                    continue
                s = order[top[yy, xx]]; slots[s] = slots.get(s, 0) + 1
                if s not in lay:
                    cnt['no_layer'] += 1; continue
                L = lay[s][yy, xx]
                ld = int(np.abs(L[:3].astype(np.int16) - src[yy, xx]).max())
                if L[3] == 255:
                    cnt['self_edit' if ld > a.thr else 'resample'] += 1
                else:
                    u = under[yy, xx]; us = order[u] if u >= 0 else None
                    if us in lay and lay[us][yy, xx, 3] >= 128 and int(np.abs(lay[us][yy, xx, :3].astype(np.int16) - src[yy, xx]).max()) > a.thr:
                        cnt['edge_under_edit'] += 1
                    else:
                        cnt['edge_mix'] += 1
        n = max(1, sum(cnt.values()))
        if cnt['self_edit'] / n >= 0.5:
            v = 'fill'
        elif cnt['edge_under_edit'] / n >= 0.5:
            v = 'fill_under'
        else:
            v = 'natural'
        out.append({'bbox': b['bbox'], 'area': b['area'], 'mean_d': b['mean_d'], 'top_slot': b.get('top_slot'),
                    'kind': b.get('kind'), 'counts': cnt, 'slots': slots, 'verdict': v})
    nf = sum(o['verdict'] != 'natural' for o in out)
    r = {'blobs': out, 'n_fill': nf, 'n_natural': sum(o['verdict'] == 'natural' for o in out), 'AC1bo': nf <= 0}
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    for o in out:
        print(o['bbox'], o['area'], o['top_slot'], o['kind'], o['verdict'], o['counts'], o['slots'])
    print(json.dumps({k: v for k, v in r.items() if k != 'blobs'}))


if __name__ == '__main__':
    main()
