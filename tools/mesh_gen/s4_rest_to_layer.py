"""S4 chunk362:rest(未入 SAM 層的剩餘像素 = rest_fg)中屬某層材料的「框裁遺留塊」搬進該層,rest 原處 Telea 重補(防擺開露雙份)。
census(--nat 校準後)抓到 sash_train|rest_tails_r x=243 直切:sash 右側一小片薰衣草布(x 232–247, y 664–686)落在 rest_tails_r,
sash 本體還伸出 2px 細條(x 242–243)→ 兩側直線硬切,sash 擺動時布片被切開(slip 7.7)。
python tools/mesh_gen/s4_rest_to_layer.py --layers IN --rest REST.png --out-layers OUT --out-rest R2.png --to sash_train --roi x0,y0,x1,y1
    [--minL 15] [--src assets/jiuwei_yanlian_char_crop.png] [--inpaint 5] [--grow 0] [--report J]
方法:ROI 內 rest α>0 且 to 件 α<128、原圖 Lab L(0–100)≥ --minL(非暗靴/暗影)、與 to 件 8 連通的像素 → to 件 RGB=原圖 α=255;
rest 該處 RGB 以 Telea(半徑 --inpaint)用 rest 其餘像素(排除搬走像素)重補、α 保持(rest 不開洞)。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--rest', required=True)
ap.add_argument('--out-layers', required=True); ap.add_argument('--out-rest', required=True); ap.add_argument('--to', required=True)
ap.add_argument('--roi', required=True); ap.add_argument('--minL', type=float, default=15); ap.add_argument('--maxL', type=float, default=101)
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--inpaint', type=int, default=5)
ap.add_argument('--grow', type=int, default=0); ap.add_argument('--report'); a = ap.parse_args(); H, W = 898, 460
if os.path.abspath(a.layers) != os.path.abspath(a.out_layers): shutil.copytree(a.layers, a.out_layers, dirs_exist_ok=True)
M = json.load(open(a.out_layers + '/manifest.json')); P = next(p for p in M['parts'] if p['id'] == a.to)
im = cv2.imread(a.out_layers + '/' + P['file'], -1); ox, oy = P['offset']; h, w = im.shape[:2]
F = np.zeros((H, W, 4), np.uint8); F[oy:oy + h, ox:ox + w] = im; tm = F[..., 3] >= 128
R = cv2.imread(a.rest, -1); src = cv2.imread(a.src)[:, :, :3]
L = cv2.cvtColor(src, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * 100 / 255
x0, y0, x1, y1 = map(int, a.roi.split(',')); roi = np.zeros((H, W), bool); roi[y0:y1, x0:x1] = True
cand = roi & (R[..., 3] > 0) & ~tm & (L >= a.minL) & (L < a.maxL)
n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=8)
touch = cv2.dilate(tm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
keep = np.zeros((H, W), bool)
for j in range(1, n):
    m = lab == j
    if (m & touch).any(): keep |= m
if a.grow > 0: keep = (cv2.dilate(keep.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0) & roi & (R[..., 3] > 0) & ~tm
F[keep, :3] = src[keep]; F[keep, 3] = 255
ys, xs = np.nonzero(F[..., 3]); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
cv2.imwrite(a.out_layers + '/' + P['file'], F[by0:by1, bx0:bx1]); P['offset'] = [int(bx0), int(by0)]; P['size'] = [int(bx1 - bx0), int(by1 - by0)]
json.dump(M, open(a.out_layers + '/manifest.json', 'w'), ensure_ascii=False, indent=1)
R2 = R.copy()
if a.inpaint > 0 and keep.any():
    # 已知 = rest 其餘不透明像素;未知 = 搬走處 + rest 透明處(避免把透明黑當色)
    unk = (keep | (R[..., 3] == 0)).astype(np.uint8) * 255
    fill = cv2.inpaint(np.ascontiguousarray(R[..., :3]), unk, a.inpaint, cv2.INPAINT_TELEA); R2[keep, :3] = fill[keep]
cv2.imwrite(a.out_rest, R2)
rep = {'to': a.to, 'roi': [x0, y0, x1, y1], 'moved_px': int(keep.sum()), 'minL': a.minL, 'inpaint': a.inpaint,
       'rest_rgb_change_mean': round(float(np.abs(R2[keep, :3].astype(int) - R[keep, :3]).mean()) if keep.any() else 0, 2)}
print(json.dumps(rep))
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
