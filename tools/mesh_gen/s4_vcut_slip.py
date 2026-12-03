"""S4 chunk348:垂直切線滑移量測(AC11v,幾何精確版)—— 兩層 rest 在 x≈330 硬切(rest_torso 綁 chest / rest_sleeve_r 綁 arm_r),
上層相對下層位移 → 切線兩側紋理錯位(吊牌左側紅袍跟手臂走)。
python tools/mesh_gen/s4_vcut_slip.py <spine_dir> <verts_all.json> [--x 330,334,338] [--y 233:512:4] [--left rest_torso] [--right rest_sleeve_r] [--json J]
用 s4_rig_vertex_dump.js 的每幀世界頂點:region = 4 角雙線性、mesh = setup 三角形重心插值,求影像點 p 在兩層的位移 D_L(p)、D_R(p),
slip = |D_R − D_L|(px,兩層都覆蓋 p 才算)。setup 必為 0(負對照);AC11v:slip_max ≤ --thr(預設 0.5px,約半像素 = 紋理不可見錯位)。
(影像 phaseCorrelate 版在剛體層對照就有 1.67px 雜訊,棄。)"""
import json, argparse, os, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('spine'); ap.add_argument('verts')
ap.add_argument('--x', default='330,334,338'); ap.add_argument('--y', default='233:512:4')
ap.add_argument('--left', default='rest_torso'); ap.add_argument('--right', default='rest_sleeve_r')
ap.add_argument('--thr', type=float, default=0.5); ap.add_argument('--json')
a = ap.parse_args()
sk = json.load(open(os.path.join(a.spine, 'jiuwei.json'))); V = json.load(open(a.verts))['slots']
X0, H0 = sk['skeleton']['x'], sk['skeleton']['height']
bw = {}
for b in sk['bones']:
    p = bw.get(b.get('parent'), (0.0, 0.0)); bw[b['name']] = (p[0] + b.get('x', 0.0), p[1] + b.get('y', 0.0))
bi = [b['name'] for b in sk['bones']]
skin = sk['skins'][0]['attachments'] if isinstance(sk['skins'], list) else sk['skins']['default']
slotbone = {s['name']: s['bone'] for s in sk['slots']}
def layer(slot):
    att = list(skin[slot].values())[0]; fr = np.asarray(V[slot]['frames'], float)
    if att.get('type', 'region') == 'region':
        cx, cy = bw[slotbone[slot]]; cx += att['x']; cy += att['y']; w2, h2 = att['width'] / 2, att['height'] / 2
        return {'type': 'region', 'box': (cx - w2, cy - h2, cx + w2, cy + h2), 'fr': fr}
    v = att['vertices']; P = []; i = 0
    while i < len(v):
        n = v[i]; b, x, y = v[i + 1], v[i + 2], v[i + 3]; P.append((bw[bi[b]][0] + x, bw[bi[b]][1] + y)); i += 1 + 4 * n
    return {'type': 'mesh', 'P': np.asarray(P), 'T': np.asarray(att['triangles']).reshape(-1, 3), 'fr': fr}
def where(L, q):
    """回傳 (kind, data) 讓每幀能插值;不覆蓋回傳 None。"""
    if L['type'] == 'region':
        x0, y0, x1, y1 = L['box']
        if not (x0 <= q[0] <= x1 and y0 <= q[1] <= y1): return None
        return ((q[0] - x0) / (x1 - x0), (q[1] - y0) / (y1 - y0))
    P = L['P']
    for t in L['T']:
        A, B, C = P[t]; m = np.array([[B[0] - A[0], C[0] - A[0]], [B[1] - A[1], C[1] - A[1]]])
        if abs(np.linalg.det(m)) < 1e-9: continue
        u, w = np.linalg.solve(m, np.asarray(q) - A)
        if u >= -1e-6 and w >= -1e-6 and u + w <= 1 + 1e-6: return (t, (1 - u - w, u, w))
    return None
def pos(L, loc, f):
    F = L['fr'][f].reshape(-1, 2)
    if L['type'] == 'region':  # 角序 uv (0,1)(0,0)(1,0)(1,1) = BL, TL, TR, BR(world y 向上)
        u, v = loc; BL, TL, TR, BR = F
        return (1 - u) * ((1 - v) * BL + v * TL) + u * ((1 - v) * BR + v * TR)
    t, bc = loc; return bc[0] * F[t[0]] + bc[1] * F[t[1]] + bc[2] * F[t[2]]
LL, LR = layer(a.left), layer(a.right)
y0, y1, ys = map(int, a.y.split(':')); xs = [int(x) for x in a.x.split(',')]
pts = []
for xi in xs:
    for yi in range(y0, y1 + 1, ys):
        q = (xi + X0, H0 - yi); l1, l2 = where(LL, q), where(LR, q)
        if l1 is not None and l2 is not None: pts.append(((xi, yi), q, l1, l2))
nf = len(LL['fr']); per_frame = []; worst = (0.0, None, None); per_y = {}
for f in range(nf):
    m = 0.0
    for (xi, yi), q, l1, l2 in pts:
        s = float(np.linalg.norm((pos(LR, l2, f) - q) - (pos(LL, l1, f) - q)))
        per_y[yi] = max(per_y.get(yi, 0.0), s); m = max(m, s)
        if s > worst[0]: worst = (s, f, (xi, yi))
    per_frame.append(round(m, 3))
# 重建檢查:各層在取樣點的位移量(幀內最大)應為數 px 級(若 setup 重建錯,會出現數十 px)
disp_max = max(max(float(np.linalg.norm(pos(L, l, f) - np.asarray(q))) for f in range(nf)) for _, q, l1, l2 in pts for L, l in ((LL, l1), (LR, l2))) if pts else None
o = {'n_pts': len(pts), 'max': round(max(per_frame), 3), 'mean_frame_max': round(float(np.mean(per_frame)), 3), 'per_frame': per_frame, 'layer_disp_max': round(disp_max, 2) if disp_max else None,
     'worst': [round(worst[0], 3), worst[1], worst[2]], 'per_y_max': {str(k): round(v, 2) for k, v in sorted(per_y.items())[::8]}}
o['AC11v'] = bool(o['max'] <= a.thr)
print(json.dumps(o))
if a.json: json.dump(o, open(a.json, 'w'))
