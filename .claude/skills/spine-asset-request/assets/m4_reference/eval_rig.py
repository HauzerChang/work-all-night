"""M4 win 動畫驗收(S4 rig 實證閘,改為一次性動畫版)。
python scripts/eval_rig.py <frames_dir> <src.png>
AC1 setup 保真 :setup、第 0 幀、最後一幀 對原圖(同縮放)色差 ≤6、alpha IoU ≥0.97(首尾 = 靜態圖,切狀態不跳)
AC3s 接縫(主閘):每幀 部件間裂縫 ≤60px 且最大連通 <25(扣掉各 slot 自身天然縫、外輪廓凹角;S4 chunk338 校準)
AC4 看得見     :盤面 1x 尺度(原圖 ×0.0891)鰲牙尖峰值位移 ≥5px、爪尖 ≥4px、身體撐起 ≥3px
AC_cell 不出格 :每幀包圍盒在格內(原圖 ±730px,約盤面 1x 的 ±65px)
AC_peak 高潮早 :鰲牙全開時間 ≤0.35s
輸出 report.json、sheet.png(縫=洋紅)、win_full.gif、win_tile1x.gif、win_tile2x.gif
"""
import sys, glob, json, os
import cv2, numpy as np
from PIL import Image

d, srcp = sys.argv[1].rstrip('/\\'), sys.argv[2]
M = json.load(open(os.path.join(d, 'measure.json')))
rs = M['rs']; GAME = 0.0891
fr = [cv2.imread(f, -1) for f in sorted(glob.glob(os.path.join(d, 'f*.png')))]
su = cv2.imread(os.path.join(d, 'setup.png'), -1)
H, W = su.shape[:2]
HALF = 786
_src = cv2.imread(srcp, -1)
_r = cv2.resize(_src, (int(round(1108 * rs)), int(round(1111 * rs))), interpolation=cv2.INTER_AREA)
ref = np.zeros((H, W, 4), np.uint8)
_ox, _oy = int(round((HALF - 554) * rs)), int(round((HALF - 488) * rs))
ref[_oy:_oy + _r.shape[0], _ox:_ox + _r.shape[1]] = _r[:H - _oy, :W - _ox]


def fid(img):
    sa, ra = img[:, :, 3] >= 128, ref[:, :, 3] >= 128
    iou = (sa & ra).sum() / max(1, (sa | ra).sum()); both = sa & ra
    cd = float(np.abs(img[:, :, :3].astype(int) - ref[:, :, :3].astype(int))[both].mean())
    return round(cd, 2), round(float(iou), 4)


ac1 = {'setup': fid(su), 'first': fid(fr[0]), 'last': fid(fr[-1])}
sa = su[:, :, 3] >= 128
inner = cv2.erode(sa.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
seams, seam_masks, legsep = [], [], []
for i, f in enumerate(fr):
    fa = (f[:, :, 3] >= 128).astype(np.uint8)
    closed = cv2.morphologyEx(fa, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    # 基準剪影跟著 body 骨的當下變換(撐起/壓縮)一起移動:只量部件之間的相對裂開,整體位移造成的凹口移位不算
    b0, bt = M['frames'][0]['bones']['body'], M['frames'][i]['bones']['body']
    A0 = np.array([[b0[4], b0[5]], [b0[6], b0[7]]]); At = np.array([[bt[4], bt[5]], [bt[6], bt[7]]])
    L = At @ np.linalg.inv(A0)                                   # world 線性部分
    tw = np.array([bt[0], bt[1]]) - L @ np.array([b0[0], b0[1]])
    S_ = np.diag([1 / rs, -1 / rs]); o_ = np.array([-HALF, HALF])  # pixel -> world: w = S p + o
    Lp = np.linalg.inv(S_) @ L @ S_; tp = np.linalg.inv(S_) @ (L @ o_ + tw - o_)
    sa_t = cv2.warpAffine(sa.astype(np.uint8), np.hstack([Lp, tp[:, None]]).astype(np.float32), (W, H), flags=cv2.INTER_NEAREST)
    inner_t = cv2.erode(sa_t, np.ones((7, 7), np.uint8)) > 0
    hm = inner_t & closed & (fa == 0)
    nat = np.zeros_like(hm)
    for q in sorted(glob.glob(os.path.join(d, 'slots', f'f{i:02d}_*.png'))):
        qa = (cv2.imread(q, -1)[:, :, 3] >= 128).astype(np.uint8)
        nat |= (cv2.morphologyEx(qa, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0) & (qa == 0)
    sm = hm & ~nat
    # 貼身區:頭/殼/腹底本幀 alpha 外擴 6px。腳與腳、腳與鰲牙在外側分開 = 正常(獨立肢體),不算穿幫
    core = np.zeros_like(hm)
    for nm in ('shell', 'head', 'under'):   # 鰲牙/腳都是獨立肢體:彼此分開不算裂縫;與頭的連接處仍在頭的外擴範圍內
        q = os.path.join(d, 'slots', f'f{i:02d}_{nm}.png')
        if os.path.exists(q): core |= cv2.imread(q, -1)[:, :, 3] >= 128
    core = cv2.dilate(core.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    leg_sep = sm & ~core
    sm = sm & core
    # 靜止時「底下本來有身體」才算裂縫:原圖只有鰲牙蓋著背景的地方,鰲牙張開露出背景是正確的(12/02 加;
    # 鰲牙根部伸進頭殼的部分由頭層補墊覆蓋,仍在 rest_body 內,真裂縫照樣抓得到)
    rest_body = np.zeros((H, W), np.uint8)
    for q in glob.glob(os.path.join(d, 'slots', 'f00_*.png')):
        nm = os.path.basename(q)[4:-4]
        if nm in ('fang_L', 'fang_R') or 'glow' in nm or nm.startswith('shine'): continue
        rest_body |= (cv2.imread(q, -1)[:, :, 3] >= 128).astype(np.uint8)
    if rest_body.any():
        rest_body_t = cv2.warpAffine(rest_body, np.hstack([Lp, tp[:, None]]).astype(np.float32), (W, H), flags=cv2.INTER_NEAREST) > 0
        fang_reveal = sm & ~rest_body_t
        leg_sep = leg_sep | fang_reveal
        sm = sm & rest_body_t
    dep = cv2.distanceTransform(closed.astype(np.uint8), cv2.DIST_L2, 3)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(sm.astype(np.uint8))
    for k in range(1, n2):
        if dep[lab2 == k].max() <= 5.0: sm[lab2 == k] = False
    n2, _, st2, _ = cv2.connectedComponentsWithStats(sm.astype(np.uint8))
    legsep.append(int(leg_sep.sum()))
    seams.append((int(sm.sum()), int(st2[1:, 4].max()) if n2 > 1 else 0)); seam_masks.append(sm)

B0 = M['frames'][0]['bones']


def tipdisp(name):
    x0, y0 = B0[name][2], B0[name][3]
    return [float(np.hypot(f['bones'][name][2] - x0, f['bones'][name][3] - y0)) for f in M['frames']]


fang = {k: tipdisp(k) for k in ('fang_L', 'fang_R')}
legs = {k: max(tipdisp(k + '_claw' if (k + '_claw') in B0 else k + '_lo')) for k in ('L1', 'L2', 'L3', 'R1', 'R2', 'R3')}
body = [float(f['bones']['body'][1] - B0['body'][1]) for f in M['frames']]
ts = [f['t'] for f in M['frames']]
fang_peak_t = ts[int(np.argmax(np.array(fang['fang_L']) + np.array(fang['fang_R'])))]
LIM = 730   # 格內可用範圍(避開外框花邊)
mg = int(round((HALF - LIM) * rs))
over = [int(((f[:, :, 3] > 8) & ~np.pad(np.ones((H - 2 * mg, W - 2 * mg), bool), mg)).sum()) for f in fr]
inc = max(over) == 0
amp = {'fang_tip_game_px': round(min(max(v) for v in fang.values()) * GAME, 2),
       'claw_tip_game_px_min': round(min(legs.values()) * GAME, 2),
       'body_lift_game_px': round(max(body) * GAME, 2)}
ac = {'AC1_setup': all(c <= 6 and i >= 0.97 for c, i in ac1.values()),
      'AC3s_seams': all(h <= 60 and b < 25 for h, b in seams),
      'AC4_visible': amp['fang_tip_game_px'] >= 5 and amp['claw_tip_game_px_min'] >= 4 and amp['body_lift_game_px'] >= 3,
      'AC_cell': bool(inc), 'AC_peak': fang_peak_t <= 0.35}
worst = int(np.argmax([h for h, _ in seams]))
tg = None
if 'fang_L_tip' in B0:
    tg = min(float(np.hypot(f['bones']['fang_L_tip'][0] - f['bones']['fang_R_tip'][0], f['bones']['fang_L_tip'][1] - f['bones']['fang_R_tip'][1])) for f in M['frames'])
    tg0 = float(np.hypot(B0['fang_L_tip'][0] - B0['fang_R_tip'][0], B0['fang_L_tip'][1] - B0['fang_R_tip'][1]))
    ac['AC_tips_no_cross'] = tg > 4
rep = {'AC': ac, 'tip_gap_min': None if tg is None else round(tg, 1), 'tip_gap_rest': None if tg is None else round(tg0, 1), 'ac1': ac1, 'seams_per_frame': seams, 'leg_separation_px': legsep, 'worst_seam_frame': worst, 'amp': amp,
       'claw_game_px': {k: round(v * GAME, 2) for k, v in legs.items()}, 'fang_peak_t': round(fang_peak_t, 3),
       'outside_px_max': max(over)}
json.dump(rep, open(os.path.join(d, 'report.json'), 'w'), indent=1)

bgc = np.array([92, 88, 70], np.float32)


def comp(f, sm=None):
    al = f[:, :, 3:] / 255.; o = (f[:, :, :3] * al + bgc * (1 - al)).astype(np.uint8)
    if sm is not None: o[sm] = (255, 0, 255)
    return o


idx = [0, 3, 6, 8, 10, 13, 16, 20, len(fr) - 1]
row = [comp(su)] + [comp(fr[i], cv2.dilate(seam_masks[i].astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) for i in idx]
th = [cv2.resize(r, (W // 2, H // 2), interpolation=cv2.INTER_AREA) for r in row]
for k, t in enumerate(th):
    cv2.putText(t, 'setup' if k == 0 else f'{ts[idx[k - 1]]:.2f}s', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
cv2.imwrite(os.path.join(d, 'sheet.png'), np.vstack([np.hstack(th[:5]), np.hstack(th[5:10])]))

dt = int(round(1000 * M['dur'] / (len(fr) - 1)))
hold = [su] * int(400 / dt)
seq = hold + fr + hold
pil = [Image.fromarray(cv2.cvtColor(comp(f), cv2.COLOR_BGR2RGB)) for f in seq]
pil[0].save(os.path.join(d, 'win_full.gif'), save_all=True, append_images=pil[1:], duration=dt, loop=0)
# 盤面尺寸:畫面 = 整個 140 格 → 直接縮到 141 / 282
for mult, name in ((1, 'win_tile1x.gif'), (2, 'win_tile2x.gif')):
    cell = 141 * mult; out = []
    for f in seq:
        g = cv2.resize(f, (cell, cell), interpolation=cv2.INTER_AREA).astype(np.float32)
        tile = np.zeros((cell, cell, 3), np.float32) + (122, 120, 96)
        cv2.rectangle(tile, (2 * mult, 2 * mult), (cell - 3 * mult, cell - 3 * mult), (150, 160, 130), 2 * mult)
        al = g[:, :, 3:] / 255; tile = g[:, :, :3] * al + tile * (1 - al)
        out.append(Image.fromarray(cv2.cvtColor(tile.astype(np.uint8), cv2.COLOR_BGR2RGB)))
    out[0].save(os.path.join(d, name), save_all=True, append_images=out[1:], duration=dt, loop=0)
print(json.dumps(rep, ensure_ascii=False))
