"""S4 chunk376:把補圖結果併回 layers,只接受 hidden 像素(setup 被上層件蓋住)的改動 → setup 渲染保證不變。
python tools/mesh_gen/s4_hidden_merge.py <layers_in> <exp.npz> <filled.png> <layers_out> [--slot tails_mass]
filled.png:全畫布(898×460)或與圖層同尺寸。可見像素(~hidden)一律還原;印改動像素數與 visible 被拒數。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exp'); ap.add_argument('filled'); ap.add_argument('out'); ap.add_argument('--slot', default='tails_mass')
ap.add_argument('--opaque', type=int, default=0, help='>0:另要求上層件合成 α ≥ 此值(0–255)才接受(半透明前緣下的後件像素在 setup 仍透出;chunk376 r1 漏 175px)')
ap.add_argument('--setup-slots', help='合成 α 改用 <dir>/setup_<slot>.png(含 rest_* 等非 manifest 件);需 --order')
ap.add_argument('--order', help='slot 名 draw order(逗號)')
a = ap.parse_args(); H, W = 898, 460
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); P = next(p for p in m['parts'] if p['id'] == a.slot)
im = cv2.imread(os.path.join(a.layers, P['file']), -1); x0, y0 = P['offset']; h, w = im.shape[:2]
f = cv2.imread(a.filled, -1)
if f.shape[:2] == (H, W): f = f[y0:y0 + h, x0:x0 + w]
hid = np.load(a.exp)['hidden'][y0:y0 + h, x0:x0 + w]
if a.opaque:
    T = np.ones((H, W), np.float64)  # 透過率 Π(1−α)
    if a.setup_slots:
        od = a.order.split(','); 
        for n in od[od.index(a.slot) + 1:]:
            q = cv2.imread(os.path.join(a.setup_slots, f'setup_{n}.png'), -1)
            if q is not None: T *= 1 - q[:, :, 3] / 255.0
    else:
        for q in m['parts']:
            if q['z'] < P['z']:
                qi = cv2.imread(os.path.join(a.layers, q['file']), -1); qx, qy = q['offset']; qh, qw = qi.shape[:2]
                t_ = np.zeros((H, W)); t_[qy:qy + qh, qx:qx + qw] = qi[:, :, 3] / 255.0; T *= 1 - t_
    hid = hid & ((1 - T[y0:y0 + h, x0:x0 + w]) * 255 >= a.opaque)
diff = (f != im).any(2); acc = diff & hid; rej = diff & ~hid
o = im.copy(); o[acc] = f[acc]; cv2.imwrite(os.path.join(a.out, P['file']), o)
print(json.dumps({'changed': int(acc.sum()), 'rejected_visible': int(rej.sum())}))
