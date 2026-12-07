"""S4 chunk368:袖面碎斑修補(AC12s 對應修法)。
python tools/mesh_gen/s4_speck_fill.py --layers IN --out OUT --setup-slots <fr/slots> --order a,b,..(back→front) [--slot sleeve_left] [--owner hair_main]
    [--island 60] [--foot 7] [--ov 0.5] [--roi x0,y0,x1,y1] [--no-move] [--no-fill] [--src assets/jiuwei_yanlian_char_crop.png]
(1) move:owner 件 α≥128 小連通塊(<island)與 close_foot(slot) 重疊比 ≥ov → 搬進 slot(RGB=原圖、α=255),owner 該塊(含 1px AA 環 α>0)清 0。
(2) fill:slot 封閉針孔(透明 4 連通塊 <island)且 setup 時被上層件(order 中 slot 之後)α≥128 蓋住 → slot 用自身 Telea(r3)補、α=255。
    setup 看得見的封閉孔(袖褶縫露下層尾巴)= 設計透空,不動。
setup 不變性:(1) 搬入像素原本就是 owner 顯示原圖色,搬後由 slot 顯示同色;(2) 只補 setup 被蓋住處 → setup 合成理論差 0(AA 環除外)。"""
import json, os, shutil, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--setup-slots', required=True); ap.add_argument('--order', required=True)
ap.add_argument('--slot', default='sleeve_left'); ap.add_argument('--owner', default='hair_main')
ap.add_argument('--island', type=int, default=60); ap.add_argument('--foot', type=int, default=7); ap.add_argument('--ov', type=float, default=0.5); ap.add_argument('--foot-holes', type=int, default=0, help='r2:足跡併入 < N px 的封閉針孔')
ap.add_argument('--roi'); ap.add_argument('--no-move', action='store_true'); ap.add_argument('--no-fill', action='store_true')
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png'); ap.add_argument('--report')
a = ap.parse_args(); H, W = 898, 460
if os.path.abspath(a.layers) != os.path.abspath(a.out): shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
M = json.load(open(a.out + '/manifest.json'))
def full(pid):
    P = next(p for p in M['parts'] if p['id'] == pid); im = cv2.imread(a.out + '/' + P['file'], -1); x, y = P['offset']; h, w = im.shape[:2]
    F = np.zeros((H, W, 4), np.uint8); F[y:y + h, x:x + w] = im; return P, F
def save(P, F):
    ys, xs = np.nonzero(F[:, :, 3]); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    P['offset'] = [int(bx0), int(by0)]; P['size'] = [int(bx1 - bx0), int(by1 - by0)]; cv2.imwrite(a.out + '/' + P['file'], F[by0:by1, bx0:bx1])
roi = np.ones((H, W), bool)
if a.roi: x0, y0, x1, y1 = map(int, a.roi.split(',')); roi[:] = False; roi[y0:y1, x0:x1] = True
src = cv2.imread(a.src)[:, :, :3]
PS, FS = full(a.slot); PO, FO = full(a.owner); rep = {'slot': a.slot, 'owner': a.owner}
S = FS[..., 3] >= 128
if not a.no_move:
    O = FO[..., 3] >= 128; foot = cv2.morphologyEx(S.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.foot, a.foot))) > 0
    if a.foot_holes:  # r2:封閉針孔(透明 4 連通塊 < foot_holes px)併入足跡 —— 9x9 碎塊正好坐在 54px 針孔上,close7 補不起來
        nb0, lb0, sb0, _ = cv2.connectedComponentsWithStats((~S).astype(np.uint8), connectivity=4); foot |= np.isin(lb0, [i for i in range(1, nb0) if sb0[i, 4] < a.foot_holes])
    nc, lc, st, _ = cv2.connectedComponentsWithStats(O.astype(np.uint8), connectivity=8)
    ids = [i for i in range(1, nc) if st[i, 4] < a.island and (foot & (lc == i)).sum() >= a.ov * st[i, 4] and roi[lc == i].all()]
    mv = np.isin(lc, ids); FS[mv, :3] = src[mv]; FS[mv, 3] = 255
    aa = (cv2.dilate(mv.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~O & (FO[..., 3] > 0)
    FO[mv | aa] = 0; rep['moved_islands'] = len(ids); rep['moved_px'] = int(mv.sum()); rep['aa_cleared'] = int(aa.sum()); CL = mv | aa
    S = FS[..., 3] >= 128
if not a.no_fill:
    order = a.order.split(','); up = np.zeros((H, W), bool)
    for n in order[order.index(a.slot) + 1:]:
        u = cv2.imread(os.path.join(a.setup_slots, f'setup_{n}.png'), -1)
        if u is not None: up |= u[:, :, 3] >= 128
    if not a.no_move: up &= ~CL  # 剛被清掉的碎塊不再算遮
    nb, lb, sb, _ = cv2.connectedComponentsWithStats((~S).astype(np.uint8), connectivity=4)
    hole = np.isin(lb, [i for i in range(1, nb) if sb[i, 4] < a.island]) & roi
    nh, lh = cv2.connectedComponents(hole.astype(np.uint8), connectivity=4)
    fill = np.zeros((H, W), bool)
    for i in range(1, nh):
        c = lh == i
        if up[c].all(): fill |= c
    ip = cv2.inpaint(np.ascontiguousarray(FS[..., :3]), (fill * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA)
    FS[fill, :3] = ip[fill]; FS[fill, 3] = 255; rep['filled_px'] = int(fill.sum()); rep['visible_holes_kept_px'] = int((hole & ~fill).sum())
save(PS, FS); save(PO, FO); json.dump(M, open(a.out + '/manifest.json', 'w'), indent=1)
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
