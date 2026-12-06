"""S4 chunk357:框裁誤歸屬像素「依色改歸」—— SAM split box 把下層件的一角(例:粉色尾尖)框進上層件(hair_main),
census AC11c 抓到該框的直線硬切(Tail_Swish slip 112px:尾巴擺走、尾尖一角留在頭髮上)。
python tools/mesh_gen/s4_color_reassign.py --layers IN --out OUT --from hair_main --to tails_mass --roi x0,y0,x1,y1
    --src assets/jiuwei_yanlian_char_crop.png [--rule pink|ref] [--thr 15] [--grow 1] [--mask-png M] [--dry]
方法:ROI 內 from 件 α≥128 像素,依原圖色分類:
  rule=pink:R−B > thr 且 R > 60(粉/紅毛;薰衣草髮 B≥R);
  rule=gap :to 與 --between 件各外擴 thr px(水平)交集、兩者皆不覆蓋 = 夾縫;配 --copy(from 底墊保留)、--grow 0;
  rule=sat :HSV S > thr(白毛 vs 紅金布;暗部不排除);
  rule=grabcut:to 件內部=FG、ROI 內距 to >far 的 from=BG 的 GrabCut;
  rule=lab:Lab L>thr 或 b*>thr2(chunk359:hair_main 內上臂半透明袖 vs 藍紫髮);
  rule=cool:Lab b*<thr2 且 a*<thr(chunk361:hand_left 框裁內藍灰底 vs 膚/紅褐輪廓;b* 是唯一乾淨分界);
  rule=ref :以 to 件在 ROI 外擴 24px 的不重疊像素 vs from 件 ROI 外像素做 Lab 最近均值(2 類)判 to 類。
  只保留與 to 件(α≥128)8 連通的分類塊;再在「非 from 主色(rule 判為非 to 且非暗)以外」外擴 --grow px 吃反鋸齒。
移動:from α=0;to RGB=原圖、α=255(bbox 自動擴張;manifest offset/size 更新)。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--from', dest='frm', required=True); ap.add_argument('--to', required=True); ap.add_argument('--roi', required=True)
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--rule', default='pink', choices=['pink', 'ref', 'grabcut', 'sat', 'gap', 'lab', 'cool'])
ap.add_argument('--thr', type=float, default=15); ap.add_argument('--thr2', type=float, default=-12, help='rule=lab:b* 門檻'); ap.add_argument('--far', type=int, default=18); ap.add_argument('--grow', type=int, default=1)
ap.add_argument('--between', help='rule=gap:夾縫另一側的件(例 hair_main)'); ap.add_argument('--copy', action='store_true', help='from 不刪(下層底墊保留)');
ap.add_argument('--inpaint', type=int, default=0, help='>0:from 件被搬走處以 Telea(半徑 N)用 from 剩餘像素補(下層底墊,防擺開成洞)');
ap.add_argument('--rim', type=int, default=0, help='chunk360:>0 只取距 to 件 ≤N px 的 from 像素(搬走時留在 from 的反鋸齒邊 → 擺動時成亮輪廓線)');ap.add_argument('--to-blend', type=int, default=0, help='chunk361:>0 to 件在 from 原覆蓋區內、距搬入像素 ≤N px 的舊隱藏補圖以 Telea 重補(原圖暗底 vs 淡補圖接縫 → AC5h line)');ap.add_argument('--islands', type=int, default=0, help='chunk361:>0 改歸後 from 件在 ROI 內 <N px 的孤立塊一併改歸(防漂浮碎片)');ap.add_argument('--clear', default='', help='chunk362:逗號分隔件名;搬入像素處把這些件 α 清 0(from 為頂層、to 在下層時,夾在中間件的隱藏底墊會蓋到搬下來的像素,例 head→sleeve_left 時 hair_front_left/choker)');ap.add_argument('--mask-png'); ap.add_argument('--dry', action='store_true'); a = ap.parse_args(); H, W = 898, 460
if not a.dry and os.path.abspath(a.layers) != os.path.abspath(a.out): shutil.copytree(a.layers, a.out, dirs_exist_ok=True)
LD = a.layers if a.dry else a.out; M = json.load(open(LD + '/manifest.json'))
def full(pid):
    P = next(p for p in M['parts'] if p['id'] == pid); im = cv2.imread(LD + '/' + P['file'], -1); x, y = P['offset']; h, w = im.shape[:2]
    F = np.zeros((H, W, 4), np.uint8); F[y:y + h, x:x + w] = im; return P, F
PF, FF = full(a.frm); PT, FT = full(a.to)
src = cv2.imread(a.src)[:, :, :3]; s = src.astype(int)
x0, y0, x1, y1 = map(int, a.roi.split(',')); roi = np.zeros((H, W), bool); roi[y0:y1, x0:x1] = True
fm = (FF[..., 3] >= 128); tm = FT[..., 3] >= 128; dark = s.max(2) < 50
if a.rule == 'pink':
    cls = (s[..., 2] - s[..., 0] > a.thr) & (s[..., 2] > 60)
elif a.rule == 'gap':  # to 與 --between 兩件之間 ≤grow px 的夾縫(兩個框裁直線之間露出的下層 from 細縫)
    _, FB = full(a.between); bm = FB[..., 3] >= 128; g = int(a.thr); kk = np.ones((1, 2 * g + 1), np.uint8)
    cls = (cv2.dilate(tm.astype(np.uint8), kk) > 0) & (cv2.dilate(bm.astype(np.uint8), kk) > 0) & ~tm & ~bm; dark = np.zeros((H, W), bool)
elif a.rule == 'lab':  # chunk359:Lab L>thr(亮:半透明袖/膚)或 b*>thr2(暖)= to 類;藍紫暗髮(低 L、b*<thr2)留
    lb = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(int); cls = (lb[..., 0] > a.thr) | (lb[..., 2] - 128 > a.thr2); dark = (s.max(2) < 85) & (s.max(2) - s.min(2) < 28)  # r5/r6:近黑中性(對齊 AC12d Y<70、chroma<28)(b*≈0 會過 b* 門檻)排除 → AC12d 暗攜帶
elif a.rule == 'cool':  # chunk361:藍灰底(b* 負)= to 類;膚(b*≈3–8)、紅褐輪廓/手環(a* 高、b* 正)留
    lb = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(int); cls = (lb[..., 2] - 128 < a.thr2) & (lb[..., 1] - 128 < a.thr); dark = np.zeros((H, W), bool)
elif a.rule == 'sat':  # 飽和度 > thr(白/灰毛低飽和;紅/金布高飽和)
    cls = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)[..., 1].astype(int) > a.thr; dark = np.zeros((H, W), bool)
elif a.rule == 'grabcut':  # to 件(內縮 1px)= FGD;from 件在 ROI 內距 to >far = BGD;ROI 外 from = BGD;其餘 PR
    pad = 24; gx0, gy0, gx1, gy1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    tu = tm.astype(np.uint8); dist = cv2.distanceTransform(1 - tu, cv2.DIST_L2, 5); er = cv2.erode(tu, np.ones((3, 3), np.uint8)) > 0
    mk = np.full((H, W), cv2.GC_PR_BGD, np.uint8); mk[fm & ~roi] = cv2.GC_BGD; mk[roi & fm & (dist <= a.far)] = cv2.GC_PR_FGD
    mk[roi & fm & (dist > a.far)] = cv2.GC_BGD; mk[er & ~(fm & roi)] = cv2.GC_FGD
    sub = np.ascontiguousarray(mk[gy0:gy1, gx0:gx1]); bgm = np.zeros((1, 65)); fgm = np.zeros((1, 65))
    cv2.grabCut(np.ascontiguousarray(src[gy0:gy1, gx0:gx1]), sub, None, bgm, fgm, 8, cv2.GC_INIT_WITH_MASK)
    cls = np.zeros((H, W), bool); cls[gy0:gy1, gx0:gx1] = (sub == cv2.GC_FGD) | (sub == cv2.GC_PR_FGD); dark = np.zeros((H, W), bool)
else:
    lab = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(float); ring = np.zeros((H, W), bool)
    ring[max(0, y0 - 24):y1 + 24, max(0, x0 - 24):x1 + 24] = True
    rt = ring & tm & ~roi & ~dark; rf = ring & fm & ~roi & ~dark
    mt, mf = lab[rt].mean(0), lab[rf].mean(0)
    cls = np.linalg.norm(lab - mt, axis=2) < np.linalg.norm(lab - mf, axis=2)
cand = roi & fm & cls & ~dark if a.rule != 'gap' else roi & cls
if a.rim > 0: cand &= cv2.distanceTransform(1 - tm.astype(np.uint8), cv2.DIST_L2, 5) <= a.rim
n, labm = cv2.connectedComponents((cand | tm).astype(np.uint8), connectivity=8)
ids = np.unique(labm[tm]); keep = cand & np.isin(labm, ids[ids > 0])
if a.grow > 0:  # 吃反鋸齒:外擴到非 from 主色(非 cls 且亮)以外
    g = cv2.dilate(keep.astype(np.uint8), np.ones((2 * a.grow + 1,) * 2, np.uint8)) > 0
    keep |= g & roi & fm & (cls | dark)
if a.islands > 0:  # from 剩餘(ROI 內)小孤立塊
    rem = fm & ~keep; nc, lc, st, _ = cv2.connectedComponentsWithStats(rem.astype(np.uint8), connectivity=8)
    small = np.isin(lc, [i for i in range(1, nc) if st[i, 4] < a.islands]) & roi; keep |= small
rep = {'from': a.frm, 'to': a.to, 'roi': [x0, y0, x1, y1], 'rule': a.rule, 'moved_px': int(keep.sum())}
if not a.dry and keep.any():
    if a.inpaint > 0:  # from 底墊:搬走處用 from 自身剩餘像素 Telea 補(不讀原圖,避免 to 的紋理殘留在 from)
        ring = (cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~keep & (FF[..., 3] >= 128)  # 反鋸齒殘邊一併重補
        hk = keep | ring; hole = hk.astype(np.uint8) * 255; known = (FF[..., 3] >= 128) & ~hk
        ip = cv2.inpaint(np.ascontiguousarray(FF[..., :3]), ((hk | (~known & (cv2.dilate(hole, np.ones((9, 9), np.uint8)) > 0))) * 255).astype(np.uint8), a.inpaint, cv2.INPAINT_TELEA)
        FF[hk, :3] = ip[hk]; FF[keep, 3] = 255
    elif not a.copy: FF[keep] = 0
    FT[keep, :3] = src[keep]; FT[keep, 3] = 255
    if a.to_blend > 0:  # to 件舊補圖(from 原覆蓋、非搬入)貼著搬入像素的 N px 環 → Telea 由兩側重補,接縫變漸層
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.to_blend + 1,) * 2)
        ringT = (cv2.dilate(keep.astype(np.uint8), k) > 0) & ~keep & fm & (FT[..., 3] >= 128)
        FT[..., :3] = np.where(ringT[..., None], cv2.inpaint(np.ascontiguousarray(FT[..., :3]), ringT.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA), FT[..., :3])
        rep_blend = int(ringT.sum())
    for P, F in ((PF, FF), (PT, FT)):
        ys, xs = np.nonzero(F[:, :, 3]); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        P['offset'] = [int(bx0), int(by0)]; P['size'] = [int(bx1 - bx0), int(by1 - by0)]; cv2.imwrite(LD + '/' + P['file'], F[by0:by1, bx0:bx1])
    cl = [c for c in a.clear.split(',') if c]
    for cid in cl:
        PC, FC = full(cid); hit = keep & (FC[..., 3] > 0); rep.setdefault('cleared', {})[cid] = int(hit.sum())
        if hit.any():
            FC[hit] = 0; ys, xs = np.nonzero(FC[:, :, 3]); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
            PC['offset'] = [int(bx0), int(by0)]; PC['size'] = [int(bx1 - bx0), int(by1 - by0)]; cv2.imwrite(LD + '/' + PC['file'], FC[by0:by1, bx0:bx1])
    json.dump(M, open(LD + '/manifest.json', 'w'), indent=1)
    if a.to_blend > 0: rep['to_blend_px'] = rep_blend
    rp = LD + '/color_reassign_report.json'; R = json.load(open(rp)) if os.path.exists(rp) else []; R.append(rep); json.dump(R, open(rp, 'w'), indent=1)
if a.mask_png: cv2.imwrite(a.mask_png, keep.astype(np.uint8) * 255)
print(json.dumps(rep))
