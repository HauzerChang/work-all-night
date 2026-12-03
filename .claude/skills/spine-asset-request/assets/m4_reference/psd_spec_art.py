"""美術版分層 PSD 規格(給 psd/export_psd.js)。python scripts/psd_spec_art.py <layers_art> <fx_art> <src.png> <work_dir>
群組(上→下):特效 FX(加亮,預設隱藏)/倒牙/頭/背甲/右腳/左腳/身體核心(含腳根墊底)/原圖參考(隱藏)"""
import sys, os, json
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import PIVOT
L, FX, src_p, work = sys.argv[1:5]
os.makedirs(work, exist_ok=True)
man = json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8'))
P = {p['id']: p for p in man['parts']}
geo = json.load(open(os.path.join(L, 'art_geo.json')))
fx = json.load(open(os.path.join(FX, 'fx_manifest.json')))
src = cv2.imread(src_p, -1); H, W = src.shape[:2]
def lay(pid, name=None):
    p = P[pid]; return {'name': name or p['art'], 'file': os.path.abspath(os.path.join(L, p['file'])), 'left': p['offset'][0], 'top': p['offset'][1], 'hidden': False}
def by_order(ids): return sorted(ids, key=lambda i: -P[i]['order'])   # 上→下
fxl = []
e = os.path.abspath(os.path.join(FX, 'eye_glow.png')); eh = cv2.imread(e, -1).shape
for s in ('R', 'L'):
    cx, cy = geo['eyes'][s]; fxl.append({'name': f'Eye_Glow_{s}', 'file': e, 'left': int(cx - eh[1] / 2), 'top': int(cy - eh[0] / 2), 'hidden': True, 'blend': 'linear dodge'})
fxl.append({'name': 'Jade_Glow', 'file': os.path.abspath(os.path.join(FX, fx['jade_glow']['file'])), 'left': fx['jade_glow']['offset'][0], 'top': fx['jade_glow']['offset'][1], 'hidden': True, 'blend': 'linear dodge'})
bk = json.load(open(os.path.join(L, 'root_backing.json')))
groups = [
    {'name': '特效 FX(動畫裡平時透明,預設隱藏)', 'hidden': False, 'layers': fxl},
    {'name': '倒牙', 'hidden': False, 'layers': [lay(i) for i in by_order(['fang_L', 'fang_L_arm', 'fang_R', 'fang_R_arm'])]},
    {'name': '頭', 'hidden': False, 'layers': [lay(i) for i in by_order(['head', 'eye_L_img', 'eye_R_img'])]},
    {'name': '背甲', 'hidden': False, 'layers': [lay('shell')]},
    {'name': 'R', 'hidden': False, 'layers': [lay(i) for i in by_order([k for k in P if k[:1] == 'R' and k[1].isdigit()])]},
    {'name': 'L', 'hidden': False, 'layers': [lay(i) for i in by_order([k for k in P if k[:1] == 'L' and k[1].isdigit()])]},
    {'name': '身體核心', 'hidden': False, 'layers': [lay('under'), {'name': 'Root_Backing(腳根墊底,AI 補)', 'file': os.path.abspath(os.path.join(L, 'root_backing.png')), 'left': bk['offset'][0], 'top': bk['offset'][1], 'hidden': False}]},
    {'name': '原圖參考', 'hidden': True, 'layers': [{'name': 'Symbol_M4 原圖', 'file': os.path.abspath(src_p), 'left': 0, 'top': 0, 'hidden': False}]},
]
# 合成預覽(不含特效)
comp = np.zeros((H, W, 4), np.float32)
for g in reversed(groups[1:-1]):
    for l in reversed(g['layers']):
        im = cv2.imread(l['file'], -1).astype(np.float32) / 255; c = np.zeros((H, W, 4), np.float32)
        x, y = l['left'], l['top']; c[y:y + im.shape[0], x:x + im.shape[1]] = im[:H - y, :W - x]
        a = c[:, :, 3:]; comp[:, :, :3] = c[:, :, :3] * a + comp[:, :, :3] * (1 - a); comp[:, :, 3:] = a + comp[:, :, 3:] * (1 - a)
cp = os.path.join(work, 'composite.png'); cv2.imwrite(cp, (comp * 255 + .5).astype(np.uint8))
json.dump({'width': W, 'height': H, 'composite': os.path.abspath(cp), 'groups': groups}, open(os.path.join(work, 'spec.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print({g['name']: len(g['layers']) for g in groups})
