#!/usr/bin/env python3
"""S4 chunk430 (i6):AA 疊邊底墊(anti-alias underlap pad)。
診斷(log s4-2026-12-17-430):渲染「內部透底細縫」~3.3k px/幀中 ~87% 是 α 128–199 —— 前件與後件邊界剛好重合,
次像素移動時兩條雙線性反鋸齒邊互疊(1-(1-af)(1-ab) < 1),不是真縫(真縫 α<64 ≈ setup 量)。動作幅度 ×0.1 就飽和 7 成。
修:每個後件 P 把 α 往外長 r px,**只長在 setup 被其上方各 slot α≥cov_thr 完全蓋住處**(setup 不可見),RGB = TELEA(P 自身 α≥200)。
python tools/mesh_gen/s4_aa_underlap.py <layers_in> <layers_out> --setup-slots <fr/slots> --json <spine/jiuwei.json> [--r 2] [--parts a,b] [--skip a,b] [--report r.json]"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('out'); ap.add_argument('--setup-slots', required=True); ap.add_argument('--json', required=True)
ap.add_argument('--r', type=float, default=2); ap.add_argument('--parts', default=''); ap.add_argument('--skip', default='')
ap.add_argument('--cov-thr', type=int, default=250); ap.add_argument('--report'); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.out, 'manifest.json'))); W, H = m['size']
order = [s['name'] for s in json.load(open(a.json))['slots']]
setup = {s: cv2.imread(os.path.join(a.setup_slots, f'setup_{s}.png'), -1) for s in order}
setup = {s: (v[:, :, 3] if v is not None else np.zeros((H, W), np.uint8)) for s, v in setup.items()}
only = set(filter(None, a.parts.split(','))); skip = set(filter(None, a.skip.split(',')))
rep = {}
for P in m['parts']:
    pid = P['id']
    if pid not in order or (only and pid not in only) or pid in skip: continue
    im = cv2.imread(os.path.join(a.out, P['file']), -1); ox, oy = P['offset']; h, w = im.shape[:2]
    F = np.zeros((H, W, 4), np.uint8); F[oy:oy + h, ox:ox + w] = im
    cov = np.zeros((H, W), bool)
    for s in order[order.index(pid) + 1:]: cov |= setup[s] >= a.cov_thr
    fa = F[:, :, 3] >= 128
    dist = cv2.distanceTransform((~fa).astype(np.uint8), cv2.DIST_L2, 3)
    G = (F[:, :, 3] < 128) & (dist <= a.r) & cov
    if not G.any(): rep[pid] = 0; continue
    src = F[:, :, 3] >= 200
    col = cv2.inpaint(np.where(src[..., None], F[:, :, :3], 0).astype(np.uint8), ((~src) & (dist <= a.r + 3)).astype(np.uint8), 4, cv2.INPAINT_TELEA)
    F[G, :3] = col[G]; F[G, 3] = 255
    ys, xs = np.where(F[:, :, 3] > 0); x0, y0, x1, y1 = min(xs.min(), ox), min(ys.min(), oy), max(xs.max() + 1, ox + w), max(ys.max() + 1, oy + h)
    cv2.imwrite(os.path.join(a.out, P['file']), F[y0:y1, x0:x1]); P['offset'] = [int(x0), int(y0)]
    if 'size' in P: P['size'] = [int(x1 - x0), int(y1 - y0)]
    rep[pid] = int(G.sum())
m.setdefault('notes_chunk430', f'aa_underlap r={a.r} cov_thr={a.cov_thr}')
json.dump(m, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(rep)); a.report and json.dump(rep, open(a.report, 'w'), indent=1)
