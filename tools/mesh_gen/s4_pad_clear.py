"""S4 chunk367:清除「setup 被上層完全蓋住」的隱藏底墊 α(mask 內)—— 上層剛性移開後露出的是更下層(如肩 sleeve_left),而不是夾層件的暗底墊。
條件:mask(可 --dilate)內 ∧ 件 α>0 ∧ setup 時上層件(order 中在其後)任一 α≥--cover(預設 250)且 RGB 與本件差 ≥12(同色共用像素不算遮)。
setup 合成在上層 α=255 處位元不變(α≥250 但 <255 處會有 ≤2% 混色差,報告列出)。
python tools/mesh_gen/s4_pad_clear.py --layers IN --out-layers OUT --setup-slots FR/slots --order a,b,.. --slots hair_front_left,choker --mask M.png [--dilate 3] [--report r.json]"""
import json, argparse, os, shutil, numpy as np, cv2
ap = argparse.ArgumentParser()
for k in ['--layers', '--out-layers', '--setup-slots', '--order', '--slots', '--mask']: ap.add_argument(k, required=True)
ap.add_argument('--dilate', type=int, default=0); ap.add_argument('--cover', type=int, default=250); ap.add_argument('--report')
a = ap.parse_args()
if os.path.abspath(a.layers) != os.path.abspath(a.out_layers): shutil.copytree(a.layers, a.out_layers, dirs_exist_ok=True)
M = json.load(open(a.out_layers + '/manifest.json')); P = {p['id']: p for p in M['parts']}; order = a.order.split(',')
mk = cv2.imread(a.mask, 0) > 0
if a.dilate: mk = cv2.dilate(mk.astype(np.uint8), np.ones((2 * a.dilate + 1,) * 2, np.uint8)) > 0
S = {n: cv2.imread(os.path.join(a.setup_slots, f'setup_{n}.png'), -1) for n in order}; rep = {}
for nm in a.slots.split(','):
    p = P[nm]; f = a.out_layers + '/' + p['file']; im = cv2.imread(f, -1); ox, oy = p['offset']; h, w = im.shape[:2]; me = S[nm]
    cov = np.zeros(mk.shape, np.uint8)
    for n in order[order.index(nm) + 1:]:
        u = S[n]
        if u is not None: cov = np.maximum(cov, np.where(np.abs(u[:, :, :3].astype(np.int16) - me[:, :, :3]).max(2) < 12, 0, u[:, :, 3]).astype(np.uint8))
    sel = mk & (cov >= a.cover); ys, xs = np.nonzero(sel); ly, lx = ys - oy, xs - ox; ok = (ly >= 0) & (ly < h) & (lx >= 0) & (lx < w)
    ly, lx, ys, xs = ly[ok], lx[ok], ys[ok], xs[ok]; hit = im[ly, lx, 3] > 0
    im[ly[hit], lx[hit], 3] = 0; cv2.imwrite(f, im)
    rep[nm] = {'cleared': int(hit.sum()), 'partial_cover_lt255': int((cov[ys[hit], xs[hit]] < 255).sum())}
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
