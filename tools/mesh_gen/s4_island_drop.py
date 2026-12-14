#!/usr/bin/env python3
"""chunk410 (i3)【負結果:勿直接用於出版 layers,先跑 s4_hole_restore.py 量動畫破洞】:烤入「異件孤島」刪除 —— 件 P 的 8 連通小島(非最大塊),setup 全被 draw-order 前件 α≥opaque 蓋住、
曝光像素大半是 foreign(色票非本件)或島色更像「底下件合成」(dU < margin·dO = 底材被切進本件)→ 是切圖時把遮擋物(或其下暗縫)整塊歸錯件;補色(TELEA 只能從島本身取色)修不動
→ 直接清 α(島 + 外擴 --aa px 內 α>0 且同樣被前件蓋住的 AA 環)。setup 合成不變(全在 α≥opaque 前件下)。
⚠️ chunk410 實測:setup 底下件 α≥250 全墊 ≠ 動畫中有墊(底下件會擺開)→ leg_left 島 = 動畫縫隙墊料(Arm_Sway 41 px·幀破洞);
   --rim 清緣 → 四動畫 2.6k–3.4k px·幀破洞(r3/r4)。只能當普查/候選列表;任何清 α 結果都要 quick 渲染後 s4_hole_restore.py 驗洞 = 0。

python tools/mesh_gen/s4_island_drop.py <layers> <census_mask_dir> <animdir> <out> [--island 400] [--min-foreign 0.5]
        [--opaque 250] [--aa 1] [--parts a,b] [--dry] [--json R]
  census_mask_dir = s4_bake_census.py --mask-dir(<pid>.npz:foreign/exposed/front/count)
  animdir = quick_ac5t.sh 的 $Q/<tag>/<Anim>(draw order + fr/slots/setup_<slot>.png)
報告每島:px、exposed、foreign 比、曝光加權、被誰蓋(occ)、**底下 draw order 件的 setup 覆蓋率 under_cov**
(刪島後擺開時露出的是底下件;under_cov < 1 的部分會露背景 = 新破洞 → 只在 under_cov ≥ --min-under 才刪)。
"""
import argparse, json, os, shutil, cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('layers'); ap.add_argument('mask_dir'); ap.add_argument('animdir'); ap.add_argument('out')
ap.add_argument('--island', type=int, default=400); ap.add_argument('--min-foreign', type=float, default=0.5)
ap.add_argument('--min-under', type=float, default=0.98); ap.add_argument('--opaque', type=int, default=250)
ap.add_argument('--margin', type=float, default=0.8, help='底材判定:island 對底下合成逐像素 ΔE 均值 dU < margin·dO(島均色 vs 本件大塊 31px 窗均色)')
ap.add_argument('--rim', type=int, default=0, help='r3:另清 foreign ∩ 距本件 α 外緣 ≤rim px ∩ 前件蓋 ∩ 底下件 α≥250(切邊殘留的遮擋物色緣;0 = 不做)')
ap.add_argument('--rim-skip', default='tails_mass', help='rim 模式略過的件(chunk410 r3:tails 緣 92px 清 α → AC5t_r crack 0.093→0.105)')
ap.add_argument('--aa', type=int, default=1); ap.add_argument('--parts'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--json')
a = ap.parse_args(); H0, W0 = 898, 460
M = json.load(open(os.path.join(a.layers, 'manifest.json')))
DO = [s['name'] for s in json.load(open(os.path.join(a.animdir, 'spine', 'jiuwei.json')))['slots']]
def setup_a(q):
    im = cv2.imread(os.path.join(a.animdir, 'fr', 'slots', f'setup_{q}.png'), -1)
    return None if im is None else im[:, :, 3]
if not a.dry:
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
rep = {'island': a.island, 'min_foreign': a.min_foreign, 'min_under': a.min_under, 'parts': {}}; tot = dict(dropped_px=0, dropped_foreign=0, dropped_fw=0)
parts = a.parts.split(',') if a.parts else [p['id'] for p in M['parts'] if p['z'] > 0]
for P in M['parts']:
    pid = P['id']
    if pid not in parts or pid not in DO: continue
    npz = os.path.join(a.mask_dir, pid + '.npz')
    if not os.path.exists(npz): continue
    Z = np.load(npz); front_m = Z['front']; foreign = Z['foreign']; exposed = Z['exposed']; cnt = Z['count']
    im = cv2.imread(os.path.join(a.layers, P['file']), -1); x, y = P['offset']; h, w = im.shape[:2]
    F = np.zeros((H0, W0, 4), np.uint8); F[y:y + h, x:x + w] = im; al = F[:, :, 3] >= 128
    i_ = DO.index(pid); fr = np.zeros((H0, W0), bool); un = np.zeros((H0, W0), bool)
    for q in DO[i_ + 1:]:
        s = setup_a(q)
        if s is not None: fr |= s >= a.opaque
    C = np.zeros((H0, W0, 3)); 
    for q in DO[:i_]:
        im2 = cv2.imread(os.path.join(a.animdir, 'fr', 'slots', f'setup_{q}.png'), -1)
        if im2 is None: continue
        un |= im2[:, :, 3] >= 250; al2 = im2[:, :, 3:] / 255.; C = im2[:, :, :3] * al2 + C * (1 - al2)
    LU = cv2.cvtColor(C.astype(np.uint8), cv2.COLOR_BGR2Lab).astype(np.float32)
    LP = cv2.cvtColor(np.ascontiguousarray(F[:, :, :3]), cv2.COLOR_BGR2Lab).astype(np.float32)
    n, lb, st, _ = cv2.connectedComponentsWithStats(al.astype(np.uint8), connectivity=8)
    big = 1 + int(np.argmax(st[1:, 4])); isl = []
    for k in range(1, n if n > 2 else 1):
        if k == big or st[k, 4] >= a.island: continue
        m = lb == k; ex = m & exposed
        win = cv2.dilate(m.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0; bw = (lb == big) & win
        dO = float(np.linalg.norm(LP[m].mean(0) - LP[bw].mean(0))) if bw.sum() >= 10 else -1.0
        dU = float(np.linalg.norm(LP[m] - LU[m], axis=1).mean())
        r = dict(bbox=[int(v) for v in st[k, :4]], px=int(st[k, 4]), covered=round(float((m & fr).sum()) / st[k, 4], 3),
                 exposed=int(ex.sum()), foreign=int((m & foreign).sum()), foreign_frac=round(float((m & foreign).sum()) / max(int(ex.sum()), 1), 3),
                 frames_w=int(cnt[ex].sum()), frames_w_foreign=int(cnt[m & foreign].sum()), under_cov=round(float((m & un).sum()) / st[k, 4], 3), dO=round(dO, 1), dU=round(dU, 1))
        r['under_like'] = bool(dO < 0 or dU < a.margin * dO)
        r['drop'] = bool(r['covered'] >= 0.999 and r['exposed'] > 0 and (r['foreign_frac'] >= a.min_foreign or r['under_like']) and r['under_cov'] >= a.min_under)
        if r['drop']:
            g = cv2.dilate(m.astype(np.uint8), np.ones((2 * a.aa + 1,) * 2, np.uint8)) > 0
            d = g & (F[:, :, 3] > 0) & fr  # AA 環也要被前件蓋住才清(setup 不變)
            r['cleared'] = int(d.sum()); tot['dropped_px'] += r['cleared']; tot['dropped_foreign'] += r['foreign']; tot['dropped_fw'] += r['frames_w_foreign']
            F[d] = 0
        isl.append(r)
    if a.rim and pid not in a.rim_skip.split(','):
        da = cv2.distanceTransform(np.pad((F[:, :, 3] >= 128).astype(np.uint8), 1), cv2.DIST_L2, 3)[1:-1, 1:-1]
        rm = foreign & (da <= a.rim) & fr & un & (F[:, :, 3] > 0)
        rm = (cv2.dilate(rm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (da <= a.rim) & fr & un & (F[:, :, 3] > 0)  # 含 1px 鄰(同緣帶)
        if rm.any():
            rep.setdefault('rim', {})[pid] = dict(cleared=int(rm.sum()), foreign=int((rm & foreign).sum()), frames_w_foreign=int(cnt[rm & foreign].sum()))
            tot['rim_px'] = tot.get('rim_px', 0) + int(rm.sum()); tot['rim_foreign'] = tot.get('rim_foreign', 0) + int((rm & foreign).sum())
            print(f"{pid:16s} rim cleared {int(rm.sum())} foreign {int((rm & foreign).sum())} fw {int(cnt[rm & foreign].sum())}")
            F[rm] = 0; isl.append(dict(rim=True, drop=True))
    if isl:
        rep['parts'][pid] = [r for r in isl if not r.get('rim')]
        for r in rep['parts'][pid]: print(f"{pid:16s} bbox {r['bbox']} px {r['px']:4d} cov {r['covered']:.3f} exp {r['exposed']:4d} foreign {r['foreign']:4d}({r['foreign_frac']:.2f}) fw {r['frames_w']:6d}/{r['frames_w_foreign']:6d} under {r['under_cov']:.3f} dO {r['dO']:5.1f} dU {r['dU']:5.1f} drop {r['drop']} {r.get('cleared', '')}")
    if not a.dry and any(r['drop'] for r in isl):
        cv2.imwrite(os.path.join(a.out, P['file']), F[y:y + h, x:x + w])  # 維持原 offset/size(邊界不縮,spine region 不變)
rep['total'] = tot; print('TOTAL', tot)
if a.json: json.dump(rep, open(a.json, 'w'), indent=1, ensure_ascii=False)
