"""S4 chunk359:框裁夾縫吸收 —— to 件(例 sleeve_left)與被改歸併入的新像素之間,setup 露出下層件(例 tails_mass)的細縫
(census AC11c:sleeve_left|tails_mass x=173–183 縱切,尾巴擺動時縫裡的「袖紋」跟著尾巴走)。
python tools/mesh_gen/s4_gap_absorb.py --layers IN --out OUT --to sleeve_left --roi x0,y0,x1,y1 [--k 9] [--src 原圖]
方法:ROI 內 to 件 α≥128 做 close(橢圓 k)後新增、且 setup 時無 z 比 to 更上層的件覆蓋(α≥128)的像素 → to RGB=原圖、α=255。
下層件不動(保留為底墊),故 setup 合成不變(該處本即原圖)。"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--to', required=True); ap.add_argument('--roi', required=True); ap.add_argument('--k', type=int, default=9)
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--refill-pinholes', action='store_true', help='r9 試驗(棄):--no-dark 排除後被包圍的針孔補回 → AC13f 不變、AC12d 1→56'); ap.add_argument('--no-dark', action='store_true', help='r8:不吸收原圖近黑中性像素(max<85、chroma<28,對齊 AC12d)—— 否則暗縫隨上層擺開成暗條'); ap.add_argument('--lower-shift', type=int, default=0, help='r5:≠0 時下層改用「水平平移 dx 處自身像素」拷貝(保紋理能量;Telea 糊 → AC5h Er 掉)'); ap.add_argument('--inpaint-lower', help='chunk359 r4:下層件(例 tails_mass)在被吸收像素 ±2px 處以 Telea(自身其餘像素)重補 —— 否則縫裡的上層紋理留在下層,上層擺開成殘影'); ap.add_argument('--lower-offset', type=float, default=0, help='chunk360:平移拷貝後加平滑偏移場(邊界環 known−拷貝 的差以 Telea 內插 + Gauss σ)消亮度階;0=關'); ap.add_argument('--offset-ring', type=int, default=3); a = ap.parse_args()
if not a.dry and os.path.abspath(a.out) != os.path.abspath(a.layers): shutil.copytree(a.layers, a.out, dirs_exist_ok=True)
LD = a.layers if a.dry else a.out; M = json.load(open(LD + '/manifest.json')); W, H = M['size']
def full(p):
    im = cv2.imread(LD + '/' + p['file'], -1); F = np.zeros((H, W, 4), np.uint8); x, y = p['offset']; h, w = im.shape[:2]; F[y:y + h, x:x + w] = im; return F
PT = next(p for p in M['parts'] if p['id'] == a.to); FT = full(PT); tm = (FT[..., 3] >= 128).astype(np.uint8)
above = np.zeros((H, W), bool)
for p in M['parts']:
    if p['id'] != a.to and p['z'] < PT['z'] and not p.get('notes', '').startswith('s4_underlay'): above |= full(p)[..., 3] >= 128
x0, y0, x1, y1 = map(int, a.roi.split(',')); roi = np.zeros((H, W), bool); roi[y0:y1, x0:x1] = True
cl = cv2.morphologyEx(tm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k))) > 0
add = cl & ~(tm > 0) & roi & ~above; src = cv2.imread(a.src)[:, :, :3]
if a.no_dark:  # r9 --refill-pinholes:排除後被包圍的針孔補回(試驗:AC13f 21 不變、AC12d 56 ❌ → 預設關)
    si = src.astype(int); add0 = add.copy(); add &= ~((si.max(2) < 85) & (si.max(2) - si.min(2) < 28))
    if a.refill_pinholes: add |= add0 & (cv2.morphologyEx((add | (tm > 0)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0)
rep = dict(to=a.to, roi=[x0, y0, x1, y1], k=a.k, added_px=int(add.sum()))
if not a.dry and add.any():
    FT[add, :3] = src[add]; FT[add, 3] = 255
    if a.inpaint_lower:
        PL = next(p for p in M['parts'] if p['id'] == a.inpaint_lower); FL = full(PL); lm = FL[..., 3] >= 128
        hk = (cv2.dilate(add.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & lm; known = lm & ~hk
        msk = (hk | (~known & (cv2.dilate(hk.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0))).astype(np.uint8) * 255
        ip = cv2.inpaint(np.ascontiguousarray(FL[..., :3]), msk, 5, cv2.INPAINT_TELEA)
        if a.lower_shift:
            ys, xs = np.nonzero(hk); xs2 = np.clip(xs + a.lower_shift, 0, W - 1); ok = known[ys, xs2]
            ip[ys[ok], xs[ok]] = FL[ys[ok], xs2[ok], :3]; rep['shift_ok_frac'] = round(float(ok.mean()), 3)
            if a.lower_offset:  # chunk360:邊界環上 known 與「若也平移拷貝」的差 → 平滑內插進洞,保留拷貝的高頻
                ring = known & (cv2.dilate(hk.astype(np.uint8), np.ones((2 * a.offset_ring + 1,) * 2, np.uint8)) > 0)
                ry, rx = np.nonzero(ring); rx2 = np.clip(rx + a.lower_shift, 0, W - 1); rk = known[ry, rx2]
                D = np.zeros((H, W, 3), np.float32); D[ry[rk], rx[rk]] = FL[ry[rk], rx[rk], :3].astype(np.float32) - FL[ry[rk], rx2[rk], :3].astype(np.float32)
                dm = np.ones((H, W), np.uint8); dm[ry[rk], rx[rk]] = 0
                Dp = np.stack([cv2.inpaint((D[..., c] + 128).clip(0, 255).astype(np.uint8), dm, 7, cv2.INPAINT_TELEA).astype(np.float32) - 128 for c in range(3)], -1)
                Dp = cv2.GaussianBlur(Dp, (0, 0), a.lower_offset)
                ip[ys[ok], xs[ok]] = (ip[ys[ok], xs[ok]].astype(np.float32) + Dp[ys[ok], xs[ok]]).clip(0, 255).astype(np.uint8)
                rep['offset_abs_mean'] = round(float(np.abs(Dp[ys[ok], xs[ok]]).mean()), 2)
        FL[hk, :3] = ip[hk]
        cv2.imwrite(LD + '/' + PL['file'], FL[PL['offset'][1]:PL['offset'][1] + PL['size'][1], PL['offset'][0]:PL['offset'][0] + PL['size'][0]])
        rep['lower_inpainted_px'] = int(hk.sum())
    ys, xs = np.nonzero(FT[..., 3]); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    PT['offset'] = [int(bx0), int(by0)]; PT['size'] = [int(bx1 - bx0), int(by1 - by0)]; cv2.imwrite(LD + '/' + PT['file'], FT[by0:by1, bx0:bx1])
    json.dump(M, open(LD + '/manifest.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(rep))
