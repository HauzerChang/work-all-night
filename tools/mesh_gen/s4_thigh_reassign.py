"""S4:交疊雙腿 — 修正大腿切件歸屬。
問題(chunk339 目視):leg_right(後大腿)的 SAM 切件吃進前大腿右半(x≈236–280),前大腿被分在兩個圖層;
兩腿反向擺動時前大腿中間出現垂直裂線(不透光,AC3s 量不到)。
作法:原圖亮度逐列找兩腿之間的暗摺線 x_c(y)(255–300 內,由亮轉暗 <80 的第一點,平滑);
leg_right 在摺線左側的像素 → 複製進 leg_left(前大腿完整);leg_right 原樣保留(被前大腿蓋住,當墊底)。
python tools/mesh_gen/s4_thigh_reassign.py → 覆寫 rig_v2/layers/14_leg_left.png + manifest;報表 thigh_reassign_report.json
"""
import cv2, numpy as np, json
L = 'tools/mesh_gen/s4_data/chunk60/rig_v2/layers/'; m = json.load(open(L + 'manifest.json')); H, W = 898, 460
src = cv2.imread('assets/jiuwei_yanlian_char_crop.png'); g = cv2.GaussianBlur(cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(float), (5, 5), 0)
def full(pid):
    p = next(q for q in m['parts'] if q['id'] == pid); im = cv2.imread(L + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H, W, 4), np.uint8); c[y:y + h, x:x + w] = im; return p, c
pl, LL = full('leg_left'); pr, LR = full('leg_right')
Y0, Y1 = 490, 556; xc = {}
for y in range(Y0, Y1):
    row = g[y]; bright = [x for x in range(240, 300) if row[x] > 110]
    if not bright: continue
    x0 = max(bright)
    xs = [x for x in range(x0, 305) if row[x] < 80]
    if xs: xc[y] = xs[0]
ys = np.array(sorted(xc)); v = np.array([xc[y] for y in ys], float)
v = np.convolve(np.pad(v, 4, mode='edge'), np.ones(9) / 9, mode='valid')
mv = np.zeros((H, W), bool)
for y, x in zip(ys, v):
    xx = np.arange(W); mv[y] = (xx < x) & (LR[y, :, 3] >= 128) & (LL[y, :, 3] < 128)
out = LL.copy(); out[mv] = LR[mv]
yy, xx = np.where(out[:, :, 3] > 0); x0, y0, x1, y1 = xx.min(), yy.min(), xx.max() + 1, yy.max() + 1
cv2.imwrite(L + pl['file'], out[y0:y1, x0:x1]); pl['offset'] = [int(x0), int(y0)]; pl['size'] = [int(x1 - x0), int(y1 - y0)]
pl['notes'] = pl.get('notes', '') + ' [s4_thigh_reassign: 收回被 leg_right 切走的前大腿右半]'
json.dump(m, open(L + 'manifest.json', 'w'), ensure_ascii=False, indent=1)
rep = {'rows': int(len(ys)), 'crease_x_range': [int(v.min()), int(v.max())], 'moved_px': int(mv.sum())}
json.dump(rep, open(L + 'thigh_reassign_report.json', 'w'), indent=1); print(rep)
