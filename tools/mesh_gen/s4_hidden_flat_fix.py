#!/usr/bin/env python3
"""chunk380:隱藏補料中的「大片純黑」重補(AC7 s4_hidden_black_fix 對 boot_* 用 --natural 豁免 → 靴的隱藏區殘留純黑塊)。

病因:boot_right 隱藏區(setup 被 boot_left / sash_train 蓋)有 1625px max(RGB)<10 連通塊(可見區最大黑塊 365px),
動作中 boot_left 移開時露出 1.5k px/幀,呈無高光平黑 + 鋸齒黑缺口(Head_Tilt f19 (295,680))。
修法:只在 H 區(setup 非最上層)找 max<10 連通塊 ≥ --min-area(預設 = 該件 V 區最大黑塊 ×1.5,天然黑不動),
連 1px 外擴(H 內、max<40)為 mask,cv2.inpaint TELEA(半徑 --radius)以件自身其他不透明像素外推。V 區(setup 可見)逐位元不變。

python tools/mesh_gen/s4_hidden_flat_fix.py <layers> <setup_fr> <out_layers> --slots boot_right,boot_left [--min-area N] [--radius 5] [--dry]
  setup_fr = PER_SLOT 渲染目錄(slots/setup_<slot>.png、../spine/jiuwei.json)。
"""
import argparse, json, os, shutil
import cv2, numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layers'); ap.add_argument('setup_fr'); ap.add_argument('out')
    ap.add_argument('--slots', default='boot_right,boot_left')
    ap.add_argument('--min-area', type=int, default=0)
    ap.add_argument('--radius', type=int, default=5)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    order = [s['name'] for s in json.load(open(os.path.join(a.setup_fr, '..', 'spine', 'jiuwei.json')))['slots']]
    top = None
    for i, s in enumerate(order):
        al = cv2.imread(os.path.join(a.setup_fr, 'slots', f'setup_{s}.png'), -1)[:, :, 3]
        if top is None:
            top = np.full(al.shape, -1, np.int16)
        top[al >= 128] = i
    man = json.load(open(os.path.join(a.layers, 'manifest.json')))
    parts = {p['id']: p for p in man['parts']}
    if not a.dry:
        if os.path.abspath(a.layers) != os.path.abspath(a.out):
            if os.path.exists(a.out):
                shutil.rmtree(a.out)
            shutil.copytree(a.layers, a.out)
    rep = {}
    for sid in a.slots.split(','):
        p = parts[sid]; f = os.path.join(a.layers, p['file'])
        im = cv2.imread(f, -1); h, w = im.shape[:2]; x0, y0 = p['offset']
        vis = np.zeros((h, w), bool)
        ys = slice(max(0, y0), min(top.shape[0], y0 + h)); xs = slice(max(0, x0), min(top.shape[1], x0 + w))
        vis[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = top[ys, xs] == order.index(sid)
        op = im[:, :, 3] >= 128
        mx = im[:, :, :3].max(2)
        Hm = op & ~vis
        def comps(m):
            n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
            return n, lab, st
        nv, _, stv = comps(op & vis & (mx < 10))
        vmax = int(stv[1:, 4].max()) if nv > 1 else 0
        thr = a.min_area or int(vmax * 1.5)
        nh, labh, sth = comps(Hm & (mx < 10))
        big = [i for i in range(1, nh) if sth[i, 4] >= thr]
        mask = np.isin(labh, big)
        rim = (cv2.dilate(mask.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & Hm & (mx < 40)
        mask = mask | rim
        rep[sid] = {'V_black_max': vmax, 'thr': thr, 'H_black_comps': sorted([int(sth[i, 4]) for i in range(1, nh)], reverse=True)[:5],
                    'fixed_px': int(mask.sum())}
        if a.dry or not mask.any():
            continue
        # 已知 = 件自身其他不透明像素;透明處也進 mask 讓 TELEA 只用件內來源(避免透明 RGB=0 滲黑,AC7 教訓)
        inm = (mask | ~op).astype(np.uint8) * 255
        fill = cv2.inpaint(np.ascontiguousarray(im[:, :, :3]), inm, a.radius, cv2.INPAINT_TELEA)
        out = im.copy(); out[mask, :3] = fill[mask]
        cv2.imwrite(os.path.join(a.out, p['file']), out)
    if not a.dry:
        json.dump(rep, open(os.path.join(a.out, 'hidden_flat_report.json'), 'w'), indent=1)
    print(json.dumps(rep))


if __name__ == '__main__':
    main()
