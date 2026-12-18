# chunk433 (p2):setup 可見 ≥4px 封閉孔 → 「合法縫 vs 切割殘孔」判定
# 特徵(皆對原圖 orig,不看 inpaint 內容):
#   dF  = ΔE(orig 孔內均色, 前件 F 3px 環 orig 均色)     小 → 孔內是 F 的材質(殘孔)
#   dB  = ΔE(orig 孔內均色, 透出件 B 在 F 外 3–10px 的 V 像素 orig 均色)  小 → 孔內是 B 的材質(合法縫)
#   dCO = ΔE(setup 合成, orig) 在孔內                      setup 是否忠實
#   line= 孔 2px 環內 orig L* < 35 的暗線稿比例              高 → 孔被線稿包圍(畫師畫出的開口)
#   elong = 孔主軸長/短軸                                     縫通常細長
# 判定:dF+4 < dB 且 line<.5 → leftover(殘孔,歸 F);dB+4 < dF → seam(合法縫,保留);否則 ambiguous(保留)
# python audit_433/seam_judge.py <layers> [--min 4] [--max 40] [--crops outdir]
import sys, os, json, argparse, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen')
from s4_ridge_ghost import canvas, W0, H0
from s4_crack_reown_fix import order, comp_upto
ap = argparse.ArgumentParser(); ap.add_argument('L'); ap.add_argument('--min', type=int, default=4); ap.add_argument('--max', type=int, default=40)
ap.add_argument('--min-cover', type=float, default=0.75); ap.add_argument('--crops', default=''); ap.add_argument('--json', default=''); ap.add_argument('--orig', default='assets/jiuwei_yanlian_char_crop.png')
ap.add_argument('--spine', default='', help='chunk434 p3:rig json → 真 slot 序(修 433 head 被放到最後的錯);配 --setup-dir 含 rest_*')
ap.add_argument('--setup-dir', default='')
ap.add_argument('--line-px', type=int, default=0, help='chunk435 p4:≤N px 且 line≥.5 的孔(線稿內孔)改用 dF+line-margin<dB → leftover;0 = 433 規則(bit-exact)')
ap.add_argument('--line-margin', type=float, default=12.0)
ap.add_argument('--line-nb', type=int, default=20, help='chunk435:線稿內孔規則要求 B 參照樣本 ≥N(dB=99 無參照時 calib NEG 9/9 假 leftover)')
a = ap.parse_args()
orig = cv2.imread(a.orig)
LAB = cv2.cvtColor(orig, cv2.COLOR_BGR2Lab).astype(float) * [100 / 255, 1, 1] - [0, 128, 128]
man = json.load(open(os.path.join(a.L, 'manifest.json')))
# 真實 Spine 畫序:z=0 底墊件(hair_under*/pocket_under)在最後面(slot 0–3);order() 依 −z 會把它們畫在最前(chunk433 發現)
if a.spine:  # chunk434:真序 + rest_*(setup 真渲染)當作非 manifest 的「件」;setup 無 attachment 的件略過
    from s4_draw_order import spine_slots, comp_stack
    _sj = json.load(open(a.spine)); _pid = {p['id']: p for p in man['parts']}; parts = []; C = {}
    for _n, _att in spine_slots(_sj):
        if not _att: continue
        if _n in _pid: parts.append(_pid[_n]); C[_n] = canvas(a.L, _pid[_n])
        elif a.setup_dir and os.path.exists(os.path.join(a.setup_dir, f'setup_{_n}.png')):
            parts.append({'id': _n, 'rest': True}); C[_n] = cv2.imread(os.path.join(a.setup_dir, f'setup_{_n}.png'), -1)
    full = comp_stack(a.L, [p for p in parts if not p.get('rest')], spine_json=_sj, setup_dir=a.setup_dir or None)
else:  # chunk433 舊版(z=0 全放最後 —— 連 head 也被放到最後,chunk434 發現)
    parts = [p for p in order(man) if p['z'] == 0] + [p for p in order(man) if p['z'] != 0]
    C = {p['id']: canvas(a.L, p) for p in parts}; full = None
ids = [p['id'] for p in parts]
top = np.full((H0, W0), -1, int)
for i, p in enumerate(parts): top[C[p['id']][..., 3] >= 128] = i
if full is None: full = comp_upto(a.L, parts, None)
fa = full[..., 3] >= 250  # 注意:不含 rest_* 殘餘層(manifest 外),只是近似; fa = full[..., 3] >= 250
FL = cv2.cvtColor(np.ascontiguousarray(np.clip(full[..., :3],0,255).astype(np.uint8)), cv2.COLOR_BGR2Lab).astype(float) * [100 / 255, 1, 1] - [0, 128, 128]
de = lambda u, v: float(np.linalg.norm(u - v))
out = []
for i, p in enumerate(parts):
    if p.get('rest'): continue
    c = C[p['id']]; op = c[..., 3] >= 128; x0, y0 = p['offset']; h, w = cv2.imread(os.path.join(a.L, p['file']), -1).shape[:2]
    inb = np.zeros((H0, W0), bool); inb[y0:y0 + h, x0:x0 + w] = True
    n, lb, st, _ = cv2.connectedComponentsWithStats(((~op) & inb).astype(np.uint8), connectivity=4)
    for k in range(1, n):
        if not (a.min <= st[k, 4] <= a.max): continue
        xx, yy, ww, hh = st[k, :4]
        if xx == x0 or yy == y0 or xx + ww == x0 + w or yy + hh == y0 + h: continue
        m = lb == k; d3 = cv2.dilate(m.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; ring = d3 & ~m & op
        r1 = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~m
        if op[r1].mean() < a.min_cover or not fa[m].all(): continue
        if (top[m] > i).any(): continue  # 被更前件蓋 → 不可見
        bi = np.bincount(top[m][top[m] >= 0]).argmax(); B = ids[bi]; cb = C[B][..., 3] >= 128
        # B 的材質樣本:F 外、B 不透明、setup 頂層就是 B、距孔 ≤ 24px
        near = cv2.dilate(m.astype(np.uint8), np.ones((49, 49), np.uint8)) > 0
        bs = near & cb & ~op & (top == bi) & ~(cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        o_h = LAB[m].mean(0); o_f = LAB[ring].mean(0); o_b = LAB[bs].mean(0) if bs.sum() >= 5 else None
        dF = de(o_h, o_f); dB = de(o_h, o_b) if o_b is not None else 99.0
        dCO = float(np.linalg.norm(FL[m] - LAB[m], axis=1).mean())
        line = float((LAB[r1 & op][:, 0] < 35).mean()) if (r1 & op).any() else 0
        yx = np.argwhere(m).astype(float); ev = np.linalg.eigvalsh(np.cov(yx.T) + 1e-3 * np.eye(2)) if len(yx) > 2 else [1, 1]
        el = float(np.sqrt(ev[-1] / max(ev[0], 1e-3)))
        v = 'leftover' if (dF + 4 < dB and line < .5) else ('seam' if dB + 4 < dF else 'ambiguous')
        if a.line_px and st[k, 4] <= a.line_px and line >= .5 and v == 'ambiguous' and bs.sum() >= a.line_nb and dF + a.line_margin < dB: v = 'leftover'  # chunk435 線稿內孔
        r = dict(part=p['id'], xy=[int(xx), int(yy)], px=int(st[k, 4]), shows=B, nB=int(bs.sum()), dF=round(dF, 1), dB=round(dB, 1), dCO=round(dCO, 1), line=round(line, 2), elong=round(el, 1), verdict=v)
        out.append(r); print(r)
        if a.crops:
            os.makedirs(a.crops, exist_ok=True); cx, cy = int(xx + ww / 2), int(yy + hh / 2); R = 16
            ys, xs = slice(max(0, cy - R), cy + R), slice(max(0, cx - R), cx + R)
            o = orig[ys, xs]; f = np.clip(full[ys, xs, :3], 0, 255).astype(np.uint8); mk = f.copy(); mk[m[ys, xs]] = (255, 0, 255)
            sheet = np.hstack([cv2.resize(t, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST) for t in (o, f, mk)])
            cv2.imwrite(os.path.join(a.crops, f"{p['id']}_{xx}_{yy}.png"), sheet)
print('n', len(out), {v: sum(o['verdict'] == v for o in out) for v in ('leftover', 'seam', 'ambiguous')})
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
