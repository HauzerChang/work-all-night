"""預覽 GIF / 關鍵幀:python scripts/make_gifs.py <deliver_frames_dir(整格)> <dev_frames_dir(0.5倍)> <out_dir>
- win_盤面1x.gif / win_盤面2x.gif:交付檔實際渲染,141 / 282 格(前後各停 0.5s)
- win_放大檢視.gif、win_關鍵幀.png:開發版 0.5 倍渲染,裁到本體
"""
import sys, glob, os
import cv2, numpy as np
from PIL import Image

dd, dv, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
BG = np.array([122, 120, 96], np.float32)


def load(d):
    fr = [cv2.imread(f, -1) for f in sorted(glob.glob(os.path.join(d, 'f*.png')))]
    return fr, cv2.imread(os.path.join(d, 'setup.png'), -1)


fr, su = load(dd)
dt = int(round(800 / (len(fr) - 1)))
hold = int(500 / dt)
seq = [su] * hold + fr + [su] * hold


def tile(f, cell, mult):
    g = cv2.resize(f, (cell, cell), interpolation=cv2.INTER_AREA).astype(np.float32)
    t = np.zeros((cell, cell, 3), np.float32) + BG
    cv2.rectangle(t, (2 * mult, 2 * mult), (cell - 3 * mult, cell - 3 * mult), (150, 160, 130), 2 * mult)
    a = g[:, :, 3:] / 255
    return (g[:, :, :3] * a + t * (1 - a)).astype(np.uint8)


for mult, name in ((1, 'win_盤面1x.gif'), (2, 'win_盤面2x.gif')):
    ims = [Image.fromarray(cv2.cvtColor(tile(f, 141 * mult, mult), cv2.COLOR_BGR2RGB)) for f in seq]
    ims[0].save(os.path.join(out, name), save_all=True, append_images=ims[1:], duration=dt, loop=0)

fr2, su2 = load(dv)
seq2 = [su2] * hold + fr2 + [su2] * hold


def big(f):
    f = f.astype(np.float32); a = f[:, :, 3:] / 255
    o = (f[:, :, :3] * a + BG * (1 - a)).astype(np.uint8)
    return o[70:700, 70:716]


ims = [Image.fromarray(cv2.cvtColor(big(f), cv2.COLOR_BGR2RGB)) for f in seq2]
ims[0].save(os.path.join(out, 'win_放大檢視.gif'), save_all=True, append_images=ims[1:], duration=dt, loop=0)
idx = [0, 3, 6, 8, 10, 13, 16, 20, 24]
tiles = []
for i in idx:
    c = big(fr2[i]); c = cv2.resize(c, (c.shape[1] // 2, c.shape[0] // 2), interpolation=cv2.INTER_AREA)
    cv2.putText(c, f'{i * 0.8 / 24:.2f}s', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
    tiles.append(c)
tiles.append(np.zeros_like(tiles[0]) + 255)
ok, buf = cv2.imencode('.png', np.vstack([np.hstack(tiles[:5]), np.hstack(tiles[5:])]))
buf.tofile(os.path.join(out, 'win_關鍵幀.png'))
print('ok', len(seq), 'frames,', dt, 'ms')
