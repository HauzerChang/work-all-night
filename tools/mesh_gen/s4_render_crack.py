"""S4 chunk343:渲染空間細暗裂線計數(AC5c)。
python tools/mesh_gen/s4_render_crack.py <fr_dir> [--slot tails_mass] [--roi x0,y0,x1,y1]
對 PER_SLOT 渲染的該 slot 圖層:black-hat(5x5 close − Y)> 45 且周圍亮(close>120)且 α≥128 → 細暗線像素;
3px 以上連通才算(去單點)。印每幀數量與 max/mean;與 setup(f 動畫前)同指標比較 → excess = 幀值 − setup 值(天然毛縫基線)。"""
import sys, glob, os, json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--roi')
a = ap.parse_args()
def crack(p):
    im = cv2.imread(p, -1); al = im[:, :, 3] >= 128; Y = cv2.cvtColor(im[:, :, :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
    if a.roi:
        x0, y0, x1, y1 = map(int, a.roi.split(',')); m = np.zeros_like(al); m[y0:y1, x0:x1] = True; al &= m
    clo = cv2.morphologyEx(Y, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); k = ((clo - Y > 45) & (clo > 120) & al).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(k); return int(sum(st[i, 4] for i in range(1, n) if st[i, 4] >= 3))
fs = sorted(glob.glob(os.path.join(a.fr, 'slots', f'f*_{a.slot}.png'))); v = [crack(p) for p in fs]
s0 = crack(os.path.join(a.fr, 'slots', f'setup_{a.slot}.png'))
print(json.dumps({'setup': s0, 'max': max(v), 'mean': round(float(np.mean(v)), 1), 'excess_max': max(v) - s0, 'per_frame': v}))
