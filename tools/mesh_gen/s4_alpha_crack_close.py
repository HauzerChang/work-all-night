"""S4 chunk376:α 裂縫補實(沿某前件邊界)。SAM 切件在前件(hair_main)交界留下 1px α≈0 斜線 → setup 時透出底墊成黑斷線、尾巴擺動時變成移動的黑裂線。
python tools/mesh_gen/s4_alpha_crack_close.py <layers_in> <layers_out> [--slot tails_mass] [--near hair_main] [--k 7] [--dil 5] [--mask-out M.png]
crack = close_k(α) − α > 30 且 close ≥ 200 且 α < 128;只取距 --near 件(manifest α≥128)外擴 dil px 內者(全件補 → boot/sash 切線 slip + AC3s_c 退,chunk376 r3)。
補法:α=255、RGB = TELEA(r=2)以鄰近尾巴像素。印補實像素數。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('out'); ap.add_argument('--slot', default='tails_mass')
ap.add_argument('--near', default='hair_main'); ap.add_argument('--k', type=int, default=7); ap.add_argument('--dil', type=int, default=5); ap.add_argument('--mask-out')
a = ap.parse_args(); H, W = 898, 460
if os.path.abspath(a.out) != os.path.abspath(a.layers): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.layers, 'manifest.json')))
def full(pid):
    P = next(p for p in m['parts'] if p['id'] == pid); im = cv2.imread(os.path.join(a.layers, P['file']), -1); x, y = P['offset']
    c = np.zeros((H, W, 4), np.uint8); c[y:y + im.shape[0], x:x + im.shape[1]] = im; return P, im.shape[:2], c
P, (h, w), c = full(a.slot); _, _, n = full(a.near); A = c[:, :, 3]
Ac = cv2.morphologyEx(A, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k)))
crk = (Ac.astype(int) - A > 30) & (Ac >= 200) & (A < 128)
crk &= cv2.dilate((n[:, :, 3] >= 128).astype(np.uint8), np.ones((a.dil, a.dil), np.uint8)) > 0
fill = cv2.inpaint(np.ascontiguousarray(c[:, :, :3]), crk.astype(np.uint8), 2, cv2.INPAINT_TELEA)
c[crk, :3] = fill[crk]; c[crk, 3] = 255; x0, y0 = P['offset']
cv2.imwrite(os.path.join(a.out, P['file']), c[y0:y0 + h, x0:x0 + w])
if a.mask_out: cv2.imwrite(a.mask_out, crk.astype(np.uint8) * 255)
print(json.dumps({'closed': int(crk.sum())}))
