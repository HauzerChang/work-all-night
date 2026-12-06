"""S4 chunk355:前件「隱藏縫底墊」換色 —— 前件中 setup 時被上層件蓋住(看不見)的暗像素,兼任其他動畫的縫底墊(不能刪,
刪了 Tail_Swish 手/大腿間開洞,chunk351 r8);但它是暗色,前件擺動、上層(hair_main)移開時被帶到亮區 → AC12d。
處理:mask 內 ∧ 前件 α≥128 ∧ setup 時上層任一件 α≥128(被蓋住)∧ 暗中性(Y<ymax、chroma<cmax)
→ RGB 改成 setup 時前件正下方最上層不透明件(α≥200)同位置的 RGB(縫底墊變成「下層的顏色」),α 不變。
被蓋住 ⇒ setup 合成位元不變;α 不變 ⇒ 縫覆蓋不變。
python tools/mesh_gen/s4_pad_recolor.py --layers IN --out-layers OUT --setup-slots FR/slots --order a,b,.. --front sleeve_left --mask M.png [--report r.json]"""
import json, argparse, os, shutil, numpy as np, cv2
ap = argparse.ArgumentParser()
for k in ['--layers', '--out-layers', '--setup-slots', '--order', '--front', '--mask']: ap.add_argument(k, required=True)
ap.add_argument('--ymax', type=int, default=110); ap.add_argument('--cmax', type=int, default=35); ap.add_argument('--dilate', type=int, default=0); ap.add_argument('--report'); ap.add_argument('--skip', default='', help='chunk367:找上/下層來源件時跳過這些件(例:choker 夾層暗底墊,直抄其下 sleeve_left 肩膚色)'); ap.add_argument('--target-y', type=float, default=0, help='chunk355 r9:>0 → 原暗色與亮布中位數按比例混到亮度≈此值(兼顧 Swish 縫內暗感與 Arm_Sway 不成暗條)'); ap.add_argument('--mode', default='below', choices=['below', 'front', 'above'], help='above=chunk367:抄 setup 時蓋住它的最上層件(α≥200)同位置 RGB(上層剛性移開後露出的底墊 ≈ 上層原本的樣子,如 hfl 藏在 head 肩頸下的暗髮);below=抄下層 RGB(chunk355 r6:下層同位置也是暗縫 → 無效);front=前件自身鄰近亮布像素中位數填色(r8)')
a = ap.parse_args(); H, W = 898, 460
if os.path.abspath(a.layers) != os.path.abspath(a.out_layers): shutil.copytree(a.layers, a.out_layers, dirs_exist_ok=True)
M = json.load(open(a.out_layers + '/manifest.json')); P = {p['id']: p for p in M['parts']}; p = P[a.front]
im = cv2.imread(a.out_layers + '/' + p['file'], -1); ox, oy = p['offset']; h, w = im.shape[:2]
order = a.order.split(','); i = order.index(a.front)
S = {n: cv2.imread(os.path.join(a.setup_slots, f'setup_{n}.png'), -1) for n in order}
mk = cv2.imread(a.mask, 0) > 0; SK = set(a.skip.split(',')) - {''}
if a.dilate: mk = cv2.dilate(mk.astype(np.uint8), np.ones((2 * a.dilate + 1,) * 2, np.uint8)) > 0
todo = []
rep = {'cand': 0, 'recolored': 0, 'to': {}, 'skip_visible': 0, 'skip_nobelow': 0}
for y, x in zip(*np.nonzero(mk)):
    ly, lx = y - oy, x - ox
    if not (0 <= ly < h and 0 <= lx < w) or im[ly, lx, 3] < 128: continue
    b, g, r = [int(v) for v in im[ly, lx, :3]]; Y = 0.114 * b + 0.587 * g + 0.299 * r
    if Y >= a.ymax or max(b, g, r) - min(b, g, r) >= a.cmax: continue
    rep['cand'] += 1
    if not any(S[n] is not None and S[n][y, x, 3] >= 128 for n in order[i + 1:]): rep['skip_visible'] += 1; continue
    if a.mode == 'above': u = next((n for n in reversed(order[i + 1:]) if S[n] is not None and n not in SK and S[n][y, x, 3] >= 200), None)
    else: u = next((n for n in reversed(order[:i]) if S[n] is not None and n not in SK and S[n][y, x, 3] >= 200), None)
    if u is None: rep['skip_nobelow'] += 1; continue
    if a.mode in ('below', 'above'): im[ly, lx, :3] = S[u][y, x, :3]
    else: todo.append((ly, lx))
    rep['recolored'] += 1; rep['to'][u] = rep['to'].get(u, 0) + 1
if a.mode == 'front' and todo:
    # chunk355 r8:3x3 洋蔥剝皮在袖右緣找不到亮布(r7 退回暗鄰居 → 仍暗);改「半徑漸增內 ≥12 個亮布像素(Y≥ymax、α≥200)之中位數」
    bb, gg, rr = [im[:, :, k].astype(float) for k in range(3)]; Yl = 0.114 * bb + 0.587 * gg + 0.299 * rr
    T = np.zeros((h, w), bool)
    for ly, lx in todo: T[ly, lx] = True
    sy, sx = np.nonzero((im[:, :, 3] >= 200) & ~T & (Yl >= a.ymax)); radii = []
    for ly, lx in todo:
        d = np.hypot(sy - ly, sx - lx)
        for R in (4, 6, 8, 12, 16, 24, 32):
            sel = d <= R
            if sel.sum() >= 12: break
        med = np.median(im[sy[sel], sx[sel], :3], 0); org = im[ly, lx, :3].astype(float)
        if a.target_y > 0:
            yo = Yl[ly, lx]; ym = 0.114 * med[0] + 0.587 * med[1] + 0.299 * med[2]; t = float(np.clip((a.target_y - yo) / max(ym - yo, 1e-3), 0, 1)); med = org + t * (med - org)
        im[ly, lx, :3] = np.clip(med, 0, 255).astype(np.uint8); radii.append(R)
    rep['radius_med'] = float(np.median(radii)); rep['radius_max'] = int(max(radii))
cv2.imwrite(a.out_layers + '/' + p['file'], im)
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
