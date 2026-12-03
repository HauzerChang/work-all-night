# 關鍵幀拼圖:python scripts/sheet.py <frames_dir> <out.png> [idx...]
import sys, cv2, numpy as np, glob, os
d, out = sys.argv[1], sys.argv[2]
idx = [int(x) for x in sys.argv[3:]] or [0, 3, 6, 8, 10, 13, 16, 20, 24]
bg = np.array([70, 88, 92], np.float32)
tiles = []
for i in ['setup'] + idx:
    f = os.path.join(d, 'setup.png' if i == 'setup' else f'f{i:02d}.png')
    im = cv2.imread(f, -1).astype(np.float32); a = im[:, :, 3:] / 255
    o = (im[:, :, :3] * a + bg * (1 - a)).astype(np.uint8)
    cv2.putText(o, str(i), (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    tiles.append(cv2.resize(o, (o.shape[1] * 2 // 3, o.shape[0] * 2 // 3), interpolation=cv2.INTER_AREA))
while len(tiles) % 5: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]))
