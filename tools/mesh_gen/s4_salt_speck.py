"""S4 chunk369:渲染層級「椒鹽碎斑」計數(AC12s 全對推廣的獨立證據;不用件歸屬規則)。
python tools/mesh_gen/s4_salt_speck.py <fr_dir> --pts x,y;x,y.. [--win 41] [--de 30] [--small 20] [--json J]
每幀合成圖(fNN.png;α 以中灰底合成)→ Lab;與 7×7 中值濾波差 ΔE > de 的像素,取 8 連通 < small px 的小塊 = 碎斑;
只在 pts 為中心的 win×win 視窗聯集內計。報告 per_frame、setup、excess = max(frame − setup)。"""
import json, glob, os, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--pts', required=True)
ap.add_argument('--win', type=int, default=41); ap.add_argument('--de', type=float, default=30); ap.add_argument('--small', type=int, default=20); ap.add_argument('--json')
a = ap.parse_args()
def comp(p):
    im = cv2.imread(p, -1)
    if im.shape[2] == 4: al = im[:, :, 3:4] / 255.; im = (im[:, :, :3] * al + 128 * (1 - al)).astype(np.uint8)
    return im
im0 = comp(os.path.join(a.fr, 'setup.png')); H, W = im0.shape[:2]; R = np.zeros((H, W), bool); h = a.win // 2
for t in a.pts.split(';'):
    x, y = map(int, t.split(',')); R[max(0, y - h):y + h + 1, max(0, x - h):x + h + 1] = True
def salt(im):
    L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(float); Md = cv2.cvtColor(cv2.medianBlur(im, 7), cv2.COLOR_BGR2LAB).astype(float)
    m = (np.linalg.norm(L - Md, axis=2) > a.de) & R
    n, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return int(sum(st[i, 4] for i in range(1, n) if st[i, 4] < a.small))
s0 = salt(im0); per = [salt(comp(f)) for f in sorted(glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png')))]
res = {'setup': s0, 'per_frame': per, 'max': max(per), 'mean': round(float(np.mean(per)), 1), 'excess_max': max(per) - s0}
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps(res))
