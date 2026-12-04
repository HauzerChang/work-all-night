"""S4 chunk352:前件漏切認領(GrabCut)。SAM 切件太緊 → 末梢(指尖)留在後層/rest,前件一動就成「幽靈指尖」(AC10t marker 只抓複本、抓不到)。
python tools/mesh_gen/s4_grabcut_claim.py --layers IN --out OUT --front hand_right --src assets/jiuwei_yanlian_char_crop.png [--pad 14 --far 14 --iters 8] [--mask-png M] [--dry]
方法:原圖 ROI = 前件 bbox 外擴 pad;種子:前件 α≥128 內縮 1px = FGD、α 邊 = PR_FGD、距前件 >far = BGD、其餘 PR_BGD;
GrabCut 後 FG∖前件 且與前件相連者 = 認領像素 → 前件 RGB=原圖、α=255(bbox 自動擴張)。
後層(rest/tails)對應像素不動:它們在 setup 變成被前件蓋住 → 交給曝光圖 + zone gate + s4_patch_fill 補背景。
far 10/14/18 → 101/101/121 px(chunk352 hand_right;穩定)。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True); ap.add_argument('--front', required=True)
ap.add_argument('--src', required=True); ap.add_argument('--pad', type=int, default=14); ap.add_argument('--far', type=int, default=14); ap.add_argument('--iters', type=int, default=8)
ap.add_argument('--mask-png'); ap.add_argument('--dry', action='store_true'); a = ap.parse_args(); H, W = 898, 460
if not a.dry and os.path.abspath(a.layers) != os.path.abspath(a.out): shutil.copytree(a.layers, a.out, dirs_exist_ok=True)
LD = a.layers if a.dry else a.out; M = json.load(open(LD + '/manifest.json')); P = next(p for p in M['parts'] if p['id'] == a.front)
im = cv2.imread(LD + '/' + P['file'], -1); x, y = P['offset']; h, w = im.shape[:2]; F = np.zeros((H, W, 4), np.uint8); F[y:y + h, x:x + w] = im
src = cv2.imread(a.src)[:, :, :3]; hm = F[:, :, 3] >= 128; hu = hm.astype(np.uint8)
ys, xs = np.nonzero(hm); x0, y0 = max(0, xs.min() - a.pad), max(0, ys.min() - a.pad); x1, y1 = min(W, xs.max() + 1 + a.pad), min(H, ys.max() + 1 + a.pad)
dist = cv2.distanceTransform(1 - hu, cv2.DIST_L2, 5); er = cv2.erode(hu, np.ones((3, 3), np.uint8)) > 0
mk = np.full((H, W), cv2.GC_PR_BGD, np.uint8); mk[dist > a.far] = cv2.GC_BGD; mk[hm & ~er] = cv2.GC_PR_FGD; mk[er] = cv2.GC_FGD
sub = mk[y0:y1, x0:x1].copy(); bgm = np.zeros((1, 65)); fgm = np.zeros((1, 65))
cv2.grabCut(np.ascontiguousarray(src[y0:y1, x0:x1]), sub, None, bgm, fgm, a.iters, cv2.GC_INIT_WITH_MASK)
fg = np.zeros((H, W), bool); fg[y0:y1, x0:x1] = (sub == cv2.GC_FGD) | (sub == cv2.GC_PR_FGD)
n, lab = cv2.connectedComponents(fg.astype(np.uint8)); keep = np.isin(lab, np.unique(lab[hm & fg])) & (lab > 0); add = fg & ~hm & keep
rep = {'front': a.front, 'claimed_px': int(add.sum()), 'roi': [int(x0), int(y0), int(x1), int(y1)]}
if not a.dry and add.any():
    F[add, :3] = src[add]; F[add, 3] = 255; ys, xs = np.nonzero(F[:, :, 3]); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    P['offset'] = [int(bx0), int(by0)]; P['size'] = [int(bx1 - bx0), int(by1 - by0)]; cv2.imwrite(LD + '/' + P['file'], F[by0:by1, bx0:bx1])
    json.dump(M, open(LD + '/manifest.json', 'w'), indent=1)
if a.mask_png: cv2.imwrite(a.mask_png, add.astype(np.uint8) * 255)
print(json.dumps(rep))
