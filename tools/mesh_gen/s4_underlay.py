"""S4 chunk358:上層件「被改歸搬走像素」留下的凹口 → 另建底墊件(draw order 在下層件之下)。
情境:r1 把粉尾尖從 hair_main(上)搬到 tails_mass(下);hair_main 該處成凹口,尾巴擺走 → 透底(AC9c 抓到)。
不能直接 inpaint hair_main:會在 setup 蓋住尾尖。→ 新件 NN_<name>.png = from 件 Telea 補凹口(+ring),由 build_v2 cfg 'underlay' 插在 below 件之下。
python tools/mesh_gen/s4_underlay.py --layers L --out L2 --from hair_main --cover tails_mass --roi x0,y0,x1,y1 --name hair_under [--k 15] [--ring 2] [--r 5]"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--layers', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--from', dest='frm', required=True); ap.add_argument('--cover', required=True); ap.add_argument('--roi', required=True)
ap.add_argument('--name', required=True); ap.add_argument('--k', type=int, default=15); ap.add_argument('--ring', type=int, default=2)
ap.add_argument('--r', type=int, default=5); ap.add_argument('--src-maxL', type=float, default=0, help='chunk360:>0 時 Telea 源排除 Lab L>此值的亮像素(臂旁亮髮絲 → 底墊淡紫灰,擺開成亮輪廓線)'); ap.add_argument('--z', type=int, default=0); ap.add_argument('--feather', type=float, default=0, help='>0:α 依距 from 不透明區 線性淡出(px),避免底墊成「留在原地的殘影」'); ap.add_argument('--no-pink', action='store_true', help='Telea 源排除粉色(R−B>15)像素'); ap.add_argument('--solid', type=float, default=0, help='chunk359:配 --feather:距 from 不透明 ≤solid px 全實,之後 feather px 淡出'); ap.add_argument('--fill-all', action='store_true', help='chunk359:大凹口 —— Telea 遮罩含 reg 外擴 12px 內所有 from 透明像素(否則透明黑 RGB 被當已知源 → 黑芯)'); ap.add_argument('--old', help='改歸前 layers:凹口 = old from α − 現 from α(實際被搬走)'); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.out, 'manifest.json'))); W, H = m['size']
def full(pid):
    p = next(q for q in m['parts'] if q['id'] == pid); im = cv2.imread(os.path.join(a.out, p['file']), -1)
    c = np.zeros((H, W, 4), np.uint8); ox, oy = p['offset']; h, w = im.shape[:2]; c[oy:oy + h, ox:ox + w] = im; return c
F = full(a.frm); C = full(a.cover); x0, y0, x1, y1 = map(int, a.roi.split(','))
A = (F[:, :, 3] >= 128).astype(np.uint8)
notch = (cv2.morphologyEx(A, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.k, a.k))) > 0) & (A == 0)
roi = np.zeros_like(notch); roi[y0:y1, x0:x1] = True
if a.old:
    o = json.load(open(os.path.join(a.old, 'manifest.json'))); p = next(q for q in o['parts'] if q['id'] == a.frm)
    im = cv2.imread(os.path.join(a.old, p['file']), -1); Ao = np.zeros((H, W), bool); ox, oy = p['offset']; h, w = im.shape[:2]
    Ao[oy:oy + h, ox:ox + w] = im[:, :, 3] >= 128; notch = Ao & (A == 0)
notch &= roi & (C[:, :, 3] >= 128)   # 只補 setup 被下層件蓋住的凹口(=被搬走處)
reg = cv2.dilate(notch.astype(np.uint8), np.ones((2 * a.ring + 1,) * 2, np.uint8)) > 0
reg &= (C[:, :, 3] >= 250) | (F[:, :, 3] >= 250)   # setup 必須被 from/cover 完全蓋住(否則改 setup)
src = F[:, :, :3].copy(); badm = reg & (A == 0)
if a.no_pink:
    R, B = src[:, :, 2].astype(int), src[:, :, 0].astype(int); badm |= (A > 0) & (R - B > 15) & roi
if a.src_maxL > 0:
    Lc = cv2.cvtColor(np.ascontiguousarray(src), cv2.COLOR_BGR2LAB)[:, :, 0].astype(float)
    badm |= (cv2.dilate(reg.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0) & (Lc > a.src_maxL)
if a.fill_all: badm |= (cv2.dilate(reg.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0) & (A == 0)
bad = badm.astype(np.uint8) * 255
fill = cv2.inpaint(src, bad, a.r, cv2.INPAINT_TELEA)
U = np.zeros((H, W, 4), np.uint8); U[reg, :3] = fill[reg]; U[reg, 3] = 255
if a.feather > 0:
    d = cv2.distanceTransform((A == 0).astype(np.uint8), cv2.DIST_L2, 5)
    U[:, :, 3] = np.where(reg, np.clip(255 * (1 - (d - 1 - a.solid) / a.feather), 0, 255), 0).astype(np.uint8)
ys, xs = np.nonzero(reg); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
fn = f"{len(m['parts']):02d}_{a.name}.png"; cv2.imwrite(os.path.join(a.out, fn), U[by0:by1, bx0:bx1])
m['parts'] = [q for q in m['parts'] if q['id'] != a.name] + [dict(name=a.name, id=a.name, z=a.z, opacity=255, offset=[int(bx0), int(by0)],
              size=[int(bx1 - bx0), int(by1 - by0)], file=fn, notes=f's4_underlay: {a.frm} 凹口(被 {a.cover} 蓋處)Telea 底墊 roi={a.roi}')]
json.dump(m, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(dict(name=a.name, notch=int(notch.sum()), px=int(reg.sum()), bbox=[int(bx0), int(by0), int(bx1), int(by1)])))
