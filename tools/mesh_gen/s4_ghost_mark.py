"""S4 chunk346 AC10 幽靈複本閘(ghost / duplicate)— 第一步:找「底層隱藏像素 = 前件紋理的複本」並產 marker 版圖層。
python tools/mesh_gen/s4_ghost_mark.py --layers L --rest R --out-layers OL --out-rest OR [--thr 10] [--win 5] [--report J]
背景:rest_fg 的「被前件蓋住」區保留原圖像素(切件時沒挖掉)。前件不動時看不到;一旦底層件(例:rest_sleeve_r 綁 arm_r)
      相對前件位移,底層裡那份「前件的原圖」就跟著跑出來 → 畫面出現兩份(chunk346 Arm_Sway:吊牌 tag_pendant 重影)。
      AC3s/AC9r/AC5 都抓不到:不是透明縫、不是洞、紋理也「正確」(正是原圖)。
方法:對每個底層件 B(rest 與每個 manifest 圖層),front = z 比 B 小的圖層合成(α≥128 處取最上層 RGB);
      ghost = B α≥128 ∧ front α≥128 ∧ box(win) 平均 |B.rgb − front.rgb| < thr(逐像素同位置的複本)∧ 深入前件 > band px
      (≤band 的是刻意的接縫底墊帶,chunk345)。
      輸出:ghost 計數報告 + 「marker 版」圖層(ghost 像素改純洋紅 255,0,255)→ 用同一 cfg 渲染,
      數每幀可見洋紅像素 = 被看見的幽靈數(setup 必為 0 = 負對照)。見 s4_ghost_count.py。
"""
import json, os, argparse, shutil, cv2, numpy as np
ap = argparse.ArgumentParser()
ap.add_argument('--layers', required=True); ap.add_argument('--rest', required=True)
ap.add_argument('--out-layers'); ap.add_argument('--out-rest'); ap.add_argument('--thr', type=float, default=10.0)
ap.add_argument('--win', type=int, default=5); ap.add_argument('--foreign', type=float, default=0, help='>0:只留「與 B 自身可見像素局部平均色差(Lab ΔE)> foreign」的幽靈(同材質的複本 = 無害底墊)'); ap.add_argument('--fwin', type=int, default=41)
ap.add_argument('--band', type=int, default=6, help='離前件邊緣 ≤band px 的複本視為接縫底墊(chunk345 刻意),不算幽靈'); ap.add_argument('--report')
ap.add_argument('--dedup', default='', help='逗號分隔的底層件(__rest__ = rest);其幽靈(深 > band、異質)以 TELEA 補掉,來源排除「全部複本」像素(含 band),band 本身保留')
ap.add_argument('--dedup-out-layers'); ap.add_argument('--dedup-out-rest'); ap.add_argument('--dedup-radius', type=int, default=6)
ap.add_argument('--mask-out', help='npz:各件 ghost 遮罩(全畫布)')
a = ap.parse_args(); W0, H0 = 460, 898
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); parts = sorted(m['parts'], key=lambda p: p['z'])
full = {}
for p in parts:
    im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0, 4), np.uint8); c[y:y + h, x:x + w] = im; full[p['id']] = c
rest = cv2.imread(a.rest, -1)
order = [p['id'] for p in parts] + ['__rest__']; full['__rest__'] = rest
def ghost_of(k):
    idx = order.index(k); fr = np.zeros((H0, W0, 3), np.float32); fa = np.zeros((H0, W0), bool)
    for q in order[:idx][::-1]:                       # 由後往前疊,前者覆蓋
        o = full[q][:, :, 3] >= 128; fr[o] = full[q][o, :3]; fa |= o
    B = full[k]; ba = B[:, :, 3] >= 128; both = ba & fa
    d = np.abs(B[:, :, :3].astype(np.float32) - fr).mean(2); d[~both] = 255
    dm = cv2.blur(d, (a.win, a.win))
    depth = cv2.distanceTransform(fa.astype(np.uint8), cv2.DIST_L2, 5)   # 在前件覆蓋區內離邊緣距離
    copy_all = both & (dm < a.thr)
    g = copy_all & (depth > a.band)
    if a.foreign > 0 and g.any():
        lab = cv2.cvtColor(np.ascontiguousarray(B[:, :, :3]), cv2.COLOR_BGR2LAB).astype(np.float32)
        vis = (ba & ~fa).astype(np.float32); kw = (a.fwin, a.fwin)
        n = cv2.boxFilter(vis, -1, kw, normalize=False)
        mu = np.dstack([cv2.boxFilter(lab[:, :, i] * vis, -1, kw, normalize=False) for i in range(3)]) / np.maximum(n, 1)[..., None]
        de = np.linalg.norm(lab - mu, axis=2); de[n < 1] = 999     # 附近沒有 B 自身可見像素 → 無從判斷,視為異質
        g &= de > a.foreign
    COPY[k] = copy_all; return g, both
rep, masks, COPY = {}, {}, {}
for k in order[1:]:
    g, both = ghost_of(k); masks[k] = g
    rep[k] = {'hidden': int(both.sum()), 'ghost': int(g.sum()), 'frac': round(float(g.sum()) / max(1, both.sum()), 3)}
print(json.dumps({k: v for k, v in rep.items() if v['hidden']}, ensure_ascii=False))
if a.report: json.dump(rep, open(a.report, 'w'), ensure_ascii=False, indent=1)
if a.mask_out: np.savez_compressed(a.mask_out, **{k: v for k, v in masks.items()})
if a.out_layers:
    os.makedirs(a.out_layers, exist_ok=True)
    for f in os.listdir(a.layers):
        if not f.endswith('.png'): shutil.copy(os.path.join(a.layers, f), a.out_layers)
    for p in parts:
        im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
        if p['id'] in masks:
            g = masks[p['id']][y:y + h, x:x + w]; im[g] = (255, 0, 255, 255)
        cv2.imwrite(os.path.join(a.out_layers, p['file']), im)
if a.out_rest:
    r = rest.copy(); r[masks['__rest__']] = (255, 0, 255, 255); cv2.imwrite(a.out_rest, r)

# chunk346 去重:把幽靈換成「該底層件自身(非複本)」的鄰近紋理。inpaint 遮罩 = 全部複本(含 band)→ 只寫回深區(g)。
def dedup(img4, k):
    g = masks[k]
    if not g.any(): return img4, 0
    mk = (COPY[k] | g).astype(np.uint8) * 255
    out = cv2.inpaint(np.ascontiguousarray(img4[:, :, :3]), mk, a.dedup_radius, cv2.INPAINT_TELEA)
    r = img4.copy(); r[g, :3] = out[g]; return r, int(g.sum())
DD = [x for x in a.dedup.split(',') if x]
if DD:
    dr = {}
    if a.dedup_out_rest:
        r = rest
        if '__rest__' in DD: r, dr['__rest__'] = dedup(rest, '__rest__')
        cv2.imwrite(a.dedup_out_rest, r)
    if a.dedup_out_layers:
        os.makedirs(a.dedup_out_layers, exist_ok=True)
        for f in os.listdir(a.layers):
            if not f.endswith('.png'): shutil.copy(os.path.join(a.layers, f), a.dedup_out_layers)
        for p in parts:
            im = cv2.imread(os.path.join(a.layers, p['file']), -1)
            if p['id'] in DD:
                x, y = p['offset']; h, w = im.shape[:2]; c4, dr[p['id']] = dedup(full[p['id']], p['id']); im = c4[y:y + h, x:x + w]
            cv2.imwrite(os.path.join(a.dedup_out_layers, p['file']), im)
    print(json.dumps({'dedup_px': dr}))
