#!/usr/bin/env python3
"""chunk429 (i2d3):前件封閉針孔(α<128、≤ --max px、不連件外)歸前件 —— setup 合成不變。

chunk428 s4_crack_reown_fix 後 skirt 仍有 3px α=0 針孔 (250–251,372–373),透出 tails_mass 線稿色 V 像素;
它是 tails 在 (241–260,337–375) 附近唯一的 V → AC5w/AC5p_knn 的 ring 參照半徑縮到只含這 3 個暗色像素。
修法:針孔 q 內 前件 α=255、RGB = 「畫到前件為止」的合成色(s4_crack_reown_fix.comp_upto);後件不動(變 H)。
只處理 setup 合成 α≥250 的針孔(內部,非角色外輪廓透空);--min-cover:針孔外接 3px 環中前件 α≥128 比例下限(排除半開縫)。

python tools/mesh_gen/s4_pinhole_reown.py <layers_in> <layers_out> --parts skirt[,..] [--max 12] [--min-cover 0.75]
"""
import argparse, json, os, shutil, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s4_ridge_ghost import canvas, W0, H0
from s4_crack_reown_fix import order, comp_upto

ap = argparse.ArgumentParser(); ap.add_argument('lin'); ap.add_argument('lout'); ap.add_argument('--parts', required=True)
ap.add_argument('--max', type=int, default=12); ap.add_argument('--min-cover', type=float, default=0.75)
ap.add_argument('--visible-only', action='store_true', help='chunk432:只收 setup 時沒被更前件蓋住的針孔(被蓋的不影響畫面,動 V/H 反而可能擾參照)')
ap.add_argument('--exclude', default='', help='chunk432:略過針孔 x,y[;x,y..](外接框左上,同報告格式)')
ap.add_argument('--spine', default='', help='chunk434 p3:rig json → 真 slot 序(z=0 底墊件在最後、head 在最前、setup 無 attachment 的件略過);'
                '不給 = 舊 −z 序(僅為重現 chunk429–433 build.sh;新工作一律給 --spine + --setup-dir)')
ap.add_argument('--judge', default='', help='chunk435:只收 seam_judge json 中 verdict==leftover 的孔(part+外接框左上 xy 比對);新工作建議一律給')
ap.add_argument('--setup-dir', default='', help='chunk434:真渲染 setup_<slot>.png 目錄 → rest_* 等 manifest 外 slot 進合成/頂層判定')
a = ap.parse_args()
if os.path.abspath(a.lin) != os.path.abspath(a.lout):
    if os.path.exists(a.lout): shutil.rmtree(a.lout)
    shutil.copytree(a.lin, a.lout)
man = json.load(open(os.path.join(a.lout, 'manifest.json')))
if a.spine:
    from s4_draw_order import spine_order, spine_slots, comp_stack
    _sj = json.load(open(a.spine)); parts = spine_order(man, _sj); pid = {p['id']: p for p in parts}
    _stack = [n for n, att in spine_slots(_sj) if att]  # 真序、setup 可見的 slot(含 rest_*)
    comp = lambda upto: comp_stack(a.lout, parts, upto=upto, spine_json=_sj, setup_dir=a.setup_dir or None)
    zi = {n: i for i, n in enumerate(_stack)}; top = np.full((H0, W0), -1, int)
    for i, n in enumerate(_stack):
        if n in pid: top[canvas(a.lout, pid[n])[..., 3] >= 128] = i
        elif a.setup_dir and os.path.exists(os.path.join(a.setup_dir, f'setup_{n}.png')):
            top[cv2.imread(os.path.join(a.setup_dir, f'setup_{n}.png'), -1)[..., 3] >= 128] = i
else:
    parts = order(man); pid = {p['id']: p for p in parts}
    comp = lambda upto: comp_upto(a.lout, parts, upto)
    zi = {p['id']: i for i, p in enumerate(parts)}; top = np.full((H0, W0), -1, int)
    for i, p in enumerate(parts): top[canvas(a.lout, p)[..., 3] >= 128] = i
full = comp(None)[..., 3] >= 250
EXC = {tuple(int(v) for v in t.split(',')) for t in a.exclude.split(';') if t}
JL = {(r['part'], tuple(r['xy'])) for r in json.load(open(a.judge)) if r['verdict'] == 'leftover'} if a.judge else None
rep = {}
for sid in a.parts.split(','):
    p = pid[sid]; c = canvas(a.lout, p); op = c[..., 3] >= 128
    x0, y0 = p['offset']; h, w = cv2.imread(os.path.join(a.lout, p['file']), -1).shape[:2]
    inb = np.zeros((H0, W0), bool); inb[y0:y0 + h, x0:x0 + w] = True
    holes = (~op) & inb; n, lb, st, _ = cv2.connectedComponentsWithStats(holes.astype(np.uint8), connectivity=4)
    G = np.zeros((H0, W0), bool); got = []
    for i in range(1, n):
        if st[i, 4] > a.max: continue
        m = lb == i; xx, yy, ww, hh = st[i, :4]
        if xx == x0 or yy == y0 or xx + ww == x0 + w or yy + hh == y0 + h: continue  # 碰件框 = 不封閉
        ring = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~m
        if op[ring].mean() < a.min_cover or not full[m].all(): continue
        if a.visible_only and (top[m] > zi[sid]).any(): continue
        if (int(xx), int(yy)) in EXC: continue
        if JL is not None and (sid, (int(xx), int(yy))) not in JL: continue
        G |= m; got.append([int(xx), int(yy), int(st[i, 4])])
    if G.any():
        cu = comp(sid); cu_a = np.maximum(cu[..., 3:], 1e-3)
        rgb = np.clip(cu[..., :3] / (cu_a / 255), 0, 255)  # 未預乘合成色
        im = cv2.imread(os.path.join(a.lout, p['file']), -1); ys, xs = np.nonzero(G)
        im[ys - y0, xs - x0, :3] = rgb[ys, xs].astype(np.uint8); im[ys - y0, xs - x0, 3] = 255
        cv2.imwrite(os.path.join(a.lout, p['file']), im)
    rep[sid] = {'holes': got, 'px': int(G.sum())}
json.dump(rep, open(os.path.join(a.lout, 'pinhole_reown.json'), 'w'), indent=1); print(json.dumps(rep))
