"""S4 chunk344:無主像素認領(orphan claim)。原圖有內容、但所有圖層 α<128 的像素(切件漏掉 → 渲染透底暗點)
若其連通塊被目標件包圍(環 ≥ border 為目標件 α≥128,且 ≥ vis_min 為 setup 可見目標件 —— chunk344 r4)→ 併入目標件:RGB = 原圖、α = 255。
python tools/mesh_gen/s4_orphan_claim.py <layers_in> <layers_out> --src assets/jiuwei_yanlian_char_crop.png [--slot tails_mass] [--amax 600] [--border 0.7] [--bgd 30] [--vis_min 0.25]
背景判定:原圖與畫布四角背景中位色距離 < bgd 且局部 Laplacian 低 → 背景(不認領)。
只動目標件 bbox 內像素;setup 外觀變更 = 這些像素從透底變回原圖(AC1 應改善)。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('srcdir'); ap.add_argument('dst'); ap.add_argument('--src', required=True)
ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--amax', type=int, default=600); ap.add_argument('--border', type=float, default=0.7)
ap.add_argument('--bgd', type=float, default=30); ap.add_argument('--vis_min', type=float, default=0.25); ap.add_argument('--dry', action='store_true')
a = ap.parse_args(); W0, H0 = 460, 898
if not a.dry and os.path.abspath(a.srcdir) != os.path.abspath(a.dst):
    shutil.rmtree(a.dst, ignore_errors=True); shutil.copytree(a.srcdir, a.dst)
m = json.load(open(os.path.join(a.srcdir, 'manifest.json'))); U = np.zeros((H0, W0), np.uint8); full = {}
for p in m['parts']:
    im = cv2.imread(os.path.join(a.srcdir, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0), np.uint8); c[y:y + h, x:x + w] = im[:, :, 3]; full[p['id']] = c; U = np.maximum(U, c)
S = cv2.imread(a.src)[:, :, :3]
corners = np.vstack([S[:20, :20].reshape(-1, 3), S[:20, -20:].reshape(-1, 3), S[-20:, :20].reshape(-1, 3), S[-20:, -20:].reshape(-1, 3)]).astype(float)
bg = np.median(corners, 0); dist = np.sqrt(((S.astype(float) - bg) ** 2).sum(-1))
g = cv2.cvtColor(S, cv2.COLOR_BGR2GRAY).astype(float); lap = cv2.GaussianBlur(np.abs(cv2.Laplacian(g, cv2.CV_64F)), (5, 5), 0)
content = (dist >= a.bgd) | (lap > np.percentile(lap[dist < a.bgd], 95) if (dist < a.bgd).any() else False)
P = next(p for p in m['parts'] if p['id'] == a.slot); ox, oy = P['offset']
im = cv2.imread(os.path.join(a.srcdir, P['file']), -1); h, w = im.shape[:2]; sl = np.s_[oy:oy + h, ox:ox + w]
orph = (U[sl] < 128); front = np.zeros((h, w), bool)
for q in m['parts']:
    if q['z'] < P['z']: front |= full[q['id']][sl] >= 128
tgt_al = full[a.slot][sl] >= 128; tgt_vis = tgt_al & ~front  # chunk344 r4:環另須 ≥ vis_min 為 setup 可見目標件(排除關節處洞,例:腿/靴口縫)
n, lab, st, _ = cv2.connectedComponentsWithStats(orph.astype(np.uint8), connectivity=4)
border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
claim = np.zeros((h, w), bool); nc = 0; k3 = np.ones((3, 3), np.uint8)
for k in range(1, n):
    if k in border or st[k, 4] > a.amax: continue
    mk = lab == k; ring = (cv2.dilate(mk.astype(np.uint8), k3) > 0) & ~mk
    if ring.sum() == 0 or tgt_al[ring].mean() < a.border or tgt_vis[ring].mean() < a.vis_min: continue
    if content[sl][mk].mean() < 0.5: continue
    claim |= mk; nc += 1
out = im.copy(); out[claim, :3] = S[sl][claim]; out[claim, 3] = 255
r = dict(slot=a.slot, components=nc, px=int(claim.sum()), orphan_px_in_bbox=int((orph & content[sl]).sum()), bg=bg.round(1).tolist())
print(json.dumps(r))
if not a.dry:
    cv2.imwrite(os.path.join(a.dst, P['file']), out); json.dump(r, open(os.path.join(a.dst, 'orphan_claim_report.json'), 'w'))
    np.save(os.path.join(a.dst, 'orphan_claim_mask.npy'), claim)
