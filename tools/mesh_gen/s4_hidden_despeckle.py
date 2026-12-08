"""S4 chunk368:隱藏補圖去暗斑 —— gap_absorb 平移拷貝/Telea 補圖在 setup 被蓋住區留下 1–6px 孤立暗點,件擺開後成藍黑雜點。
python tools/mesh_gen/s4_hidden_despeckle.py --layers IN --out OUT --setup-slots <fr/slots> --order a,b,.. --slot tails_mass [--roi x0,y0,x1,y1] [--d 35] [--maxpx 6]
只動 setup 時被上層件(order 中 slot 之後)α≥128 蓋住的像素:Y < median7(Y) − d 且 8 連通塊 ≤ maxpx → RGB 換成 5x5 逐通道中位數(α 不變)。
setup 不變性:只改被蓋住像素 → setup 合成理論差 0。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--setup-slots', required=True); ap.add_argument('--order', required=True); ap.add_argument('--slot', required=True)
ap.add_argument('--roi'); ap.add_argument('--d', type=int, default=35); ap.add_argument('--maxpx', type=int, default=6); ap.add_argument('--iters', type=int, default=2)
ap.add_argument('--mode', default='dark', choices=['dark', 'lab'], help='chunk375 lab:Lab ΔE(像素, 5×5 中值)> --d 的 ≤maxpx 碎點(亮暗皆算,藍灰點)')
ap.add_argument('--target', type=float, default=0, help='chunk375 r3:>0 時(需 --mode lab --mask)只換最強(ΔE 大)的碎點,直到 mask 內碎點密度 ≤ target(= 可見區天然密度),防「比天然更乾淨」')
ap.add_argument('--mask', help='chunk375:只在此全畫布遮罩(>0)內動(例:AC5g zone)')
a = ap.parse_args(); H, W = 898, 460
if os.path.abspath(a.layers) != os.path.abspath(a.out): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
M = json.load(open(a.out + '/manifest.json')); P = next(p for p in M['parts'] if p['id'] == a.slot)
im = cv2.imread(a.out + '/' + P['file'], -1); ox, oy = P['offset']; h, w = im.shape[:2]
F = np.zeros((H, W, 4), np.uint8); F[oy:oy + h, ox:ox + w] = im
order = a.order.split(','); up = np.zeros((H, W), bool)
for n in order[order.index(a.slot) + 1:]:
    u = cv2.imread(os.path.join(a.setup_slots, f'setup_{n}.png'), -1)
    if u is not None: up |= u[:, :, 3] >= 128
roi = np.ones((H, W), bool)
if a.roi: x0, y0, x1, y1 = map(int, a.roi.split(',')); roi[:] = False; roi[y0:y1, x0:x1] = True
if a.mask: roi &= cv2.imread(a.mask, 0) > 0
tot = 0
for _ in range(a.iters):
    Y = cv2.cvtColor(F[..., :3], cv2.COLOR_BGR2GRAY).astype(int); md = cv2.medianBlur(Y.astype(np.uint8), 7).astype(int)
    if a.mode == 'lab':
        lab = cv2.cvtColor(np.ascontiguousarray(F[..., :3]), cv2.COLOR_BGR2LAB).astype(np.float32)
        lm = cv2.cvtColor(cv2.medianBlur(np.ascontiguousarray(F[..., :3]), 5), cv2.COLOR_BGR2LAB).astype(np.float32)
        m = (np.sqrt(((lab - lm) ** 2).sum(-1)) > a.d) & up & roi & (F[..., 3] >= 128)
    else: m = (Y < md - a.d) & up & roi & (F[..., 3] >= 128)
    n, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    sel = np.isin(l, [i for i in range(1, n) if st[i, 4] <= a.maxpx])
    if a.target > 0:  # 依 ΔE 由強到弱挑,讓 mask∩hidden 內剩餘碎點密度 = target
        dE = np.sqrt(((lab - lm) ** 2).sum(-1)); zone = up & roi & (F[..., 3] >= 128); cap = int(a.target * zone.sum())
        ids = [i for i in range(1, n) if st[i, 4] <= a.maxpx]; ids.sort(key=lambda i: -dE[l == i].max())
        rem = int(sel.sum()); keep = []
        for i in ids:
            if rem <= cap: keep.append(i); continue
            rem -= int(st[i, 4])
        sel &= ~np.isin(l, keep)
    if not sel.any(): break
    med = cv2.medianBlur(np.ascontiguousarray(F[..., :3]), 5); F[sel, :3] = med[sel]; tot += int(sel.sum())
cv2.imwrite(a.out + '/' + P['file'], F[oy:oy + h, ox:ox + w])
print(json.dumps({'slot': a.slot, 'fixed_px': tot, 'hidden_px_roi': int((up & roi & (F[..., 3] >= 128)).sum())}))
