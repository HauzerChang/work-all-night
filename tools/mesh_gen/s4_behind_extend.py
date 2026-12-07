"""S4 chunk371:「件在上層件後方的延續」底墊(不看接縫、純幾何):from 件外擴 band px,只在 setup 被新件之上各件 α≥250 完全蓋住處,
RGB = Telea(from 件 α≥200 像素為源),α=255;外加 --feather。新件 manifest part,cfg underlay 綁 from 件的骨(bone)、插在 below 件之下。
用途:尾巴擺開時,原被髮蓋住的尾巴延續面跟著尾巴移入縫(物理上尾巴本就在髮後延續),不像頭骨底墊會在另一相位外漏。
python tools/mesh_gen/s4_behind_extend.py --layers L --out L2 --from tails_mass --name tails_under --below tails_mass --setup-slots S --order a,b,.. --band 12 --roi x0,y0,x1,y1"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser()
for k in ['--layers', '--out', '--name', '--below', '--setup-slots', '--order', '--roi']: ap.add_argument(k, required=True)
ap.add_argument('--from', dest='frm', required=True); ap.add_argument('--band', type=int, default=12); ap.add_argument('--feather', type=int, default=0); ap.add_argument('--report', default=None); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.out, 'manifest.json'))); W, H = m['size']
P = next(q for q in m['parts'] if q['id'] == a.frm); im = cv2.imread(os.path.join(a.out, P['file']), -1)
F = np.zeros((H, W, 4), np.uint8); ox, oy = P['offset']; h, w = im.shape[:2]; F[oy:oy + h, ox:ox + w] = im
order = a.order.split(','); above = order[order.index(a.below):]   # 新件插在 below 之下 → below 及其上都蓋它
cov = np.zeros((H, W), bool)
for s in above:
    q = os.path.join(a.setup_slots, f'setup_{s}.png')
    if os.path.exists(q): cov |= cv2.imread(q, -1)[:, :, 3] >= 250
x0, y0, x1, y1 = map(int, a.roi.split(',')); roi = np.zeros((H, W), bool); roi[y0:y1, x0:x1] = True
fa = F[:, :, 3] >= 128
dist = cv2.distanceTransform((~fa).astype(np.uint8), cv2.DIST_L2, 3)
G = (~fa) & (dist <= a.band) & cov & roi
src = F[:, :, 3] >= 200
col = cv2.inpaint(np.where(src[..., None], F[:, :, :3], 0).astype(np.uint8), ((~src) & (dist <= a.band + 3)).astype(np.uint8), 5, cv2.INPAINT_TELEA)
O = np.zeros((H, W, 4), np.uint8); O[G, :3] = col[G]; O[G, 3] = 255
ys, xs = np.where(O[:, :, 3] > 0); nx0, ny0, nx1, ny1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
idx = max(int(p['file'].split('_')[0]) for p in m['parts'] if p['file'][:2].isdigit()) + 1; fn = f'{idx:02d}_{a.name}.png'
cv2.imwrite(os.path.join(a.out, fn), O[ny0:ny1, nx0:nx1])
m['parts'] = [p for p in m['parts'] if p['id'] != a.name] + [{'name': a.name, 'id': a.name, 'z': 0, 'opacity': 255, 'offset': [int(nx0), int(ny0)], 'size': [int(nx1 - nx0), int(ny1 - ny0)], 'file': fn,
    'notes': f's4_behind_extend: {a.frm} 後方延續 band={a.band} roi={a.roi}(setup 被 {a.below}+上層蓋住處)'}]
json.dump(m, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
rep = {'name': a.name, 'G_px': int(G.sum()), 'bbox': [int(nx0), int(ny0), int(nx1 - nx0), int(ny1 - ny0)], 'file': fn}
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
