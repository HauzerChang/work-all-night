"""S4 chunk369:異件碎塊歸位(AC12s 全對推廣,s4_speck_fill 的通用版)。
python tools/mesh_gen/s4_foreign_island.py --layers IN --out OUT --setup-slots <fr/slots> --order a,b,..(back→front)
    [--island 60] [--ring 11] [--body 31] [--dmin 0] [--skip a,b] [--src assets/jiuwei_yanlian_char_crop.png] [--report R] [--dry]
對每個 manifest 件 O 的 8 連通小島(α≥128、<island px):
  S   = O 之下、足跡(close7 ∪ <120px 封閉孔)覆蓋小島 ≥50% 的最上層件(用 setup 逐件渲染判;S 不在 manifest(rest_*)→ 跳過、只報告)
  dS  = 小島原圖 Lab 均值 vs S 在小島外 ring 內像素均值;dO = vs O 大塊(≥island)在 body 窗內均值(無則 -1)
  foreign = dO<0 或 dS<margin·dO(預設 0.8;顏色更像底下那件 = 切錯件的碎塊)→ 搬進 S(O over S 合成:rgb/α 依 O 原像素疊在 S 原像素上,setup 合成不變),O 該塊 + 1px AA 環清 0。
setup 不變性:O 與 S 間若無其他件蓋該處,O-over-S 合成與原本兩層疊合相同(AA 環清除除外)。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--setup-slots', required=True); ap.add_argument('--order', required=True)
ap.add_argument('--island', type=int, default=60); ap.add_argument('--ring', type=int, default=11); ap.add_argument('--body', type=int, default=31)
ap.add_argument('--dmin', type=float, default=0); ap.add_argument('--margin', type=float, default=0.8, help='foreign:dS < margin·dO'); ap.add_argument('--skip', default=''); ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
ap.add_argument('--report'); ap.add_argument('--dry', action='store_true')
ap.add_argument('--gate-key', help='chunk382:把布林閘寫進 report(例 AC12g / AC12g_r;否則 s4_gate_table 看不到,v41–v43 149px 回歸漏掉)'); ap.add_argument('--gate-max', type=int, default=4)
ap.add_argument('--rest-in', help='chunk373:rest_fg 全幅圖;給了就把 S=rest_* 的碎塊也歸位到 rest_fg(O over rest)'); ap.add_argument('--rest-out'); ap.add_argument('--iters', type=int, default=4)
a = ap.parse_args(); H, W = 898, 460
if not a.dry and os.path.abspath(a.layers) != os.path.abspath(a.out): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
base = a.layers if a.dry else a.out
M = json.load(open(base + '/manifest.json')); ids = {p['id'] for p in M['parts']}
def full(pid):
    P = next(p for p in M['parts'] if p['id'] == pid); im = cv2.imread(base + '/' + P['file'], -1); x, y = P['offset']; h, w = im.shape[:2]
    F = np.zeros((H, W, 4), np.uint8); F[y:y + h, x:x + w] = im; return P, F
def save(P, F):
    ys, xs = np.nonzero(F[:, :, 3]); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    P['offset'] = [int(bx0), int(by0)]; P['size'] = [int(bx1 - bx0), int(by1 - by0)]; cv2.imwrite(a.out + '/' + P['file'], F[by0:by1, bx0:bx1])
order = a.order.split(','); skip = set(filter(None, a.skip.split(',')))
src = cv2.imread(a.src)[:, :, :3]; LAB = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(float)
SA = {}
for n in order:
    u = cv2.imread(os.path.join(a.setup_slots, f'setup_{n}.png'), -1)
    if u is not None: SA[n] = u[:, :, 3] >= 128
K7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)); FOOT = {}
def foot(n):
    m = SA[n]; nb, lb, sb, _ = cv2.connectedComponentsWithStats((~m).astype(np.uint8), connectivity=4)
    FOOT[n] = (cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, K7) > 0) | np.isin(lb, [i for i in range(1, nb) if sb[i, 4] < 120])
for n in SA: foot(n)
F = {pid: full(pid) for pid in ids}
if a.rest_in:  # chunk373:rest_* 共用一張 rest_fg(898×460 全幅),所有 rest_* S 指同一陣列
    RF = cv2.imread(a.rest_in, -1).copy(); _RP = {'id': '_rest'}
    for n in order:
        if n.startswith('rest_'): F[n] = (_RP, RF)
moves = []; skipped = []; done = set()
for it in range(a.iters):  # chunk369:迭代到不動點(同一碎塊上下兩件重疊時,下件搬走後上件的 S 變成更下層)
  nm = len(moves); skipped = []
  for O in [n for n in order if n in ids and n not in skip]:
      P, FO = F[O]; Om = FO[..., 3] >= 128
      nc, lc, st, cen = cv2.connectedComponentsWithStats(Om.astype(np.uint8), connectivity=8)
      big = np.isin(lc, [i for i in range(1, nc) if st[i, 4] >= a.island]); dt = cv2.distanceTransform((~big).astype(np.uint8), cv2.DIST_L2, 3)
      for i in range(1, nc):
          if st[i, 4] >= a.island: continue
          m = lc == i; S = None
          for n in reversed(order[:order.index(O)]):
              if n in FOOT and (FOOT[n] & m).sum() >= 0.5 * st[i, 4]: S = n; break
          if S is None: continue
          ring = (cv2.dilate(m.astype(np.uint8), np.ones((a.ring, a.ring), np.uint8)) > 0) & ~m & SA[S]
          bw = (cv2.dilate(m.astype(np.uint8), np.ones((a.body, a.body), np.uint8)) > 0) & big
          c = LAB[m].mean(0); dS = float(np.linalg.norm(LAB[ring].mean(0) - c)) if ring.any() else 1e9
          dO = float(np.linalg.norm(LAB[bw].mean(0) - c)) if bw.any() else -1
          d = float(dt[m].min()); rec = dict(O=O, S=S, area=int(st[i, 4]), cx=int(cen[i][0]), cy=int(cen[i][1]), dist=round(d, 1), dS=round(dS, 1), dO=round(dO, 1))
          if not ((dO < 0 or dS < a.margin * dO) and d >= a.dmin): continue
          if (S not in ids and not (a.rest_in and S.startswith('rest_'))) or S in skip: skipped.append(rec); continue
          key = (rec['O'], rec['cx'], rec['cy'], rec['area'])
          if key in done: continue
          done.add(key); rec['iter'] = it; moves.append((rec, m))
  for rec, m in moves[nm:]:
    if rec['O'] in SA: SA[rec['O']] = SA[rec['O']] & ~m; foot(rec['O'])  # chunk373:O 失去碎塊後足跡也要重算(否則上層碎塊仍判 S=O,v35 r1 剩 sash_train 1px)
    SA[rec['S']] = SA[rec['S']] | m; foot(rec['S'])
  if len(moves) == nm: break
if not a.dry:
    for rec, m in moves:
        _, FS = F[rec['S']]; _, FO = F[rec['O']]
        ao = FO[m, 3:4] / 255.; as_ = FS[m, 3:4] / 255.; aout = ao + as_ * (1 - ao)  # r5:O over S(保 setup 合成不變;r4 直接 α=255 → O 半透明小島 setup 差 64px)
        FS[m, :3] = np.clip((FO[m, :3] * ao + FS[m, :3] * as_ * (1 - ao)) / np.maximum(aout, 1e-6), 0, 255).astype(np.uint8); FS[m, 3] = np.round(aout[:, 0] * 255).astype(np.uint8)
        aa = (cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~(FO[..., 3] >= 128) & (FO[..., 3] > 0) & ~m
        FO[m | aa] = 0; rec['aa'] = int(aa.sum())
    touched = {r['S'] for r, _ in moves} | {r['O'] for r, _ in moves}
    for pid in touched:
        if pid.startswith('rest_') and pid not in ids: continue
        save(*F[pid])
    if a.rest_in and a.rest_out: cv2.imwrite(a.rest_out, RF)
    json.dump(M, open(a.out + '/manifest.json', 'w'), indent=1)
rep = {'moved': [r for r, _ in moves], 'moved_px': sum(r['area'] for r, _ in moves), 'skipped_non_manifest': skipped}
if a.gate_key: rep[a.gate_key] = rep['moved_px'] <= a.gate_max
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps({'n_moved': len(moves), 'moved_px': rep['moved_px'], 'n_skipped': len(skipped), 'skipped_px': sum(r['area'] for r in skipped)}))
try:
    for r, _ in moves: print('  mv', r)
    for r in skipped: print('  skip', r)
except BrokenPipeError: pass
