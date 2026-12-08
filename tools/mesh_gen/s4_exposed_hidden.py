"""S4 chunk343:哪些「隱藏補圖」像素在動畫中真的被看見(exposure map)。
python tools/mesh_gen/s4_exposed_hidden.py <layers_dir> <spine_dir> <verts_all.json> <fr_dir> --slot tails_mass --out exp.npz [--png exp.png]
方法:slot 貼圖像素(setup 位置 = 圖層原位,1:1)經其 mesh 三角形 affine 前向映射到每幀畫面位置;
      若該畫面位置「沒有被其他 slot 不透明(α≥128)蓋住」→ 該貼圖像素在此幀可見。
      hidden = 貼圖 α≥128 且 setup 時被前件(manifest z 較小)蓋住;exposed_hidden = hidden ∩ 任一幀可見。
輸出 npz:hidden, exposed(全畫布 H×W bool)、count(被看見的幀數);印 {hidden, exposed, frames}。
這是 AC5t(紋理閘)與 patch 補圖的作用範圍:只需讓「真的會被看到」的隱藏區有正確紋理。
chunk375 修:遮擋只算 draw order 在本件之上的 slot(舊版連底墊 hair_under2 等也算 → 底墊上方的曝光被漏算;--legacy-cover 可重現舊值)。"""
import json, sys, os, glob, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('layers'); ap.add_argument('spine'); ap.add_argument('verts'); ap.add_argument('fr')
ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--out', required=True); ap.add_argument('--png')
ap.add_argument('--legacy-cover', action='store_true', help='chunk375 前行為:所有其他 slot 都算遮擋(含 draw order 在下的底墊 hair_under*/rest_tails_r → 低估曝光)')
ap.add_argument('--alpha-crack', type=int, default=0, help='chunk376:>0 → 另追蹤 α 裂縫像素(close_K(α)−α>30、close≥200、α<128;舊版只看 α≥128 → 裂縫透底暗線是盲區),輸出 crack/crack_exposed')
ap.add_argument('--setup-slots', help='chunk352:slot 不在 manifest(rest_* region)時,α 取 <dir>/setup_<slot>.png,前件 = draw order 在其之上的 setup_*.png')
a = ap.parse_args(); W0, H0 = 460, 898
m = json.load(open(os.path.join(a.layers, 'manifest.json'))); full = {}
for p in m['parts']:
    im = cv2.imread(os.path.join(a.layers, p['file']), -1); x, y = p['offset']; h, w = im.shape[:2]
    c = np.zeros((H0, W0), np.uint8); c[y:y + h, x:x + w] = im[:, :, 3]; full[p['id']] = c >= 128
sk = json.load(open(os.path.join(a.spine, 'jiuwei.json'))); V = json.load(open(a.verts))['slots'][a.slot]
if any(p['id'] == a.slot for p in m['parts']):
    P0 = next(p for p in m['parts'] if p['id'] == a.slot)
    front = np.zeros((H0, W0), bool)
    for q in m['parts']:
        if q['z'] < P0['z']: front |= full[q['id']]
    al = full[a.slot]
else:  # chunk352:rest_* 等不在 manifest 的件
    order = [s['name'] for s in sk['slots']]; ld = lambda n: cv2.imread(os.path.join(a.setup_slots, f'setup_{n}.png'), -1)
    al = ld(a.slot)[:, :, 3] >= 128; front = np.zeros((H0, W0), bool)
    for n in order[order.index(a.slot) + 1:]:
        im = ld(n)
        if im is not None: front |= im[:, :, 3] >= 128
hidden = al & front
crk = np.zeros((H0, W0), bool)
if a.alpha_crack:
    if any(p['id'] == a.slot for p in m['parts']):
        _P = next(p for p in m['parts'] if p['id'] == a.slot); _im = cv2.imread(os.path.join(a.layers, _P['file']), -1)
        A8 = np.zeros((H0, W0), np.uint8); A8[_P['offset'][1]:_P['offset'][1] + _im.shape[0], _P['offset'][0]:_P['offset'][0] + _im.shape[1]] = _im[:, :, 3]
        Ac = cv2.morphologyEx(A8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (a.alpha_crack, a.alpha_crack)))
        crk = (Ac.astype(int) - A8 > 30) & (Ac >= 200) & (A8 < 128)
att = sk['skins'][0]['attachments'][a.slot][a.slot]; names = [b['name'] for b in sk['bones']]; wb = {}
for b in sk['bones']:
    px, py = wb.get(b.get('parent'), (0, 0)); wb[b['name']] = (px + b.get('x', 0), py + b.get('y', 0))
sb = next(s['bone'] for s in sk['slots'] if s['name'] == a.slot)
if V['type'] == 'region':  # chunk352:region = 4 角(uv 0,1/0,0/1,0/1,1 → 左下/左上/右上/右下,y 朝上),rotation 0
    assert not att.get('rotation'), 'region rotation 未支援'
    cx, cy = att.get('x', 0) + wb[sb][0], att.get('y', 0) + wb[sb][1]; hw, hh = att['width'] * att.get('scaleX', 1) / 2, att['height'] * att.get('scaleY', 1) / 2
    S = np.array([[cx - hw, cy - hh], [cx - hw, cy + hh], [cx + hw, cy + hh], [cx + hw, cy - hh]]); T = np.array([[0, 1, 2], [2, 3, 0]])
    vv = []
else:
    assert V['type'] == 'mesh'; T = np.array(att['triangles']).reshape(-1, 3); vv = att['vertices']
if V['type'] == 'region': pass
elif len(vv) == len(att['uvs']): S = np.array(vv, float).reshape(-1, 2) + wb[sb]
else:
    S = []; i = 0
    while i < len(vv):
        n = vv[i]; i += 1; acc = np.zeros(2)
        for k in range(n):
            bi, bx, by, wt = vv[i:i + 4]; i += 4; acc += wt * (np.array(wb[names[int(bi)]]) + [bx, by])
        S.append(acc)
    S = np.array(S)
S = np.c_[S[:, 0] + W0 / 2, H0 - S[:, 1]]
# setup 空間三角形 id 圖
tid = np.full((H0, W0), -1, np.int32)
for k, t in enumerate(T): cv2.fillPoly(tid, [np.round(S[t] * 16).astype(np.int32)], int(k), lineType=cv2.LINE_8, shift=4)
ys, xs = np.nonzero((al | crk) & (tid >= 0)); tk = tid[ys, xs]; pts = np.c_[xs + 0.5, ys + 0.5, np.ones(len(xs))]
# 每三角 setup→frame affine
Sa = np.concatenate([S[T], np.ones((len(T), 3, 1))], 2)  # (n,3,3) rows [x,y,1]
# chunk375:只有 draw order 在本件之上的 slot 才遮擋(底墊在下面,不能「蓋住」本件)
_ord = [s['name'] for s in sk['slots']]; above = set(_ord[_ord.index(a.slot) + 1:])
count = np.zeros((H0, W0), np.int32); nf = len(V['frames'])
for f in range(nf):
    fr = V['frames'][f]
    if fr is None: continue
    P = np.array(fr, float).reshape(-1, 2); P = np.c_[P[:, 0] + W0 / 2, H0 - P[:, 1]]
    A = np.linalg.solve(Sa, P[T])  # (n,3,2): [x,y,1]@A = P
    q = np.einsum('ij,ijk->ik', pts, A[tk]); qi = np.floor(q).astype(int)
    ok = (qi[:, 0] >= 0) & (qi[:, 0] < W0) & (qi[:, 1] >= 0) & (qi[:, 1] < H0)
    cover = np.zeros((H0, W0), bool)
    for g in glob.glob(os.path.join(a.fr, 'slots', f'f{f:02d}_*.png')):
        nm = os.path.basename(g)[4:-4]
        if nm != a.slot and (a.legacy_cover or nm in above): cover |= cv2.imread(g, -1)[:, :, 3] >= 128
    vis = np.zeros(len(xs), bool); vis[ok] = ~cover[qi[ok, 1], qi[ok, 0]]
    count[ys[vis], xs[vis]] += 1
exposed = hidden & (count > 0)
crack_exposed = crk & front & (count > 0)
np.savez_compressed(a.out, hidden=hidden, exposed=exposed, count=count, crack=crk, crack_exposed=crack_exposed)
if a.png:
    v = np.zeros((H0, W0, 3), np.uint8); v[al] = 60; v[hidden] = (0, 0, 140); v[exposed] = (0, 255, 255); cv2.imwrite(a.png, v)
print(json.dumps({'slot': a.slot, 'hidden': int(hidden.sum()), 'exposed': int(exposed.sum()), 'frames': nf,
                  'visible_any': int((al & (count > 0)).sum()), 'alpha': int(al.sum()), 'crack': int(crk.sum()), 'crack_exposed': int(crack_exposed.sum()), 'crack_seen_unhidden': int((crk & ~front & (count > 0)).sum())}))
