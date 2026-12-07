"""S4 chunk372:「近鄰帶」底墊 —— from 件在 near 件 setup 輪廓外 R px 帶內、且 setup 深處(距 setup 合成透明 ≥ --dmin)的像素,
複製成新底墊件(RGB 同 from、α=from α,外緣 --feather),只取 setup 下被 from 自己蓋住處(setup 合成差 0)。
幾何定義、不看接縫足跡(避免對閘過擬合)。cfg underlay 加 {name, bone, below:<from>}。
python tools/mesh_gen/s4_band_underlay.py --layers L --out L2 --from tails_mass --near sleeve_left --name tails_back --setup S.png --r 16 --dmin 14 [--roi x0,y0,x1,y1]"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser()
for k in ['--layers', '--out', '--from', '--near', '--name', '--setup']: ap.add_argument(k, required=True)
ap.add_argument('--r', type=int, default=16); ap.add_argument('--dmin', type=float, default=14); ap.add_argument('--feather', type=int, default=3)
ap.add_argument('--roi', default=None); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
mf = os.path.join(a.out, 'manifest.json'); m = json.load(open(mf)); W, H = m['size']
def full(pid):
    P = next(q for q in m['parts'] if q['id'] == pid); im = cv2.imread(os.path.join(a.out, P['file']), -1); F = np.zeros((H, W, 4), np.uint8)
    ox, oy = P['offset']; h, w = im.shape[:2]; F[oy:oy + h, ox:ox + w] = im; return F
Fr = full(getattr(a, 'from')); Nr = full(a.near)[:, :, 3] >= 128
su = cv2.imread(a.setup, -1)[:, :, 3] >= 128; dist = cv2.distanceTransform(su.astype(np.uint8), cv2.DIST_L2, 3)
band = (cv2.dilate(Nr.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.r + 1, 2 * a.r + 1))) > 0) & ~Nr
sel = band & (Fr[:, :, 3] >= 250) & (dist >= a.dmin)
if a.roi:
    x0, y0, x1, y1 = map(int, a.roi.split(',')); r = np.zeros_like(sel); r[y0:y1, x0:x1] = True; sel &= r
al = sel.astype(np.float32)
if a.feather:
    al = np.minimum(al, np.clip(cv2.distanceTransform(sel.astype(np.uint8), cv2.DIST_L2, 3) / a.feather, 0, 1))
out = Fr.copy(); out[:, :, 3] = (al * 255).astype(np.uint8); out[out[:, :, 3] == 0, :3] = 0
ys, xs = np.nonzero(out[:, :, 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
fn = f'{len(m["parts"]):02d}_{a.name}.png'; cv2.imwrite(os.path.join(a.out, fn), out[y0:y1, x0:x1])
m['parts'] = [p for p in m['parts'] if p['id'] != a.name] + [{'id': a.name, 'file': fn, 'z': 0, 'offset': [int(x0), int(y0)], 'size': [int(x1 - x0), int(y1 - y0)]}]
json.dump(m, open(mf, 'w'), indent=1); print(json.dumps({'name': a.name, 'px': int(sel.sum()), 'bbox': [int(x0), int(y0), int(x1), int(y1)]}))
