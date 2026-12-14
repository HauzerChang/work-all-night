#!/usr/bin/env python3
"""chunk410:清 α 類修補(s4_island_drop)的動畫破洞回補。setup 時底下件 α≥250 全墊 ≠ 動畫中仍全墊(底下件會擺開)。
python tools/mesh_gen/s4_hole_restore.py <ref_layers> <new_layers> <ref_q_tag_dir> <new_q_tag_dir> <out> [--grow 3] [--thr 16]
  ref/new_q_tag_dir = quick_ac5t.sh 的 $Q/<tag>(含 <Anim>/fr/fNN.png)
洞 = 任一動畫任一幀 new 幀 α 比 ref 低 >thr;對 new≠ref 的件,把洞(膨脹 grow)內被改過的像素還原 ref。
近似:清 α 的件在洞附近位移小(leg_left/belt 位移 ≤ 數 px);還原後須重渲染驗證洞 = 0。"""
import argparse, glob, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('ref'); ap.add_argument('new'); ap.add_argument('rq'); ap.add_argument('nq'); ap.add_argument('out')
ap.add_argument('--grow', type=int, default=3); ap.add_argument('--thr', type=int, default=16); a = ap.parse_args(); H0, W0 = 898, 460
Hm = np.zeros((H0, W0), bool); per = {}
for A in sorted(os.listdir(a.nq)):
    fs = sorted(glob.glob(os.path.join(a.nq, A, 'fr', 'f[0-9]*.png')))
    if not fs: continue
    n = 0
    for f in fs:
        b = cv2.imread(f, -1); r = cv2.imread(f.replace(a.nq.rstrip('/'), a.rq.rstrip('/'), 1), -1)
        if b is None or r is None: continue
        h = (r[:, :, 3].astype(int) - b[:, :, 3].astype(int)) > a.thr; Hm |= h; n += int(h.sum())
    per[A] = n
print('holes px·frames', per, 'union', int(Hm.sum()))
G = cv2.dilate(Hm.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0
if os.path.abspath(a.out) != os.path.abspath(a.new): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.new, a.out)
M = json.load(open(os.path.join(a.new, 'manifest.json'))); rep = {'holes': per, 'union': int(Hm.sum()), 'restored': {}}
for P in M['parts']:
    A_ = cv2.imread(os.path.join(a.ref, P['file']), -1); B = cv2.imread(os.path.join(a.new, P['file']), -1)
    if A_ is None or B is None or A_.shape != B.shape: continue
    ch = (A_ != B).any(2)
    if not ch.any(): continue
    x, y = P['offset']; h, w = B.shape[:2]; R = ch & G[y:y + h, x:x + w]
    if R.any(): B[R] = A_[R]; cv2.imwrite(os.path.join(a.out, P['file']), B); rep['restored'][P['id']] = int(R.sum()); print(P['id'], 'restored', int(R.sum()), 'of changed', int(ch.sum()))
json.dump(rep, open(os.path.join(a.out, 'hole_restore.json'), 'w'), indent=1)
