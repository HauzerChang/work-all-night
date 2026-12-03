# 某幀某區域:合成圖 + 最上層 slot 色標(找瑕疵是哪一層畫的)
# python scripts/slotmap.py <frames_dir> <frame> <x0> <y0> <x1> <y1> <out.png>   (畫面像素座標)
import sys, cv2, numpy as np
d, i = sys.argv[1], int(sys.argv[2]); x0, y0, x1, y1 = map(int, sys.argv[3:7]); out = sys.argv[7]
order = ['under', 'L1', 'R1', 'L2', 'R2', 'L3', 'R3', 'shell', 'jade_glow', 'shine_clip', 'shine', 'head', 'eye_glow_L', 'eye_glow_R', 'fang_L', 'fang_R']
cols = {'under': (40, 40, 40), 'L1': (0, 0, 255), 'R1': (0, 140, 255), 'L2': (0, 255, 0), 'R2': (255, 0, 255), 'L3': (255, 255, 0),
        'R3': (255, 0, 0), 'shell': (210, 210, 210), 'head': (128, 0, 128), 'fang_L': (0, 255, 255), 'fang_R': (0, 90, 160)}
f = cv2.imread(f'{d}/f{i:02d}.png', -1).astype(np.float32); a = f[:, :, 3:] / 255
o = (f[:, :, :3] * a + np.array([122, 120, 96]) * (1 - a)).astype(np.uint8)
top = np.full(o.shape[:2], '', object)
for nm in order:
    q = cv2.imread(f'{d}/slots/f{i:02d}_{nm}.png', -1)
    if q is not None: top[q[:, :, 3] > 128] = nm
lab = np.full_like(o, 255)
for nm, c in cols.items(): lab[top == nm] = c
c1, c2 = o[y0:y1, x0:x1], lab[y0:y1, x0:x1]
cv2.imwrite(out, np.hstack([c1, np.zeros((c1.shape[0], 4, 3), np.uint8), c2]))
