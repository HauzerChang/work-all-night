"""鰲牙倒鉤 bridge 產出 → 去背 → 拆成 fang_L / fang_R 圖層。
python scripts/fang_apply.py <record_dir> <gpt_out.png> <layers_in> <layers_out> <src.png> <static_out.png>
去背:輸出是純洋紅底;金屬是近中性灰,所以 a ≈ 1 - ((R+B)/2 - G)/255,再反解前景色 F = (C - (1-a)·M)/a(去洋紅邊)
根部(上半段 keep 區)直接用原圖層像素,其餘用新圖;最後另存「新版靜態圖」= 原圖 + 新鰲牙(舊鰲牙露出的地方用頭/腳圖層補)
"""
import sys, os, json, shutil
import cv2, numpy as np

REC, gpt_p, lin, lout, src_p, static_p = sys.argv[1:7]
R = json.load(open(os.path.join(REC, 'm4_fang.json')))
tw, th = R['size']; M = np.array(R['M'], np.float32)
out = cv2.imread(gpt_p, cv2.IMREAD_COLOR)
if out.shape[1::-1] != (tw, th):
    out = cv2.resize(out, (tw, th), interpolation=cv2.INTER_AREA)
inp = cv2.imread(os.path.join(REC, 'm4_fang_input.png'))
mk = cv2.imread(os.path.join(REC, 'm4_fang_mask.png'), 0) > 127
outside_change = int((np.abs(out.astype(int) - inp.astype(int)).sum(2) > 12)[~mk].sum())

# 去背(工作尺寸)
c = out.astype(np.float32)
Bc, Gc, Rc = c[:, :, 0], c[:, :, 1], c[:, :, 2]
spill = np.clip(((Rc + Bc) / 2 - Gc) / 255.0, 0, 1)
a = 1 - spill
a[a < 0.04] = 0
a = np.where(a > 0.96, 1.0, a)
F = np.zeros_like(c)
nz = a > 0
for k, mv in enumerate((255.0, 0.0, 255.0)):
    F[:, :, k][nz] = np.clip((c[:, :, k][nz] - (1 - a[nz]) * mv) / a[nz], 0, 255)
# 遮罩外的輸出 = 輸入原樣(bridge 已逐像素保留),所以整張去背即可;
# 12/03 修:原本乘上遮罩,在保留區與遮罩之間留下一圈 4px 透明縫(畫面上一條細線)
allowed = cv2.dilate((mk | ((np.abs(inp.astype(int) - [255, 0, 255]).sum(2) > 60))).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
a = a * allowed
# 小碎點清掉
cc_n, cc, st, _ = cv2.connectedComponentsWithStats((a > 0.3).astype(np.uint8))
for k in range(1, cc_n):
    if st[k, 4] < 150: a[cc == k] = 0
pm = np.dstack([F * a[..., None], a * 255])          # 預乘後縮回原尺寸
Mi = cv2.invertAffineTransform(M)
H, W = cv2.imread(src_p, -1).shape[:2]
pm_full = cv2.warpAffine(pm, Mi, (W, H), flags=cv2.INTER_AREA, borderValue=0)
a_full = np.clip(pm_full[:, :, 3] / 255, 0, 1)
rgb_full = np.where(a_full[..., None] > 1e-3, pm_full[:, :, :3] / np.maximum(a_full[..., None], 1e-3), 0)
new = np.dstack([np.clip(rgb_full, 0, 255), a_full * 255]).astype(np.float32)

man = json.load(open(os.path.join(lin, 'manifest.json'), encoding='utf-8'))
P = {p['id']: p for p in man['parts']}
keep = np.load(os.path.join(REC, 'm4_fang_keep_full.npy'))
os.makedirs(lout, exist_ok=True)
if os.path.abspath(lin) != os.path.abspath(lout):
    for f in os.listdir(lin):
        if f.endswith('.png') or f.endswith('.json'): shutil.copy(os.path.join(lin, f), os.path.join(lout, f))
rep = {'outside_mask_changed_px': outside_change}
yy, xx = np.mgrid[:H, :W]
for pid, side in (('fang_L', xx < 400), ('fang_R', xx >= 400)):
    p = P[pid]; im = cv2.imread(os.path.join(lin, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    old = np.zeros((H, W, 4), np.float32); old[y:y + h, x:x + w] = im
    k = keep & side & (old[:, :, 3] > 0)
    # keep 區外 4px 內用新舊交叉淡化,避免根部接縫
    dk = cv2.distanceTransform((~k).astype(np.uint8), cv2.DIST_L2, 3)
    wk = np.clip(1 - dk / 4.0, 0, 1) * (dk > 0) + k
    nw = new.copy(); nw[~side] = 0
    comb = old * wk[..., None] + nw * (1 - wk[..., None])
    comb[:, :, 3] = np.maximum(comb[:, :, 3], old[:, :, 3] * k)
    ys, xs = np.nonzero(comb[:, :, 3] > 2)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cv2.imwrite(os.path.join(lout, p['file']), np.clip(comb[y0:y1, x0:x1] + 0.5, 0, 255).astype(np.uint8))
    p['offset'] = [int(x0), int(y0)]; p['size'] = [int(x1 - x0), int(y1 - y0)]
    rep[pid] = {'px': int((comb[:, :, 3] > 128).sum()), 'old_px': int((old[:, :, 3] > 128).sum()), 'bbox': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(man, open(os.path.join(lout, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 新版靜態圖:原圖 → 舊鰲牙範圍換成「頭/腳/腹部圖層合成」→ 疊上新鰲牙
src = cv2.imread(src_p, -1).astype(np.float32)
FRONT_TO_BACK = ['fang_R', 'fang_L', 'head', 'shell', 'R3', 'L3', 'R2', 'L2', 'R1', 'L1', 'under']
def layer(pid, d):
    pp = {q['id']: q for q in json.load(open(os.path.join(d, 'manifest.json'), encoding='utf-8'))['parts']}[pid]
    im = cv2.imread(os.path.join(d, pp['file']), -1); o = np.zeros((H, W, 4), np.float32)
    x, y = pp['offset']; h, w = im.shape[:2]; o[y:y + h, x:x + w] = im; return o
def over(dst, s):
    s = s / 255; a_ = s[:, :, 3:]; d = dst / 255
    o = np.zeros_like(d); o[:, :, 3:] = a_ + d[:, :, 3:] * (1 - a_)
    o[:, :, :3] = (s[:, :, :3] * a_ + d[:, :, :3] * d[:, :, 3:] * (1 - a_)) / np.maximum(o[:, :, 3:], 1e-6)
    return o * 255
back = np.zeros((H, W, 4), np.float32)
for pid in reversed(FRONT_TO_BACK[2:]): back = over(back, layer(pid, lout))
oldf = np.maximum(layer('fang_L', lin)[:, :, 3], layer('fang_R', lin)[:, :, 3]) > 0
oldf = cv2.dilate(oldf.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
stat = src.copy(); stat[oldf] = back[oldf]
for pid in ('fang_L', 'fang_R'): stat = over(stat, layer(pid, lout))
cv2.imwrite(static_p, np.clip(stat + 0.5, 0, 255).astype(np.uint8))
print(json.dumps(rep, ensure_ascii=False))
