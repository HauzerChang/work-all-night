# 目視:原圖 | v79 | 候選(f12 Arm_Sway/Tail_Swish)各點 40px 放大 5x;python crops.py <cand_root> <out.png> x,y ...
import sys, cv2, numpy as np
C, O = sys.argv[1:3]; pts = [tuple(map(int, p.split(','))) for p in sys.argv[3:]]
orig = cv2.imread('assets/jiuwei_yanlian_char_crop.png', -1)
def flat(im):
    im = im.astype(float); a = im[..., 3:] / 255 if im.shape[2] == 4 else np.ones(im.shape[:2] + (1,)); bg = np.full_like(im[..., :3], 255); bg[((np.indices(im.shape[:2]).sum(0) // 8) % 2) == 1] = 200
    return (im[..., :3] * a + bg * (1 - a)).astype(np.uint8)
rows = []
for x, y in pts:
    r = 20; cells = []
    for im in [orig] + [cv2.imread(f'{R}/{an}/fr/f12.png', -1) for an in ['Arm_Sway', 'Tail_Swish'] for R in ['/tmp/q79/v79', C]]:
        c = flat(im)[max(0, y - r):y + r, max(0, x - r):x + r]; c = cv2.resize(c, (200, 200), interpolation=cv2.INTER_NEAREST)
        cells.append(cv2.copyMakeBorder(c, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(0, 0, 255)))
    row = np.hstack(cells); cv2.putText(row, f'{x},{y}', (4, 16), 0, .5, (0, 0, 255), 1); rows.append(row)
cv2.imwrite(O, np.vstack(rows)); print(O)
