"""產生分層 PSD 的規格(圖層 PNG + 位置 + 群組 + 顯示/混合模式),給 psd/export_psd.js 寫檔。
python scripts/psd_spec.py <layers_dir> <fx_dir> <labels.png> <seeds.json> <src.png> <work_dir>
PSD 結構(上→下 = 前→後):
  特效 FX(加亮混合,預設隱藏:動畫裡平時透明度 0)
  補墊區域標示(隱藏)  ← 每件「原圖沒有、我補出來」的範圍,洋紅半透明,打開即疊在部件上;bridge/美術修圖時的遮罩參考
  部件(含補墊)        ← 主要交付:每件一層,補墊已墊好,可直接拿去 Spine / 給美術修
  原始切件(隱藏)      ← 純切圖、不含補墊,方便對照
  原圖參考(隱藏)
"""
import sys, os, json
import cv2, numpy as np

L, FX, lab_p, seeds_p, src_p, work = sys.argv[1:7]
os.makedirs(work, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import PIVOT

src = cv2.imread(src_p, cv2.IMREAD_UNCHANGED)
H, W = src.shape[:2]
lab = cv2.imread(lab_p, cv2.IMREAD_UNCHANGED)
names = ['bg'] + [p['id'] for p in json.load(open(seeds_p, encoding='utf-8'))['parts']]
man = {p['id']: p for p in json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8'))['parts']}
fxm = json.load(open(os.path.join(FX, 'fx_manifest.json')))
ZH = {'fang_R': '右鰲牙', 'fang_L': '左鰲牙', 'head': '頭', 'shell': '背甲', 'R3': '右腳3', 'L3': '左腳3', 'R2': '右腳2', 'L2': '左腳2',
      'R1': '右腳1', 'L1': '左腳1', 'under': '腹部陰影'}
FRONT_TO_BACK = ['fang_R', 'fang_L', 'head', 'shell', 'R3', 'L3', 'R2', 'L2', 'R1', 'L1', 'under']


def put(name, img, left, top):
    p = os.path.join(work, name + '.png')
    cv2.imwrite(p, img)
    return {'file': p, 'left': int(left), 'top': int(top)}


def full(pid):
    p = man[pid]; im = cv2.imread(os.path.join(L, p['file']), cv2.IMREAD_UNCHANGED)
    c = np.zeros((H, W, 4), np.uint8); x, y = p['offset']; h, w = im.shape[:2]
    c[y:y + h, x:x + w] = im
    return c, im, (x, y)


def crop(c):
    ys, xs = np.nonzero(c[:, :, 3] > 0)
    if not len(xs): return None, (0, 0)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    return c[y0:y1, x0:x1], (x0, y0)


groups = []
# 特效
fx_layers = []
for side in ('R', 'L'):
    e = cv2.imread(os.path.join(FX, fxm['eye_glow']['file']), cv2.IMREAD_UNCHANGED)
    cx, cy = PIVOT['eye_' + side]; h, w = e.shape[:2]
    fx_layers.append({'name': f'eye_glow_{side} 眼光', **put(f'fx_eye_{side}', e, cx - w // 2, cy - h // 2), 'hidden': True, 'blend': 'linear dodge'})
j = cv2.imread(os.path.join(FX, fxm['jade_glow']['file']), cv2.IMREAD_UNCHANGED)
fx_layers.append({'name': 'jade_glow 玉紋光', **put('fx_jade', j, *fxm['jade_glow']['offset']), 'hidden': True, 'blend': 'linear dodge'})
groups.append({'name': '特效 FX(動畫裡平時透明,預設隱藏)', 'hidden': False, 'layers': fx_layers})

# 部件(含補墊)
parts = []
for pid in FRONT_TO_BACK:
    _, im, (x, y) = full(pid)
    parts.append({'name': f'{pid} {ZH[pid]}', **put('part_' + pid, im, x, y), 'hidden': False})
part_group = {'name': '部件(含補墊)', 'hidden': False, 'layers': parts}

# 補墊區域標示
marks = []
for pid in FRONT_TO_BACK:
    c, _, _ = full(pid)
    own = (lab == names.index(pid)) if pid in names else np.zeros((H, W), bool)
    fill = (c[:, :, 3] > 0) & ~own & ~((src[:, :, 3] > 0) & own)
    if pid == 'under':
        fill = c[:, :, 3] > 0
    if not fill.any(): continue
    m = np.zeros((H, W, 4), np.uint8); m[fill] = (255, 0, 255, 150)
    im, (x, y) = crop(m)
    nm = f'{pid} 補墊範圍' if pid != 'under' else 'under 腹部陰影(整層都是生成的)'
    marks.append({'name': nm, **put('mark_' + pid, im, x, y), 'hidden': pid == 'under'})
mark_group = {'name': '補墊區域標示(洋紅=原圖沒有、補出來的)', 'hidden': True, 'layers': marks}

# 原始切件
raw = []
for pid in FRONT_TO_BACK:
    if pid not in names: continue
    own = lab == names.index(pid)
    c = src.copy(); c[:, :, 3] = np.where(own, src[:, :, 3], 0)
    im, (x, y) = crop(c)
    if im is None: continue
    raw.append({'name': f'{pid} 原始切件', **put('raw_' + pid, im, x, y), 'hidden': False})
groups += [mark_group, part_group, {'name': '原始切件(不含補墊)', 'hidden': True, 'layers': raw}]

groups.append({'name': '原圖參考', 'hidden': True, 'layers': [{'name': 'Symbol_M4 原圖', **put('ref_src', src, 0, 0), 'hidden': False}]})

# 合成預覽(PSD 縮圖/合併影像 = 部件群組,不含特效)
comp = np.zeros((H, W, 4), np.float32)
for pid in reversed(FRONT_TO_BACK):
    c, _, _ = full(pid); c = c.astype(np.float32) / 255; a = c[:, :, 3:]
    comp[:, :, :3] = c[:, :, :3] * a + comp[:, :, :3] * (1 - a); comp[:, :, 3:] = a + comp[:, :, 3:] * (1 - a)
cp = os.path.join(work, 'composite.png'); cv2.imwrite(cp, (comp * 255 + 0.5).astype(np.uint8))
spec = {'width': W, 'height': H, 'composite': cp, 'groups': groups}
json.dump(spec, open(os.path.join(work, 'spec.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({g['name']: len(g['layers']) for g in groups}, ensure_ascii=False))
