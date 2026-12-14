#!/usr/bin/env python3
"""chunk412 (i6 r2):件「內部」census foreign 點(烤入遮擋物的暗縫/異色點,距件 α 邊界 ≥ --min-dt)→ 本件材質局部中位數(α 不動)。
與 s4_island_recolor(緣帶/孤島 = 縫隙墊料 → 曝光幀底下件合成色)互補:內部像素露出時看到的應是本件表面,不是底下件。
python s4_foreign_median.py <layers> <census_mask_dir> <out> --parts tails_mass [--min-dt 5] [--r 3] [--min-fw 1] [--json R]
  foreign 像素(且 count≥min-fw = 動畫真的會露出)→ Lab 中位數 of (2r+1)² 窗內「本件 α≥128、非 foreign、非 baked」像素;
  鄰居不足 6 個 → 放寬至允許 baked(非 foreign);仍不足 → 不改。
"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('md'); ap.add_argument('out')
ap.add_argument('--parts', default='tails_mass'); ap.add_argument('--min-dt', type=float, default=5); ap.add_argument('--r', type=int, default=3)
ap.add_argument('--min-fw', type=int, default=1); ap.add_argument('--json')
a = ap.parse_args(); M = json.load(open(os.path.join(a.layers, 'manifest.json')))
shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out); rep = {}
for pid in a.parts.split(','):
    P = next(p for p in M['parts'] if p['id'] == pid); ox, oy = P['offset']; im = cv2.imread(os.path.join(a.layers, P['file']), -1); h, w = im.shape[:2]
    z = np.load(os.path.join(a.md, pid + '.npz')); sl = (slice(oy, oy + h), slice(ox, ox + w))
    fo = z['foreign'][sl]; bk = z['baked'][sl]; cnt = z['count'][sl]; al = im[:, :, 3] >= 128
    dt = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 3)
    tgt = fo & al & (dt >= a.min_dt) & (cnt >= a.min_fw)
    lab = cv2.cvtColor(np.ascontiguousarray(im[:, :, :3]), cv2.COLOR_BGR2Lab).astype(np.float32); new = lab.copy(); n1 = n2 = n0 = 0
    for y, x in zip(*np.nonzero(tgt)):
        y0, y1, x0, x1 = max(y - a.r, 0), y + a.r + 1, max(x - a.r, 0), x + a.r + 1
        ok = al[y0:y1, x0:x1] & ~fo[y0:y1, x0:x1]; s = ok & ~bk[y0:y1, x0:x1]
        if s.sum() >= 6: new[y, x] = np.median(lab[y0:y1, x0:x1][s], 0); n1 += 1
        elif ok.sum() >= 6: new[y, x] = np.median(lab[y0:y1, x0:x1][ok], 0); n2 += 1
        else: n0 += 1
    ch = tgt & (np.abs(new - lab).sum(2) > 0); res = im.copy()
    res[ch, :3] = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_Lab2BGR)[ch]
    assert (res[:, :, 3] == im[:, :, 3]).all(); cv2.imwrite(os.path.join(a.out, P['file']), res)
    dE = np.linalg.norm(new[ch] - lab[ch], axis=1)
    rep[pid] = dict(foreign=int((fo & al).sum()), target=int(tgt.sum()), fw_target=int(cnt[tgt].sum()), clean_nb=n1, baked_nb=n2, unchanged=n0,
                    dE_change_mean=round(float(dE.mean()), 1) if len(dE) else 0)
print(json.dumps(rep)); 
if a.json: json.dump(rep, open(a.json, 'w'), indent=1)
