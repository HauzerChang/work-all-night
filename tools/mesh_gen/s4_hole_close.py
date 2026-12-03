"""S4 chunk344:封閉 α 孔補實(只動 setup 被前件 α≥128 蓋住的像素 → setup 外觀不變,AC3b 安全)。
python tools/mesh_gen/s4_hole_close.py <layers_in> <layers_out> [--slot tails_mass] [--amax 2000] [--hfrac 0.9] [--thin K] [--feather]
孔 = 圖層 α<128 連通塊(4-連通)不碰圖層 bbox 邊、面積 ≤ amax、≥ hfrac 比例被前件蓋住。
--thin K:另把「α<128 且 close_K(α≥128) 內」的細縫(開口型裂縫,不封閉)也補(同樣只限被蓋住像素)。
RGB:先以周圍 α≥128 像素 TELEA 初值(只看不透明鄰居,避免把透明黑當來源 = AC7 教訓),α→255。
輸出 layers_out(其他檔原樣複製)+ hole_close_report.json。補色之後可再跑 s4_patch_fill.py 做紋理。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--slot', default='tails_mass')
ap.add_argument('--amax', type=int, default=2000); ap.add_argument('--hfrac', type=float, default=0.9); ap.add_argument('--thin', type=int, default=0)
a = ap.parse_args(); W0, H0 = 460, 898
if os.path.abspath(a.src) != os.path.abspath(a.dst):
    shutil.rmtree(a.dst, ignore_errors=True); shutil.copytree(a.src, a.dst)
m = json.load(open(os.path.join(a.src, 'manifest.json'))); full = {}
for p in m['parts']:
    im = cv2.imread(os.path.join(a.src, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0), np.uint8); c[y:y + h, x:x + w] = im[:, :, 3]; full[p['id']] = c >= 128
P = next(p for p in m['parts'] if p['id'] == a.slot); ox, oy = P['offset']
im = cv2.imread(os.path.join(a.src, P['file']), -1); h, w = im.shape[:2]
front = np.zeros((h, w), bool)
for q in m['parts']:
    if q['z'] < P['z']: front |= full[q['id']][oy:oy + h, ox:ox + w]
al = im[:, :, 3]; lo = (al < 128).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(lo, connectivity=4)
border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
tgt = np.zeros((h, w), bool); nh = 0
for k in range(1, n):
    if k in border or st[k, 4] > a.amax: continue
    mk = lab == k
    if front[mk].mean() >= a.hfrac: tgt |= mk & front; nh += 1
nthin = 0
if a.thin:
    kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.thin, a.thin))
    cl = cv2.morphologyEx((al >= 128).astype(np.uint8), cv2.MORPH_CLOSE, kk) > 0
    th = cl & (al < 128) & front & ~tgt; nthin = int(th.sum()); tgt |= th
src = (al >= 128) & ~tgt
bgr = im[:, :, :3].copy(); bgr[~src] = 0
mask = (~src).astype(np.uint8) * 255
fill = cv2.inpaint(bgr, mask, 3, cv2.INPAINT_TELEA)
out = im.copy(); out[tgt, :3] = fill[tgt]; out[tgt, 3] = 255
cv2.imwrite(os.path.join(a.dst, P['file']), out)
r = dict(slot=a.slot, holes=nh, px=int(tgt.sum()), thin_px=nthin, amax=a.amax, hfrac=a.hfrac, thin=a.thin)
json.dump(r, open(os.path.join(a.dst, 'hole_close_report.json'), 'w')); print(json.dumps(r))
np.save(os.path.join(a.dst, 'hole_close_mask.npy'), tgt)
