"""S4 chunk350:AC5h 區域紋理閘 —— 單一前件(例 hand_left)擺開後露出的隱藏補圖區,整區量化(AC5t 16px tile 太粗、整體率稀釋)。
python tools/mesh_gen/s4_zone_gate.py <layers_dir> <exposure.npz> --front hand_left [--slot tails_mass] [--rgba X.png] [--calib] [--json J] [--png P]
zone Z = exposed ∩ (setup 時被 --front 蓋住,可 --dilate 外擴) ∩ slot α≥128。
指標(皆對 Z 內像素):
  Er   = 高頻能量中位數 / 同件可見區中位數(糊 → 低)
  line = 細線殘留密度:Y 的 white top-hat 或 black-hat(5px 橢圓)> 40 的比例(切件邊緣亮框/暗碎片 → 高)
  fgn  = 顏色離群:Lab 到可見區 k-means(8) 最近中心距離 > 可見區 p98 的比例(袖口橘線/異物色 → 高)
負對照 neg:把 Z 形狀平移到 60 個「完全落在可見區」的位置,在原圖量 → 門檻 Er≥p5、line≤p95、fgn≤p95。
--calib 正對照:同 60 位置以 TELEA 填(Er 應 fail)、注入 1px 亮框+暗碎片(line 應 fail)。
hole = 前件(外擴)範圍內 α 凹陷(close_k(5) − α>20,含 α 192–250 的淺裂:擺開後成亮輪廓線)px;≤5 過。
AC5h = 四項皆過。"""
import json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('exp'); ap.add_argument('--front', required=True)
ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--rgba'); ap.add_argument('--calib', action='store_true')
ap.add_argument('--json'); ap.add_argument('--mask-out', help='zone 全畫布遮罩 png(給 s4_patch_fill --target_mask)'); ap.add_argument('--png'); ap.add_argument('--n', type=int, default=60); ap.add_argument('--hole-k', type=int, default=5, help='α 凹陷 close 核(11 會把手/腿間天然 BG 楔算成洞,chunk350 r6)')
ap.add_argument('--dilate', type=int, default=0, help='前件遮罩外擴 px(袖/手邊緣一併納入;仍限 exposed=隱藏且被看見)')
a = ap.parse_args(); H, W = 898, 460
m = json.load(open(a.layers.rstrip('/') + '/manifest.json'))
def full(pid, path=None):
    P = next(p for p in m['parts'] if p['id'] == pid); im = cv2.imread(path or (a.layers.rstrip('/') + '/' + P['file']), -1)
    x0, y0 = P['offset']; h, w = im.shape[:2]; c = np.zeros((H, W, 4), np.uint8); c[y0:y0 + h, x0:x0 + w] = im; return c
c = full(a.slot, a.rgba); bgr = np.ascontiguousarray(c[:, :, :3]); al = c[:, :, 3] >= 128
d = np.load(a.exp); ex = d['exposed']; hid = d['hidden']; vis = al & ~hid
fm = (full(a.front)[:, :, 3] >= 128).astype(np.uint8)
if a.dilate: fm = cv2.dilate(fm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.dilate + 1,) * 2))
Z = ex & al & (fm > 0)
ys, xs = np.nonzero(Z); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; zc = Z[by0:by1, bx0:bx1]
Y0 = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
def hpE(Y): hp = Y - cv2.GaussianBlur(Y, (0, 0), 1.5); return np.sqrt(np.maximum(cv2.blur(hp * hp, (9, 9)), 0))
ref = vis & (cv2.erode(al.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0); Eref = float(np.median(hpE(Y0)[ref]))
K5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
lab_vis = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)[ref]
_, _, cent = cv2.kmeans(lab_vis[::7].copy(), 8, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
def dmin(lab): return np.sqrt(((lab[:, None, :] - cent[None]) ** 2).sum(-1)).min(1)
d98 = float(np.percentile(dmin(lab_vis[::5]), 98))
def metrics(img, mask):
    Y = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    th = np.maximum(cv2.morphologyEx(Y, cv2.MORPH_TOPHAT, K5), cv2.morphologyEx(Y, cv2.MORPH_BLACKHAT, K5))
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)[mask]
    return float(np.median(hpE(Y)[mask]) / Eref), float((th[mask] > 40).mean()), float((dmin(lab) > d98).mean())
# 負對照位置:Z 形狀平移後完全落在可見區(外擴 3px 也在)
rng = np.random.default_rng(0); okm = cv2.erode(vis.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; pos = []
for _ in range(20000):
    ty, tx = rng.integers(0, H - (by1 - by0)), rng.integers(0, W - (bx1 - bx0))
    if okm[ty:ty + by1 - by0, tx:tx + bx1 - bx0][zc].all(): pos.append((ty, tx))
    if len(pos) >= a.n: break
def shifted(ty, tx): mm = np.zeros((H, W), bool); mm[ty:ty + by1 - by0, tx:tx + bx1 - bx0] = zc; return mm
neg = np.array([metrics(bgr, shifted(*p)) for p in pos])
thr = {'Er_lo': float(np.percentile(neg[:, 0], 5)), 'line_hi': float(np.percentile(neg[:, 1], 95)), 'fgn_hi': float(np.percentile(neg[:, 2], 95))}
def judge(mv): return {'Er': mv[0] >= thr['Er_lo'], 'line': mv[1] <= thr['line_hi'], 'fgn': mv[2] <= thr['fgn_hi']}
mv = metrics(bgr, Z); j = judge(mv)
A = c[:, :, 3]; Ac = cv2.morphologyEx(A, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.hole_k, a.hole_k)))
hole = int(((Ac.astype(int) - A > 20) & (Ac >= 200) & (cv2.dilate(fm, np.ones((5, 5), np.uint8)) > 0)).sum()); j['hole'] = hole <= 5
res = {'slot': a.slot, 'front': a.front, 'zone_px': int(Z.sum()), 'bbox': [int(bx0), int(by0), int(bx1), int(by1)], 'n_neg': len(pos),
       'thr': {k: round(v, 4) for k, v in thr.items()}, 'Er': round(mv[0], 3), 'line': round(mv[1], 4), 'fgn': round(mv[2], 4), 'hole': hole,
       'pass': j, 'AC5h': all(j.values())}
if a.calib:
    fails = {'telea_Er': 0, 'inject_line': 0, 'neg_all_pass': 0}
    for p in pos[:30]:
        mm = shifted(*p); tel = cv2.inpaint(bgr, (mm).astype(np.uint8), 5, cv2.INPAINT_TELEA)
        fails['telea_Er'] += not judge(metrics(tel, mm))['Er']
        inj = bgr.copy(); cs, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(inj, cs, -1, (235, 235, 240), 1); yy, xx = np.nonzero(mm)
        for i in range(0, len(yy), 60): cv2.line(inj, (int(xx[i]), int(yy[i])), (int(xx[i]) + 4, int(yy[i]) + 3), (60, 40, 50), 1)
        fails['inject_line'] += not judge(metrics(inj, mm))['line']
        fails['neg_all_pass'] += all(judge(metrics(bgr, mm)).values())
    res['calib'] = {k: f'{v}/{len(pos[:30])}' for k, v in fails.items()}
if a.mask_out: cv2.imwrite(a.mask_out, Z.astype(np.uint8) * 255)
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
if a.png:
    v = bgr.copy(); v[~Z] = (v[~Z] * 0.4).astype(np.uint8); cr = v[max(by0 - 20, 0):by1 + 20, max(bx0 - 20, 0):bx1 + 20]
    cv2.imwrite(a.png, cv2.resize(cr, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
print(json.dumps(res))
