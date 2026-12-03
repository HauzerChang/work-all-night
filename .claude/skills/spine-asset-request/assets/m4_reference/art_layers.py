"""美術分層 PSD → 綁骨用圖層(layers_art/)+ 關節幾何(art_geo.json)。
python scripts/art_layers.py <art.psd> <out_dir>
- 每層裁切成 PNG,manifest 記 id / 美術圖層名 / offset / size / 繪製順序(由下往上 = 美術順序)
- 腳:相鄰兩段 alpha 重疊處的質心 = 關節;根 = 大腿上離膝最遠的點;爪尖 = 爪上離踝最遠的點
- 倒牙尖 = 刃上(支點以上)離支點最遠的點;眼睛中心 = 眼睛圖層質心
"""
import sys, os, json
import numpy as np, cv2
from psd_tools import PSDImage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import PIVOT

art_p, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
# 美術圖層 → (id, 腳, 段)。腳:L1=後、L2=中、L3=前;R 同。段:up 大腿、lo 小腿、claw 爪(後腳只有 up＋claw)
ID = {
    'Inner_Body': ('under', None, None), 'Eye_L': ('eye_L_img', None, None), 'Eye_R': ('eye_R_img', None, None),
    'Face_Armor': ('head', None, None), 'Shell': ('shell', None, None),
    'Front_Blade_L': ('fang_L', None, None), 'Front_Blade_L_2': ('fang_L_arm', None, None),
    'Front_Blade_R': ('fang_R', None, None), 'Front_Blade_R_2': ('fang_R_arm', None, None),
    'Leg_L_Rear': ('L1_up', 'L1', 'up'), 'Claw_L_Rear': ('L1_claw', 'L1', 'claw'),
    'Leg_L_Mid_2': ('L2_up', 'L2', 'up'), 'Leg_L_Mid_1': ('L2_lo', 'L2', 'lo'), 'Claw_L_Mid': ('L2_claw', 'L2', 'claw'),
    'Leg_L_Front_2': ('L3_up', 'L3', 'up'), 'Leg_L_Front_1': ('L3_lo', 'L3', 'lo'), 'Claw_L_Front': ('L3_claw', 'L3', 'claw'),
    'Leg_R_Rear': ('R1_up', 'R1', 'up'), 'Claw_R_Rear': ('R1_claw', 'R1', 'claw'),
    'Leg_R_Mid': ('R2_up', 'R2', 'up'), 'Leg_R_Mid_1': ('R2_lo', 'R2', 'lo'), 'Claw_R_Mid': ('R2_claw', 'R2', 'claw'),
    'Leg_R_Front_2': ('R3_up', 'R3', 'up'), 'Leg_R_Front_1': ('R3_lo', 'R3', 'lo'), 'Claw_R_Front': ('R3_claw', 'R3', 'claw'),
}
psd = PSDImage.open(art_p); W, H = psd.size
order = []
def walk(g):
    for ly in g:
        if ly.is_group(): walk(ly)
        else: order.append(ly)
walk(psd)
full, man = {}, {'source': os.path.basename(art_p), 'size': [W, H], 'parts': []}
for z, ly in enumerate(order):   # z = 由下往上
    pid, leg, seg = ID[ly.name]
    p = np.array(ly.topil().convert('RGBA')); x, y = ly.left, ly.top
    c = np.zeros((H, W, 4), np.uint8); c[y:y + p.shape[0], x:x + p.shape[1]] = p[:H - y, :W - x]
    c = cv2.cvtColor(c, cv2.COLOR_RGBA2BGRA); full[pid] = c
    ys, xs = np.nonzero(c[:, :, 3] > 0); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cv2.imwrite(os.path.join(out, pid + '.png'), c[y0:y1, x0:x1])
    man['parts'].append({'id': pid, 'art': ly.name, 'file': pid + '.png', 'offset': [int(x0), int(y0)], 'size': [int(x1 - x0), int(y1 - y0)], 'order': z, 'leg': leg, 'seg': seg})
json.dump(man, open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

A = lambda pid: full[pid][:, :, 3] > 128
def joint(a, b):
    ov = (cv2.dilate(A(a).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & A(b)
    if ov.sum() < 5:   # 不重疊:取兩件最近點的中點
        pa = np.argwhere(A(a)); pb = np.argwhere(A(b))
        da = cv2.distanceTransform((~A(b)).astype(np.uint8), cv2.DIST_L2, 5)
        k = np.argmin(da[A(a)]); yx = pa[k]; return [float(yx[1]), float(yx[0])]
    ys, xs = np.nonzero(ov); return [float(xs.mean()), float(ys.mean())]
def farthest(pid, p, cond=None):
    ys, xs = np.nonzero(A(pid))
    if cond is not None:
        m = cond(xs, ys); xs, ys = xs[m], ys[m]
    d = np.hypot(xs - p[0], ys - p[1]); k = int(np.argmax(d)); return [float(xs[k]), float(ys[k])]

geo = {'legs': {}, 'eyes': {}, 'fang_tip': {}}
for lg in ('L1', 'L2', 'L3', 'R1', 'R2', 'R3'):
    side = -1 if lg[0] == 'L' else 1
    if lg + '_lo' in full:
        knee = joint(lg + '_up', lg + '_lo'); ankle = joint(lg + '_lo', lg + '_claw')
        root = farthest(lg + '_up', knee); tip = farthest(lg + '_claw', ankle)
        geo['legs'][lg] = {'segments': 3, 'root': root, 'knee': knee, 'ankle': ankle, 'tip': tip, 'side': side}
    else:
        ankle = joint(lg + '_up', lg + '_claw')
        root = farthest(lg + '_up', ankle); tip = farthest(lg + '_claw', ankle)
        geo['legs'][lg] = {'segments': 2, 'root': root, 'knee': ankle, 'ankle': ankle, 'tip': tip, 'side': side}
for e in ('L', 'R'):
    ys, xs = np.nonzero(A(f'eye_{e}_img')); geo['eyes'][e] = [float(xs.mean()), float(ys.mean())]
for f in ('fang_L', 'fang_R'):
    pv = PIVOT[f]
    geo['fang_tip'][f] = farthest(f, pv, lambda xs, ys: ys < pv[1])
    geo.setdefault('fang_pivot_in_arm', {})[f] = bool(A(f + '_arm')[int(pv[1]), int(pv[0])])
json.dump(geo, open(os.path.join(out, 'art_geo.json'), 'w'), indent=1)
print(json.dumps(geo, indent=0))
