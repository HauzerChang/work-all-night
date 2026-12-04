"""S4 chunk352:把 rest_* region(不在 manifest)包成臨時 layers 件,給 s4_zone_gate / s4_patch_fill 用。
python tools/mesh_gen/s4_rest_part.py <layers_in> <rest_fg.png> <setup_<slot>.png> <layers_out> [--slot rest_tails_r]
件 = rest_fg × (setup 渲染 α>0),offset 0,0、z 99(最後)。修補後用 s4_rest_merge.py 併回 rest_fg。"""
import sys, json, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('L'); ap.add_argument('REST'); ap.add_argument('SETUP'); ap.add_argument('OUT'); ap.add_argument('--slot', default='rest_tails_r'); a = ap.parse_args()
shutil.copytree(a.L, a.OUT, dirs_exist_ok=True); M = json.load(open(a.L + '/manifest.json')); r = cv2.imread(a.REST, -1).copy(); s = cv2.imread(a.SETUP, -1)[:, :, 3]
r[s == 0] = 0; fn = f'99_{a.slot}.png'; cv2.imwrite(a.OUT + '/' + fn, r)
M['parts'] = [p for p in M['parts'] if p['id'] != a.slot] + [{'id': a.slot, 'file': fn, 'offset': [0, 0], 'size': [r.shape[1], r.shape[0]], 'z': 99}]
json.dump(M, open(a.OUT + '/manifest.json', 'w'), indent=1)
