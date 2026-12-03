"""鰲牙倒鉤重繪任務素材(bridge)。
python scripts/fang_prep.py <layers> <src.png> <bridge_root> <record_dir>
- 輸入:兩支鰲牙(含目前形狀)放純洋紅底,不含頭與腳
- 遮罩:白 = 可重畫(鰲牙下半段 + 倒鉤會長出來的外側往上區域);黑 = 不可改(鰲牙上半段根部,與頭的接縫保持原樣)
- 形狀示意:原圖上畫倒鉤方向的紅線(只示意,不要畫進去)
- record_dir/m4_fang.json:裁切與縮放(貼回用)
"""
import sys, os, json
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import PIVOT

L, src_p, B, REC = sys.argv[1:5]
os.makedirs(REC, exist_ok=True)
src = cv2.imread(src_p, -1); H, W = src.shape[:2]
man = {p['id']: p for p in json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8'))['parts']}
MAG = np.array([255, 0, 255], np.float32)


def full(pid):
    p = man[pid]; im = cv2.imread(os.path.join(L, p['file']), -1)
    c = np.zeros((H, W, 4), np.uint8); x, y = p['offset']; h, w = im.shape[:2]; c[y:y + h, x:x + w] = im
    return c


ell = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
fangs = {k: full(k) for k in ('fang_L', 'fang_R')}
# 倒鉤區:沿使用者的 A 形狀(尖端 → 往外 → 往上)
HOOK = {'fang_L': [(250, 900), (203, 1054), (165, 980), (135, 880), (125, 845)],
        'fang_R': [(545, 930), (593, 1085), (628, 1000), (650, 900), (660, 860)]}
mask = np.zeros((H, W), np.uint8); keep = np.zeros((H, W), bool); sketch = np.zeros((H, W), np.uint8)
for k, c in fangs.items():
    a = (c[:, :, 3] > 0).astype(np.uint8)
    yy, xx = np.mgrid[:H, :W]
    d = np.hypot(xx - PIVOT[k][0], yy - PIVOT[k][1])
    L_ = d[a > 0].max()
    keep |= (a > 0) & (d < 0.45 * L_)                       # 上半段根部不改
    mask |= (cv2.dilate(a, ell(22)) > 0).astype(np.uint8)
    hk = np.zeros((H, W), np.uint8); cv2.polylines(hk, [np.array(HOOK[k], np.int32)], False, 1, 70)
    mask |= hk
    cv2.polylines(sketch, [np.array(HOOK[k], np.int32)], False, 1, 12, cv2.LINE_AA)
mask = (mask > 0) & ~(cv2.dilate(keep.astype(np.uint8), ell(2)) > 0)
yy, xx = np.mgrid[:H, :W]
mask &= ~(np.hypot(xx - PIVOT['fang_L'][0], yy - PIVOT['fang_L'][1]) < 0.45 * 368 + 4)
mask &= ~(np.hypot(xx - PIVOT['fang_R'][0], yy - PIVOT['fang_R'][1]) < 0.45 * 400 + 4)

comb = np.zeros((H, W, 4), np.float32)
for c in fangs.values():
    c = c.astype(np.float32) / 255; a = c[:, :, 3:]
    comb[:, :, :3] = c[:, :, :3] * a + comb[:, :, :3] * (1 - a); comb[:, :, 3:] = a + comb[:, :, 3:] * (1 - a)
on = (comb[:, :, :3] * 255 * comb[:, :, 3:] + MAG * (1 - comb[:, :, 3:])).astype(np.uint8)
x0, y0, x1, y1 = 90, 660, 720, 1111
cw, ch = x1 - x0, y1 - y0
tw, th = 1536, 1024
s = min(tw / cw, th / ch); ox, oy = (tw - cw * s) / 2, (th - ch * s) / 2
M = np.array([[s, 0, ox - x0 * s], [0, s, oy - y0 * s]], np.float32)
warp = lambda im, fl=cv2.INTER_CUBIC, bv=(255, 0, 255): cv2.warpAffine(im, M, (tw, th), flags=fl, borderValue=bv)
inp = warp(on)
mk = np.where(warp(mask.astype(np.uint8) * 255, cv2.INTER_LINEAR, 0) > 127, 255, 0).astype(np.uint8)
ctx_src = (src[:, :, :3].astype(np.float32) * (src[:, :, 3:] / 255) + MAG * (1 - src[:, :, 3:] / 255)).astype(np.uint8)
ctx = warp(ctx_src)
sk = ctx_src.copy(); sk[sketch > 0] = (40, 40, 230)
sk = warp(sk)
prev = inp.copy(); prev[mk > 0] = (0.5 * prev[mk > 0] + 0.5 * np.array([255, 255, 0])).astype(np.uint8)
for suffix, img in (('input', inp), ('mask', mk), ('context', ctx), ('sketch', sk), ('preview', prev)):
    cv2.imwrite(os.path.join(B, 'ref', f'm4_fang_{suffix}.png'), img)
    cv2.imwrite(os.path.join(REC, f'm4_fang_{suffix}.png'), img)
json.dump({'task': 'fang', 'crop': [x0, y0, x1, y1], 'size': [tw, th], 'M': M.tolist(), 'keep_ratio': 0.45}, open(os.path.join(REC, 'm4_fang.json'), 'w'), indent=1)
np.save(os.path.join(REC, 'm4_fang_mask_full.npy'), mask)
np.save(os.path.join(REC, 'm4_fang_keep_full.npy'), keep)
print('scale %.2f' % s, 'mask px', int(mask.sum()), 'keep px', int(keep.sum()))
