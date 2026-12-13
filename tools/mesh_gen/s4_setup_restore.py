#!/usr/bin/env python3
"""chunk404 (c):no_under setup 錯色塊還原 —— AC1b 把「最上層件自身像素 ≠ 原圖、其下沒件」的塊判 no_under(只報告)。
這類塊是該件**自己**的 setup 可見像素被補圖/增強/去暗邊改掉(v59:sleeve_left 外緣 3px 暗縫被提亮 L~20→75;
pocket_under 底墊把 setup 可見的暗折線也填成內襯色 L~60)。setup 可見 = 該件就是原圖這裡的內容 → 直接寫回原圖 RGB。

用法: python tools/mesh_gen/s4_setup_restore.py <layers_dir> <fr_dir(PER_SLOT setup)> <ac1b.json> [--slots a,b] [--pad 2]
        [--thr 20] [--src assets/jiuwei_yanlian_char_crop.png] [--dry] [--mode rgb|under] [--json out.json]
  mode rgb  :只改 RGB(α 不變 → mesh/權重/uv 不變)。像素集 = blob bbox±pad 內、該件為 setup 最上層、件 α==255、
             max_c|src−render| > thr。
  只動 manifest 中該件的 PNG(layer 座標 = 畫面座標 − offset;setup 渲染與 layer 逐位元同,chunk404 已驗)。
"""
import argparse, json, os
import cv2, numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('fr'); ap.add_argument('blobs')
    ap.add_argument('--slots', default='')
    ap.add_argument('--pad', type=int, default=2)
    ap.add_argument('--thr', type=int, default=20)
    ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    parts = {p['id']: p for p in man['parts']}
    src = cv2.imread(a.src).astype(np.int16)
    rend = cv2.imread(os.path.join(a.fr, 'setup.png'), -1)
    d = np.abs(src - rend[:, :, :3].astype(np.int16)).max(2)
    order = [s['name'] for s in json.load(open(os.path.join(a.fr, '..', 'spine', 'jiuwei.json')))['slots']]
    top = np.full(d.shape, -1, np.int16)
    for i, s in enumerate(order):
        f = os.path.join(a.fr, 'slots', f'setup_{s}.png')
        if os.path.exists(f):
            top[cv2.imread(f, -1)[:, :, 3] >= 128] = i
    want = set(x for x in a.slots.split(',') if x)
    bl = json.load(open(a.blobs))['blobs']
    rep = []
    edits = {}
    for b in bl:
        s = b.get('top_slot')
        if b.get('kind') != 'no_under' or s not in parts or (want and s not in want):
            continue
        x, y, w, h = b['bbox']; P = a.pad
        x0, y0, x1, y1 = max(0, x - P), max(0, y - P), min(d.shape[1], x + w + P), min(d.shape[0], y + h + P)
        p = parts[s]; ox, oy = p['offset']
        if s not in edits:
            edits[s] = cv2.imread(os.path.join(a.layers, p['file']), -1)
        im = edits[s]; H, W = im.shape[:2]
        n = 0; dsum0 = 0
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                if top[yy, xx] != order.index(s) or d[yy, xx] <= a.thr:
                    continue
                ly, lx = yy - oy, xx - ox
                if not (0 <= ly < H and 0 <= lx < W) or im[ly, lx, 3] != 255:
                    continue
                dsum0 += int(d[yy, xx]); n += 1
                im[ly, lx, :3] = src[yy, xx].astype(np.uint8)
        rep.append({'slot': s, 'bbox': b['bbox'], 'px': n, 'mean_d_before': round(dsum0 / max(n, 1), 1)})
    if not a.dry:
        for s, im in edits.items():
            cv2.imwrite(os.path.join(a.layers, parts[s]['file']), im)
    r = {'edits': rep, 'total_px': sum(e['px'] for e in rep), 'dry': a.dry}
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    print(json.dumps(r))


if __name__ == '__main__':
    main()
