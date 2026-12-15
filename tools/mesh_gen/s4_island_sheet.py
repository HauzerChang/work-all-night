#!/usr/bin/env python3
"""chunk416:s4_island_scan dyn 結果的目視表 —— 每島取曝光最多的幀,左 = 合成原樣、右 = 島曝光足跡描綠(×4)。
python s4_island_sheet.py <dyn.json> <base_q> <tag_q> <out.png> [--top 16] [--keys part:k,...]"""
import argparse, json, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('dyn'); ap.add_argument('bq'); ap.add_argument('tq'); ap.add_argument('out'); ap.add_argument('--top', type=int, default=16); ap.add_argument('--keys', default='')
ap.add_argument('--cand-q', help='候選版 q:加第三欄(同幀)'); a = ap.parse_args()
R = [r for r in json.load(open(a.dyn)) if r.get('best')]
if a.keys: ks = [tuple(k.split(':')) for k in a.keys.split(',')]; R = [r for r in R if (r['part'], str(r['k'])) in ks]
R = sorted(R, key=lambda r: -r['score'])[:a.top]; tiles = []
def rgb(im): al = im[..., 3:] / 255.; return (im[..., :3] * al + np.array([17, 6, 5]) * (1 - al)).astype(np.uint8)
for r in R:
    _, A, f, e, cy, cx = r['best']; P = r['part']
    b = cv2.imread(f'{a.bq}/{A}/fr/{f}.png', -1); sb = cv2.imread(f'{a.bq}/{A}/fr/slots/{f}_{P}.png', -1); st = cv2.imread(f'{a.tq}/{A}/fr/slots/{f}_{P}.png', -1)
    m = ((np.abs(st.astype(int) - sb.astype(int))[..., :3].max(-1) > 6) & (st[..., 3] >= 128)).astype(np.uint8)
    def crop(x): p = np.pad(x, ((30, 30), (30, 30)) + ((0, 0),) * (x.ndim - 2)); return cv2.resize(p[cy:cy + 60, cx:cx + 60], (240, 240), interpolation=cv2.INTER_NEAREST)
    c1 = crop(rgb(b)); c2 = c1.copy(); cnt, _ = cv2.findContours(crop(m), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(c2, cnt, -1, (0, 255, 0), 1)
    row = [c1, c2]
    if a.cand_q: row.append(crop(rgb(cv2.imread(f'{a.cand_q}/{A}/fr/{f}.png', -1))))
    t = np.hstack(row); t = np.vstack([np.zeros((18, t.shape[1], 3), np.uint8), t])
    cv2.putText(t, f"{P}#{r['k']} {A[:4]}{f} dE{e} sc{r['score']} cov{r['cov']} flo{r['flo']}", (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1); tiles.append(t)
if len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(a.out, np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)])); print('wrote', a.out, len(R))
