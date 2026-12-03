"""S4 接縫底墊帶(chunk 345):前件(例 hair_main)移動時,其邊緣與後件(rest / tails_mass)之間露出細縫 → 把前件
「離後件 α 邊界 ≤ band px、且後件此處透明」的像素複製進後件(RGB/α = 前件),setup 時被前件蓋住不可見。
python tools/mesh_gen/s4_seam_underlay.py --layers IN_LAYERS --rest IN_REST --out-layers OUT_LAYERS --out-rest OUT_REST \
    --front hair_main --back rest,tails_mass --band 6 [--ymin 0 --ymax 898] [--report r.json]
後件 'rest' = 全幅 rest_fg(其後由 build 再切 torso/head/sleeve_r/tails_r);其他後件 = manifest 的 layer(會擴 bbox 並更新 offset/size)。
只在 back 與 front 之間不需其他件:複製像素一律在前件 α≥128 下方 → setup 渲染不變(AC1 色差/IoU 應不變;以 s4_gap_delta 驗)。"""
import json, argparse, os, shutil, numpy as np, cv2
ap = argparse.ArgumentParser()
for k in ['--layers', '--rest', '--out-layers', '--out-rest', '--front', '--back']: ap.add_argument(k, required=True)
ap.add_argument('--band', type=int, default=6); ap.add_argument('--ymin', type=int, default=0); ap.add_argument('--ymax', type=int, default=898)
ap.add_argument('--report'); a = ap.parse_args()
H, W = 898, 460
if os.path.abspath(a.layers) != os.path.abspath(a.out_layers):
    shutil.copytree(a.layers, a.out_layers, dirs_exist_ok=True)
M = json.load(open(a.out_layers + '/manifest.json')); P = {p['id']: p for p in M['parts']}
def full(pid):
    if pid == 'rest': return cv2.imread(a.rest, -1)
    p = P[pid]; im = cv2.imread(a.out_layers + '/' + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    F = np.zeros((H, W, 4), np.uint8); F[y:y + h, x:x + w] = im; return F
def save(pid, F):
    if pid == 'rest': cv2.imwrite(a.out_rest, F); return
    ys, xs = np.where(F[:, :, 3] > 0); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cv2.imwrite(a.out_layers + '/' + P[pid]['file'], F[y0:y1, x0:x1]); P[pid]['offset'] = [int(x0), int(y0)]; P[pid]['size'] = [int(x1 - x0), int(y1 - y0)]
Fr = full(a.front); fa = Fr[:, :, 3] >= 128; rep = {'front': a.front, 'band': a.band, 'added': {}}
backs = a.back.split(',')
if 'rest' not in backs and os.path.abspath(a.rest) != os.path.abspath(a.out_rest): shutil.copy(a.rest, a.out_rest)
yy = np.mgrid[:H, :W][0]; yok = (yy >= a.ymin) & (yy < a.ymax)
for b in backs:
    B = full(b); ba = B[:, :, 3] >= 128
    dist = cv2.distanceTransform((~ba).astype(np.uint8), cv2.DIST_L2, 3)
    add = fa & ~ba & (B[:, :, 3] < 128) & (dist <= a.band) & yok
    B[add] = Fr[add]; save(b, B); rep['added'][b] = int(add.sum())
json.dump(M, open(a.out_layers + '/manifest.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(rep))
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
