"""量測「隱藏補圖區 vs 可見區」交界亮度階梯(前件擺動時露出的硬邊),s4_seam_harmonize 的驗收。
python tools/mesh_gen/s4_hidden_step_metric.py <layers_dir> [part=tails_mass]
step = 交界兩側各 3px 帶的局部平均亮度差(以 7x7 平均後,沿交界取樣)的中位數/p90。
baseline = 同一條交界整體平移進可見區 8px 後量的值(天然紋理對比,不跨補圖界)→ 達標:step_p90 ≤ 1.5×baseline_p90。"""
import sys, json, cv2, numpy as np
L = sys.argv[1].rstrip('/') + '/'; part = sys.argv[2] if len(sys.argv) > 2 else 'tails_mass'
m = json.load(open(L + 'manifest.json')); H, W = 898, 460; full = {}
for p in m['parts']:
    im = cv2.imread(L + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H, W, 4), np.uint8); c[y:y + h, x:x + w] = im; full[p['id']] = c
P = next(p for p in m['parts'] if p['id'] == part); c = full[part]; al = c[:, :, 3] >= 128
front = np.zeros((H, W), bool)
for q in m['parts']:
    if q['z'] < P['z']: front |= full[q['id']][:, :, 3] >= 128
hid = al & front; vis = al & ~front
Y = cv2.blur(cv2.cvtColor(c[:, :, :3], cv2.COLOR_BGR2GRAY).astype(float), (7, 7))
def side_mean(mask, band):
    return mask & band
def step(hmask):
    d_in = cv2.distanceTransform(hmask.astype(np.uint8), cv2.DIST_L2, 3)
    d_out = cv2.distanceTransform((~hmask).astype(np.uint8), cv2.DIST_L2, 3)
    bnd = (d_out > 0) & (d_out <= 1.5) & vis & (cv2.erode(al.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
    ys, xs = np.where(bnd); out = []
    gy, gx = np.gradient(d_out - d_in)  # 指向 hidden 外
    for y, x in zip(ys[::3], xs[::3]):
        n = np.array([gy[y, x], gx[y, x]]); nn = np.linalg.norm(n)
        if nn < 1e-6: continue
        n /= nn; a = (int(round(y + 3 * n[0])), int(round(x + 3 * n[1]))); b = (int(round(y - 4 * n[0])), int(round(x - 4 * n[1])))
        if not (0 <= a[0] < H and 0 <= b[0] < H and 0 <= a[1] < W and 0 <= b[1] < W): continue
        if vis[a] and hmask[b]: out.append(abs(Y[a] - Y[b]))
    return np.array(out)
s = step(hid)
# baseline:hidden 區往可見方向推 8px 後的假交界(兩側皆原圖)
shift = cv2.dilate(hid.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) > 0
vis_save = vis.copy(); vis = vis & ~shift; bs = step(shift & al); vis = vis_save
if len(s) == 0 or len(bs) == 0:
    print(json.dumps({'n': int(len(s)), 'note': '交界取樣不足(小件被 9px 侵蝕吃光),本指標不適用 → 目視'})); raise SystemExit
r = {'step_med': round(float(np.median(s)), 2), 'step_p90': round(float(np.percentile(s, 90)), 2), 'n': len(s),
     'base_med': round(float(np.median(bs)), 2), 'base_p90': round(float(np.percentile(bs, 90)), 2)}
r['pass'] = r['step_p90'] <= 1.5 * r['base_p90']; print(json.dumps(r))
