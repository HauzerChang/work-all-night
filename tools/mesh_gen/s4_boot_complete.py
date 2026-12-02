"""S4:交疊雙腿 — 用「前靴鏡像」補完被遮住的後靴(CPU,無需 GPT)。
問題:boot_right(後靴)中段被 boot_left(前靴)擋住,切件只剩靴口+小腿兩段;腿一擺就露洞(chunk339:±1.5° → AC3s 477px)。
作法:
 1) 前靴水平翻轉當模板(同款靴、交叉方向相反);
 2) 搜尋相似變換(旋轉/縮放/平移)讓模板 M 滿足:覆蓋後靴可見像素 B(recall),
    且 M 超出 B 的部分必須落在「前方件遮擋區 O」內(否則在原圖會被看見 → 不合理)。score = recall − 2·leak;
 3) 合成:B 保留原圖;M∖B 填模板紋理(亮度對齊 B 的中位數),再用 s4_seam_harmonize.poisson_hidden 銜接;
 4) 輸出覆寫 rig_v2/layers/17_boot_right.png(同 manifest id,offset/size 更新),報表 boot_complete_report.json。
python tools/mesh_gen/s4_boot_complete.py [--front boot_left --back boot_right]
"""
import json, cv2, numpy as np, argparse, os, sys, importlib.util
ap = argparse.ArgumentParser(); ap.add_argument('--front', default='boot_left'); ap.add_argument('--back', default='boot_right')
ap.add_argument('--layers', default='tools/mesh_gen/s4_data/chunk60/rig_v2/layers/'); a = ap.parse_args()
spec = importlib.util.spec_from_file_location('h', os.path.join(os.path.dirname(__file__), 's4_seam_harmonize.py'))
src = open(spec.origin).read(); ns = {}; exec(src[:src.index('ap = argparse')], ns); poisson_hidden = ns['poisson_hidden']
L = a.layers; m = json.load(open(L + 'manifest.json')); H, W = 898, 460
def full(pid):
    p = next(q for q in m['parts'] if q['id'] == pid); im = cv2.imread(L + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H, W, 4), np.uint8); c[y:y + h, x:x + w] = im; return p, c
pf, F = full(a.front); pb, B = full(a.back)
Ba = B[:, :, 3] >= 128
O = np.zeros((H, W), bool)
for q in m['parts']:
    if q['z'] < pb['z']: O |= full(q['id'])[1][:, :, 3] >= 128
# --- 逐列靴筒模型(v2;v1 全域相似變換擬合會把模板靴口放錯位,目視兩個靴口) ---
# 每列可見跨度 [l,r];邊緣緊鄰透明(非遮擋)= 可信邊。缺的邊用「前靴同列寬度」推回,中段可信邊線性內插。
Fa = F[:, :, 3] >= 128
rows = [y for y in range(H) if Ba[y].any() or Fa[y].any()]
y0b = min(y for y in range(H) if Ba[y].any()); y1b = max(y for y in range(H) if Ba[y].any())
def span(mask, y):
    xs = np.where(mask[y])[0]; return (xs.min(), xs.max()) if len(xs) else None
wf = {}
for y in range(y0b, y1b + 1):
    sp_ = span(Fa, y)
    if sp_: wf[y] = sp_[1] - sp_[0]
def trusted(y, side):
    sp_ = span(Ba, y)
    if not sp_: return None
    x = sp_[0] - 2 if side == 0 else sp_[1] + 2
    x = min(max(x, 0), W - 1)
    return sp_[side] if not O[y, x] else None
ys_ = np.arange(y0b, y1b + 1)
def interp_edge(side):
    pts = [(y, trusted(y, side)) for y in ys_]; pts = [(y, v) for y, v in pts if v is not None]
    if len(pts) < 2: return None
    return np.interp(ys_, [p[0] for p in pts], [p[1] for p in pts])
Rr = interp_edge(1); Ll = interp_edge(0)
wfa = np.array([wf.get(int(y), np.nan) for y in ys_]); wfa = np.where(np.isnan(wfa), np.nanmedian(wfa), wfa)
wfa = cv2.GaussianBlur(wfa.reshape(-1, 1).astype(np.float32), (1, 31), 0).ravel()
l = np.zeros(len(ys_)); r = np.zeros(len(ys_))
for i, y in enumerate(ys_):
    sp_ = span(Ba, y); tl, tr = trusted(y, 0), trusted(y, 1)
    rr = tr if tr is not None else Rr[i]; ll = tl if tl is not None else (rr - wfa[i] * 0.9)
    if tl is None and Ll is not None and tr is not None: ll = min(ll, Ll[i]) if False else ll
    if sp_: ll = min(ll, sp_[0]); rr = max(rr, sp_[1])
    l[i], r[i] = ll, rr
l = cv2.GaussianBlur(l.reshape(-1, 1).astype(np.float32), (1, 21), 0).ravel(); r = cv2.GaussianBlur(r.reshape(-1, 1).astype(np.float32), (1, 21), 0).ravel()
Sm = np.zeros((H, W), bool); tex = np.zeros((H, W, 3), np.uint8); Ma = np.zeros((H, W), bool)
for i, y in enumerate(ys_):
    x0, x1 = int(np.floor(l[i])), int(np.ceil(r[i])); Sm[y, max(x0, 0):min(x1 + 1, W)] = True
    spf = span(Fa, y)
    if not spf: continue
    for x in range(max(x0, 0), min(x1 + 1, W)):
        u = (x - l[i]) / max(1.0, r[i] - l[i]); xf = int(round(spf[1] - u * (spf[1] - spf[0])))  # 鏡像:後靴左 ↔ 前靴右
        tex[y, x] = F[y, min(max(xf, 0), W - 1), :3]
Ma = Sm
fill = Sm & ~Ba & O
leak_px = int((Sm & ~Ba & ~O).sum())
rec = 1.0; leak = leak_px / max(1, Sm.sum()); s = rec - 2 * leak; ang = sc = sy = dx = dy = 0
Mw = np.dstack([tex, (Sm * 255).astype(np.uint8)])
# 亮度對齊:模板 → B 的中位亮度
gB = np.median(cv2.cvtColor(B[:, :, :3], cv2.COLOR_BGR2GRAY)[Ba]); gM = np.median(cv2.cvtColor(Mw[:, :, :3], cv2.COLOR_BGR2GRAY)[Ma])
tex = np.clip(tex.astype(float) * (gB + 1) / (gM + 1), 0, 255).astype(np.uint8)
rgb = B[:, :, :3].copy(); rgb[fill] = tex[fill]
out = B.copy(); out[:, :, :3] = poisson_hidden(rgb, fill, Ba); out[:, :, 3] = np.where(fill, 255, B[:, :, 3])
# 形態修補:補完後本件內部小洞(<200px)填實
al = (out[:, :, 3] >= 128).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(1 - al)
for k in range(1, n):
    if st[k, 4] < 200 and st[k, 0] > 0 and st[k, 1] > 0:
        hole = lab == k
        if (hole & O).sum() == hole.sum(): out[hole, 3] = 255; out[:, :, :3] = np.where(hole[..., None], cv2.inpaint(out[:, :, :3], hole.astype(np.uint8), 3, cv2.INPAINT_TELEA), out[:, :, :3])
ys, xs = np.where(out[:, :, 3] > 0); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
cv2.imwrite(L + pb['file'], out[y0:y1, x0:x1]); pb['offset'] = [int(x0), int(y0)]; pb['size'] = [int(x1 - x0), int(y1 - y0)]
pb['notes'] = pb.get('notes', '') + ' [s4_boot_complete: 前靴鏡像補完被擋中段 + Poisson]'
json.dump(m, open(L + 'manifest.json', 'w'), ensure_ascii=False, indent=1)
rep = {'score': round(float(s), 3), 'recall': round(float(rec), 3), 'leak': round(float(leak), 3), 'angle': float(ang), 'scale': sc, 'sy': sy, 'dx': dx, 'dy': dy,
       'visible_px': int(Ba.sum()), 'filled_px': int(fill.sum()), 'discarded_leak_px': leak_px,
       'visible_changed_px': int((np.abs(out[:, :, :3].astype(int) - B[:, :, :3]).sum(2)[Ba & ~O] > 0).sum())}
json.dump(rep, open(L + 'boot_complete_report.json', 'w'), indent=1); print(json.dumps(rep))
