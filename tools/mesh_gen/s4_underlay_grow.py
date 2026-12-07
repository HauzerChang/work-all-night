"""S4 chunk371:底墊件依「實測曝光足跡」外擴(AC3s 長期 ❌ cluster A:tails_mass 擺走處超出 hair_under 範圍)。
G = dilate(∪ 各動畫各幀 AC3s 接縫遮罩, r) ∩ roi ∩ (setup 被 part 之上各件 α≥250 蓋住) − part 已 α≥128。
G 內 α=255、RGB = Telea(以 part 既有 α≥64 像素為源;--no-pink 排除粉);外圍 --feather px 線性淡出(仍限 setup 已蓋處)。
畫布自動擴大(manifest offset/size 同步)。setup 合成不變(只動被上層完全蓋住處)。
python tools/mesh_gen/s4_underlay_grow.py --layers L --out L2 --part hair_under --setup-slots <fr/slots> --order a,b,.. \
   --seams W/Idle/fr,W/Head_Tilt/fr,.. --roi x0,y0,x1,y1 [--r 3] [--feather 3] [--no-pink]"""
import argparse, json, os, shutil, cv2, numpy as np
ap = argparse.ArgumentParser()
for k in ['--layers', '--out', '--part', '--setup-slots', '--order', '--seams', '--roi']: ap.add_argument(k, required=True)
ap.add_argument('--r', type=int, default=3); ap.add_argument('--feather', type=int, default=3)
ap.add_argument('--no-pink', action='store_true'); ap.add_argument('--verts', default=None, help='逗號列 vertex_dump json(與 --seams 同序、同幀數;含 part 的 region 四角):每幀接縫遮罩經「part 該幀世界四角→setup 四角」逆仿射搬回 setup 座標再聯集(底墊綁骨會動,世界座標≠setup 座標)'); ap.add_argument('--report', default=None); a = ap.parse_args()
if os.path.abspath(a.out) != os.path.abspath(a.layers):
    shutil.rmtree(a.out, ignore_errors=True); shutil.copytree(a.layers, a.out)
m = json.load(open(os.path.join(a.out, 'manifest.json'))); W, H = m['size']
P = next(q for q in m['parts'] if q['id'] == a.part); fp = os.path.join(a.out, P['file'])
im = cv2.imread(fp, -1); ox, oy = P['offset']; h, w = im.shape[:2]
F = np.zeros((H, W, 4), np.uint8); F[oy:oy + h, ox:ox + w] = im
order = a.order.split(','); above = order[order.index(a.part) + 1:]
cov = np.zeros((H, W), bool)
for s in above:
    q = os.path.join(a.setup_slots, f'setup_{s}.png')
    if os.path.exists(q): cov |= cv2.imread(q, -1)[:, :, 3] >= 250
U = np.zeros((H, W), bool); nfr = 0
VS = a.verts.split(',') if a.verts else [None] * len(a.seams.split(','))
SC = np.float32([[ox, oy + h], [ox, oy], [ox + w, oy], [ox + w, oy + h]])   # uv [0,1,0,0,1,0,1,1] 順序
for d, vj in zip(a.seams.split(','), VS):
    M = np.load(os.path.join(d, 'seam_masks.npz'))['m']; nfr += len(M)
    if vj is None: U |= M.any(0); continue
    FR = json.load(open(vj))['slots'][a.part]['frames']; assert len(FR) == len(M), (vj, len(FR), len(M))
    for fi, mk in enumerate(M):
        if not mk.any() or FR[fi] is None: continue
        C = np.float32(FR[fi]).reshape(4, 2); C = np.c_[C[:, 0] + W / 2, H - C[:, 1]].astype(np.float32)
        A = cv2.getAffineTransform(C[:3], SC[:3])
        U |= cv2.warpAffine(mk.astype(np.uint8), A, (W, H), flags=cv2.INTER_NEAREST) > 0
x0, y0, x1, y1 = map(int, a.roi.split(',')); roi = np.zeros((H, W), bool); roi[y0:y1, x0:x1] = True
k = np.ones((2 * a.r + 1,) * 2, np.uint8)
G = (cv2.dilate((U & roi).astype(np.uint8), k) > 0) & roi & cov & (F[:, :, 3] < 128)
# Telea 色
src_ok = F[:, :, 3] >= 64
if a.no_pink:
    R, B = F[:, :, 2].astype(int), F[:, :, 0].astype(int); src_ok &= ~(R - B > 15)
band = cv2.dilate(G.astype(np.uint8), np.ones((2 * a.feather + 3,) * 2, np.uint8)) > 0
unk = (band | G) & ~src_ok
col = cv2.inpaint(np.where(src_ok[..., None], F[:, :, :3], 0).astype(np.uint8), unk.astype(np.uint8), 7, cv2.INPAINT_TELEA)
out = F.copy()
dist = cv2.distanceTransform((~G).astype(np.uint8), cv2.DIST_L2, 3)
fa = np.zeros((H, W), np.float32); fa[G] = 255
if a.feather > 0:
    fe = (dist > 0) & (dist <= a.feather) & cov; fa[fe] = 255 * (1 - dist[fe] / (a.feather + 1))
sel = fa > out[:, :, 3]
out[sel, 3] = fa[sel].astype(np.uint8); recol = sel & (F[:, :, 3] < 64); out[recol, :3] = col[recol]
ys, xs = np.where(out[:, :, 3] > 0); nx0, ny0, nx1, ny1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
cv2.imwrite(fp, out[ny0:ny1, nx0:nx1]); P['offset'] = [int(nx0), int(ny0)]; P['size'] = [int(nx1 - nx0), int(ny1 - ny0)]
P['notes'] = P.get('notes', '') + f' | chunk371 grow r={a.r} feather={a.feather} G={int(G.sum())}'
json.dump(m, open(os.path.join(a.out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
rep = {'part': a.part, 'seam_union_px': int((U & roi).sum()), 'frames': nfr, 'G_px': int(G.sum()), 'feather_px': int((sel & ~G).sum()),
       'uncovered_skipped': int(((cv2.dilate((U & roi).astype(np.uint8), k) > 0) & roi & ~cov).sum()), 'bbox_old': [ox, oy, w, h], 'bbox_new': P['offset'] + P['size']}
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep))
