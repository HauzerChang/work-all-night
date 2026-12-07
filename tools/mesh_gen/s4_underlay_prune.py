"""S4 chunk371:底墊外擴後「外漏」剪除。把各動畫各幀 AC14u 外漏遮罩(s4_underlay_leak.py --map)經底墊該幀 region 四角逆仿射
搬回 setup 座標,聯集 dilate r 後,在其中把底墊 α 還原成 --base(外擴前)的 α(只撤外擴加上的,不動原底墊)。
python tools/mesh_gen/s4_underlay_prune.py --layers L --base L0 --out L2 --part hair_under --maps a.npz,b.npz --verts a.json,b.json [--r 2]"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser()
for k in ['--layers', '--base', '--out', '--part', '--maps', '--verts']: ap.add_argument(k, required=True)
ap.add_argument('--r', type=int, default=2); ap.add_argument('--report', default=None); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
def load(dirn):
    m = json.load(open(os.path.join(dirn, 'manifest.json'))); W, H = m['size']; P = next(q for q in m['parts'] if q['id'] == a.part)
    im = cv2.imread(os.path.join(dirn, P['file']), -1); F = np.zeros((H, W, 4), np.uint8); ox, oy = P['offset']; h, w = im.shape[:2]
    F[oy:oy + h, ox:ox + w] = im; return m, P, F, (ox, oy, w, h), W, H
m, P, F, (ox, oy, w, h), W, H = load(a.out); _, _, B, _, _, _ = load(a.base)
SC = np.float32([[ox, oy + h], [ox, oy], [ox + w, oy], [ox + w, oy + h]]); U = np.zeros((H, W), bool)
for mp, vj in zip(a.maps.split(','), a.verts.split(',')):
    M = np.load(mp)['m']; FR = json.load(open(vj))['slots'][a.part]['frames']; assert len(FR) == len(M)
    for fi, mk in enumerate(M):
        if mk.shape != (H, W) or not mk.any() or FR[fi] is None: continue
        C = np.float32(FR[fi]).reshape(4, 2); C = np.c_[C[:, 0] + W / 2, H - C[:, 1]].astype(np.float32)
        U |= cv2.warpAffine(mk.astype(np.uint8), cv2.getAffineTransform(C[:3], SC[:3]), (W, H), flags=cv2.INTER_NEAREST) > 0
U = cv2.dilate(U.astype(np.uint8), np.ones((2 * a.r + 1,) * 2, np.uint8)) > 0
sel = U & (F[:, :, 3] > B[:, :, 3]); F[sel, 3] = B[sel, 3]
ys, xs = np.where(F[:, :, 3] > 0); nx0, ny0, nx1, ny1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
cv2.imwrite(os.path.join(a.out, P['file']), F[ny0:ny1, nx0:nx1]); P['offset'] = [int(nx0), int(ny0)]; P['size'] = [int(nx1 - nx0), int(ny1 - ny0)]
P['notes'] = P.get('notes', '') + f' | chunk371 prune r={a.r} n={int(sel.sum())}'
json.dump(m, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
rep = {'part': a.part, 'leak_union_setup_px': int(U.sum()), 'pruned_px': int(sel.sum()), 'bbox_new': P['offset'] + P['size']}
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
