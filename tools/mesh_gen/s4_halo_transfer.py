"""S4 chunk351:前件外緣「暗暈」轉移 —— 切件時夾帶的原圖暗縫/暗髮影(近黑中性、貼外緣)屬於背景結構,不該跟前件走。
python tools/mesh_gen/s4_halo_transfer.py --layers IN --rest REST_FG --setup-slots FR/slots --out-layers OUT --out-rest OUT_REST \
    --front sleeve_left [--band 10 --ymax 160 --cmax 35 --ring 2 --soft 1] [--report r.json] [--mask-png m.png] [--dry]
halo = 前件 α≥128 ∧ 距外部(α<128)≤band ∧ Y<ymax ∧ chroma<cmax,且連通塊觸及外緣 ring(袖口紅褐滾邊 chroma 高不選;內部暗紋不觸邊不選)。
處理:halo 像素逐點找 setup 時前件正下方最上層不透明件(per-slot setup 渲染 α≥200,依 draw order)→ RGB 抄進該件(rest_* → rest_fg),
前件該點 α=0;下方無不透明件者留在前件(不製造透底洞)。setup 渲染對 α=255 halo 位元不變。--soft:新外緣 1px α×0.6 抗鋸齒。"""
import json, argparse, os, shutil, numpy as np, cv2
ap = argparse.ArgumentParser()
for k in ['--layers', '--rest', '--setup-slots', '--out-layers', '--out-rest', '--front']: ap.add_argument(k, required=True)
ap.add_argument('--band', type=int, default=10); ap.add_argument('--ymax', type=int, default=85); ap.add_argument('--cmax', type=int, default=35)
ap.add_argument('--ring', type=int, default=2); ap.add_argument('--soft', type=int, default=0); ap.add_argument('--order', default=''); ap.add_argument('--skip', default='', help='下方件略過(繼續往下找;chunk351 r2/r3 證明對 hand_left 不宜)')
ap.add_argument('--keep-alpha', type=int, default=100); ap.add_argument('--keep-over', default='', help='setup 時正下方為此件者 halo 留在前件(例 hand_left:袖口內陰影屬袖,chunk351 r4)')
ap.add_argument('--fringe', type=int, default=0, help='α 16–127 的暗中性外緣(鄰 halo 或外部 ≤N px)一併 α=0、不抄(chunk351 r7:α<128 的暗灰邊擺開成灰條)')
ap.add_argument('--keep-mask', help='全畫布 png:>0 處 halo 留在前件(它兼任其他動畫的縫底墊,chunk351 r9 Tail_Swish 手/大腿間)')
ap.add_argument('--interior', type=int, default=0, help='chunk352:>0 → 改選「不觸外緣」且面積 ≥N 的暗中性連通塊(指縫透出的背景;手外輪廓線屬手不動)')
ap.add_argument('--roi', help='chunk352:x0,y0,x1,y1 只在此框內選(全畫布座標)')
ap.add_argument('--report'); ap.add_argument('--mask-png'); ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
H, W = 898, 460
if not a.dry and os.path.abspath(a.layers) != os.path.abspath(a.out_layers): shutil.copytree(a.layers, a.out_layers, dirs_exist_ok=True)
LD = a.layers if a.dry else a.out_layers
if not a.dry and os.path.abspath(a.rest) != os.path.abspath(a.out_rest): shutil.copy(a.rest, a.out_rest)
M = json.load(open(LD + '/manifest.json')); P = {p['id']: p for p in M['parts']}
def full(pid):
    if pid == 'rest': return cv2.imread(a.rest, -1)
    p = P[pid]; im = cv2.imread(LD + '/' + p['file'], -1); x, y = p['offset']; h, w = im.shape[:2]
    F = np.zeros((H, W, 4), np.uint8); F[y:y + h, x:x + w] = im; return F
def save(pid, F):
    if pid == 'rest': cv2.imwrite(a.out_rest, F); return
    p = P[pid]; ys, xs = np.nonzero(F[:, :, 3]); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    p['offset'] = [int(x0), int(y0)]; p['size'] = [int(x1 - x0), int(y1 - y0)]; cv2.imwrite(LD + '/' + p['file'], F[y0:y1, x0:x1])
Fr = full(a.front); al = Fr[:, :, 3] >= 128
dist = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5)
bgr = Fr[:, :, :3].astype(np.int16); Y = cv2.cvtColor(Fr[:, :, :3], cv2.COLOR_BGR2GRAY); ch = bgr.max(2) - bgr.min(2)
cand = (al & (dist <= a.band) & (Y < a.ymax) & (ch < a.cmax)).astype(np.uint8)
n, lab = cv2.connectedComponents(cand, connectivity=8); touch = set(np.unique(lab[al & (dist <= a.ring) & (cand > 0)])) - {0}
if a.interior:
    ar = np.bincount(lab.ravel()); inner = [k for k in range(1, n) if k not in touch and ar[k] >= a.interior]
    halo = np.isin(lab, inner) & (cand > 0)
else: halo = np.isin(lab, list(touch)) & (cand > 0)
if a.roi:
    x0, y0, x1, y1 = map(int, a.roi.split(',')); rm = np.zeros_like(halo); rm[y0:y1, x0:x1] = True; halo &= rm
# setup 下方件:draw order 中 front 之前的 slots,由上往下找第一個 α≥200
order = [s.strip() for s in a.order.split(',') if s.strip()]
fi = order.index(a.front); below = order[:fi][::-1]
owner = np.full((H, W), '', object); left = halo.copy()
skip = set(x for x in a.skip.split(',') if x); keep_over = set(x for x in a.keep_over.split(',') if x); kept_over = np.zeros((H, W), bool)
for s in below:
    if s in skip: continue
    im = cv2.imread(os.path.join(a.setup_slots, f'setup_{s}.png'), -1)
    if im is None: continue
    if s in keep_over:  # 軟邊(α 100–200)也算:exposure 的 hidden 用 α≥128,r4 漏掉手緣半透明帶 → AC5h line fail
        hk = left & (im[:, :, 3] >= a.keep_alpha); left &= ~hk; kept_over |= hk; continue
    hit = left & (im[:, :, 3] >= 200)
    owner[hit] = 'rest' if s.startswith('rest_') else s; left &= ~hit
# setup 時被前件「之上」的件(例 hair_main)蓋住的 halo:本就看不到,不抄(抄了只是把暗線藏到後件、擺開即現,chunk351 r5)
above = order[fi + 1:]; hid_above = np.zeros((H, W), bool)
for s in above:
    im = cv2.imread(os.path.join(a.setup_slots, f'setup_{s}.png'), -1)
    if im is not None: hid_above |= im[:, :, 3] >= 128
nopaste = halo & hid_above & ~left & ~kept_over
if a.keep_mask:
    km = (cv2.imread(a.keep_mask, 0) > 0) & halo & ~kept_over; kept_over |= km; left &= ~km; nopaste &= ~km
rep = {'front': a.front, 'hidden_above_nopaste': int(nopaste.sum()), 'halo_px': int(halo.sum()), 'kept_no_below': int(left.sum()), 'kept_over': int(kept_over.sum()), 'to': {}}
for pid in sorted(set(owner[halo & ~left & ~kept_over]) - {''}):
    mk = halo & (owner == pid) & ~nopaste; rep['to'][pid] = int(mk.sum())
    if a.dry: continue
    B = full(pid); B[mk, :3] = Fr[mk, :3]; B[mk, 3] = np.maximum(B[mk, 3], Fr[mk, 3]); save(pid, B)
mv = halo & ~left & ~kept_over
fr_m = np.zeros((H, W), bool)
if a.fringe:
    A = Fr[:, :, 3]; semi = (A >= 16) & (A < 160) & (Y < a.ymax) & (ch < a.cmax)
    ext = (A < 16).astype(np.uint8); near = cv2.dilate((mv | ext.astype(bool)).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.fringe + 1,) * 2)) > 0
    keepz = cv2.dilate(kept_over.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    fr_m = semi & near & ~keepz & ~halo; rep['fringe_px'] = int(fr_m.sum())
if not a.dry:
    Fr[mv, 3] = 0; Fr[fr_m, 3] = 0
    if a.soft:
        al2 = Fr[:, :, 3] >= 128; edge = al2 & (cv2.dilate(mv.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        Fr[edge, 3] = (Fr[edge, 3] * 0.6).astype(np.uint8); rep['soft_px'] = int(edge.sum())
    save(a.front, Fr); json.dump(M, open(LD + '/manifest.json', 'w'), indent=1)
if a.mask_png:
    v = Fr[:, :, :3].copy() if a.dry else full(a.front)[:, :, :3]; v = cv2.cvtColor(cv2.cvtColor(v, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    v[mv] = (0, 255, 0); v[left] = (0, 0, 255); cv2.imwrite(a.mask_png, v)
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
