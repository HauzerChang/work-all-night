#!/usr/bin/env python
"""chunk399 (d) r4:底墊延伸「外漏反推修剪」。
問題:延伸件(例 hair_under 補 Swish 髮|尾楔尖)同一像素在某幀是楔尖(封閉、該補),在別幀已是開放區(露在其他件輪廓外 = AC14u 外漏)。
做法:對候選 rig 的各動畫各幀,算 AC14u 外漏(s4_underlay_leak.py --map)且不在 REF 同幀外漏內的「新外漏」像素,
用本件頂點(region 4 角 / mesh K 近鄰)仿射反推回圖層座標,dilate 後從圖層刪除 —— 只刪「延伸像素」(= 不在 --base 原圖層的 α≥128),原本件不動。
用法:python s4_underlay_trim.py <layers_in> <layers_out> --slot hair_under --base <原(未延伸)layers> --work <候選 all4 W/final> --ref <REF all4 W/final>
       [--anims Tail_Swish,...] [--grow 2] [--k 4]
"""
import argparse, json, os, glob, shutil, subprocess, sys, tempfile
import cv2, numpy as np
from scipy.spatial import cKDTree
W0, H0 = 460, 898
ap = argparse.ArgumentParser()
ap.add_argument('layers'); ap.add_argument('out'); ap.add_argument('--slot', default='hair_under')
ap.add_argument('--base', required=True); ap.add_argument('--work', required=True); ap.add_argument('--ref', required=True)
ap.add_argument('--anims', default='Idle,Head_Tilt,Arm_Sway,Tail_Swish'); ap.add_argument('--grow', type=int, default=2)
ap.add_argument('--k', type=int, default=4); ap.add_argument('--mask-out')
ap.add_argument('--frames', default='', help='chunk400:只用這些幀的新外漏(幀相依顯示件)')
ap.add_argument('--base-empty', action='store_true', help='chunk400:base 無此件(新拆出件)→ 全部像素都算延伸')
a = ap.parse_args(); FR = set(int(x) for x in a.frames.split(',') if x)
man = json.load(open(os.path.join(a.layers, 'manifest.json'))); part = next(p for p in man['parts'] if p['id'] == a.slot)
ox, oy = part['offset']; pw, ph = part['size']; lay = cv2.imread(os.path.join(a.layers, part['file']), -1)
orig = np.zeros((ph, pw), bool)
if not a.base_empty:
    bman = json.load(open(os.path.join(a.base, 'manifest.json'))); bp = next(p for p in bman['parts'] if p['id'] == a.slot)
    blay = cv2.imread(os.path.join(a.base, bp['file']), -1); bx, by = bp['offset']; bh, bw = blay.shape[:2]
    orig[by - oy:by - oy + bh, bx - ox:bx - ox + bw] = blay[..., 3] >= 128
ext = (lay[..., 3] >= 128) & ~orig
here = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp()
F = np.zeros((ph, pw), bool); stats = {}
for an in a.anims.split(','):
    d = os.path.join(a.work, an); order = ','.join(s['name'] for s in json.load(open(os.path.join(d, 'spine', 'jiuwei.json')))['slots'])
    maps = {}
    for tag, base in (('c', d), ('r', os.path.join(a.ref, an))):
        f = os.path.join(tmp, f'{an}_{tag}.npz')
        subprocess.run([sys.executable, os.path.join(here, 's4_underlay_leak.py'), os.path.join(base, 'fr'), '--part', a.slot, '--order', order,
                        '--interior-ok', '--map', f], check=True, stdout=subprocess.DEVNULL)
        maps[tag] = np.load(f)['m'] > 0
    va = json.load(open(os.path.join(d, 'verts_all.json')))['slots'][a.slot]
    uv = np.array(va['uv']).reshape(-1, 2) * [pw, ph]; n_new = 0
    for fi, fr in enumerate(va['frames']):
        if fr is None or fi >= len(maps['c']) or (FR and fi not in FR): continue
        nl = maps['c'][fi] & ~cv2.dilate(maps['r'][fi].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        ys, xs = np.nonzero(nl)
        if not len(xs): continue
        n_new += len(xs)
        wv = np.array(fr).reshape(-1, 2); img = np.c_[wv[:, 0] + W0 / 2, H0 - wv[:, 1]]
        k = min(a.k, len(img)); tree = cKDTree(img); q = np.c_[xs, ys].astype(float); _, ii = tree.query(q, k=k)
        for j in range(len(q)):
            M = np.linalg.lstsq(np.c_[img[ii[j]], np.ones(k)], uv[ii[j]], rcond=None)[0]
            p = np.r_[q[j], 1] @ M; px, py = int(round(p[0])), int(round(p[1]))
            if 0 <= px < pw and 0 <= py < ph: F[py, px] = True
    stats[an] = {'new_leak_px': n_new}
if a.grow > 0: F = cv2.dilate(F.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)).astype(bool)
cut = F & ext
out = lay.copy(); out[cut] = 0
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    if os.path.exists(a.out): shutil.rmtree(a.out)
    shutil.copytree(a.layers, a.out)
cv2.imwrite(os.path.join(a.out, part['file']), out)
rep = {'slot': a.slot, 'ext_px': int(ext.sum()), 'forbid_px': int(F.sum()), 'cut_px': int(cut.sum()), 'ext_left': int((ext & ~cut).sum()), 'per_anim': stats}
json.dump(rep, open(os.path.join(a.out, a.slot + '_trim_report.json'), 'w'), ensure_ascii=False, indent=1)
if a.mask_out:
    vis = np.zeros((ph, pw, 3), np.uint8); vis[orig] = (120, 120, 120); vis[ext & ~cut] = (255, 0, 255); vis[cut] = (0, 255, 0)
    cv2.imwrite(a.mask_out, cv2.resize(vis, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST))
print(json.dumps(rep, ensure_ascii=False))
