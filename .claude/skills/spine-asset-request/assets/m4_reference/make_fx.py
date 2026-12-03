"""M4 特效層(程式產生,不需生圖)。
python scripts/make_fx.py <layers_dir> <out_dir>
- jade_glow:背甲青玉紋的色相遮罩 → 模糊加亮(加法混合用,靜止時 alpha 0)
- eye_glow:紅眼放射光暈 220x220
- shine:掃光帶 150x1500(垂直,建骨時斜放)
輸出 PNG + fx_manifest.json(offset 為原圖座標;eye/shine 無固定位置)
"""
import sys, os, json
import cv2, numpy as np

L, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
man = json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8'))
P = {p['id']: p for p in man['parts']}
res = {}

# --- jade_glow ---
sh = cv2.imread(os.path.join(L, P['shell']['file']), cv2.IMREAD_UNCHANGED)
hsv = cv2.cvtColor(sh[:, :, :3], cv2.COLOR_BGR2HSV)
h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
teal = (h >= 78) & (h <= 98) & (s > 80) & (v > 50) & (sh[:, :, 3] > 200)
teal = cv2.morphologyEx(teal.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
core = cv2.GaussianBlur(teal.astype(np.float32), (0, 0), 2.0)
halo = cv2.GaussianBlur(teal.astype(np.float32), (0, 0), 9.0)
a = np.clip(core * 0.85 + halo * 0.55, 0, 1)
# 亮部更亮:玉紋原本的明暗保留一點,做出流光感
lum = np.clip(v / 255.0, 0, 1)
col = np.zeros(sh.shape[:2] + (3,), np.float32)
col[:] = (210, 255, 140)  # BGR:偏白的青綠
col = col * (0.65 + 0.35 * cv2.GaussianBlur(lum.astype(np.float32), (0, 0), 3))[..., None]
jade = np.dstack([np.clip(col, 0, 255).astype(np.uint8), (a * 255).astype(np.uint8)])
ys, xs = np.nonzero(jade[:, :, 3] > 2)
x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
cv2.imwrite(os.path.join(out, 'jade_glow.png'), jade[y0:y1, x0:x1])
ox, oy = P['shell']['offset']
res['jade_glow'] = {'file': 'jade_glow.png', 'offset': [int(ox + x0), int(oy + y0)], 'size': [int(x1 - x0), int(y1 - y0)], 'teal_px': int(teal.sum())}

# --- eye_glow ---
N = 220
yy, xx = np.mgrid[:N, :N]
r = np.hypot(xx - N / 2 + 0.5, yy - N / 2 + 0.5) / (N / 2)
a = np.clip(np.exp(-(r / 0.42) ** 2) * 1.0 + np.exp(-(r / 0.85) ** 2) * 0.35, 0, 1) * (r < 1)
hot = np.exp(-(r / 0.25) ** 2)
col = np.zeros((N, N, 3), np.float32)
col[:] = (40, 60, 255)                     # 紅
col = col * (1 - hot[..., None]) + np.array([170, 215, 255]) * hot[..., None]  # 中心偏白橘
eye = np.dstack([np.clip(col, 0, 255).astype(np.uint8), (a * 255).astype(np.uint8)])
cv2.imwrite(os.path.join(out, 'eye_glow.png'), eye)
res['eye_glow'] = {'file': 'eye_glow.png', 'size': [N, N]}

# --- shine band ---
BW, BH = 150, 1500
xx = np.arange(BW) - BW / 2 + 0.5
prof = np.exp(-(xx / 30.0) ** 2) * 0.8 + np.exp(-(xx / 9.0) ** 2) * 0.2
yy = np.arange(BH)
vfall = np.clip(np.minimum(yy, BH - 1 - yy) / 120.0, 0, 1)
a = np.clip(prof[None, :] * vfall[:, None], 0, 1)
band = np.zeros((BH, BW, 4), np.uint8)
band[:, :, :3] = (235, 248, 255)
band[:, :, 3] = (a * 255).astype(np.uint8)
cv2.imwrite(os.path.join(out, 'shine.png'), band)
res['shine'] = {'file': 'shine.png', 'size': [BW, BH]}

# 預覽
pv = np.full((sh.shape[0], sh.shape[1], 3), 30, np.uint8)
al = sh[:, :, 3:] / 255.0
pv = (sh[:, :, :3] * al + pv * (1 - al)).astype(np.float32)
ja = np.zeros(sh.shape[:2], np.float32); ja[y0:y1, x0:x1] = jade[y0:y1, x0:x1, 3] / 255.0
jc = np.zeros(sh.shape[:2] + (3,), np.float32); jc[y0:y1, x0:x1] = jade[y0:y1, x0:x1, :3]
pv = np.clip(pv + jc * ja[..., None] * 0.8, 0, 255).astype(np.uint8)
cv2.imwrite(os.path.join(out, 'preview_jade.png'), cv2.resize(pv, (pv.shape[1] // 2, pv.shape[0] // 2), interpolation=cv2.INTER_AREA))
json.dump(res, open(os.path.join(out, 'fx_manifest.json'), 'w'), indent=1)
print(json.dumps(res))
