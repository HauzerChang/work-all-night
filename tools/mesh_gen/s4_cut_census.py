"""S4 chunk349:硬切線普查(AC11c;--mode straight 預設:長直線邊 = 人工切,color 版誤把天然遮擋當切線)—— 泛化 AC11v(s4_vcut_slip.py 只量 x=330 一條線)到所有層對。
python tools/mesh_gen/s4_cut_census.py <fr_dir(含 setup.png、slots/setup_*.png)> <spine_dir> <verts_all.json> [--cont 40] [--thr 0.5] [--json J] [--mask-out P]
定義:上層 U 的不透明邊界像素 p(4 鄰 q 在 U 透明),q 處 setup 最上層可見 = L,且 L 在 p 也不透明(U 蓋在 L 上滑動)。
  連續度:setup 渲染 |RGB(p) − RGB(q')|(q' = p 往外 2px,避開 1px 反鋸齒)< --cont → 「紋理連續」= 人工硬切(原圖同一片布被切成兩層);
  否則 = 天然輪廓(線稿/色塊邊,相對滑動屬正常遮擋)。
  slip(p,f) = |D_U(p,f) − D_L(p,f)|(幾何精確:region 雙線性 / mesh setup 三角重心,同 s4_vcut_slip)。
輸出每層對:邊長、連續邊長、連續邊 slip max/p95、最差幀/位置;排序 = 連續邊 slip max。
AC11c:所有層對「連續邊 ≥ --minlen px 且 slip_max > --thr」數 = 0。setup 負對照 slip 必為 0。"""
import json, argparse, os, numpy as np, cv2
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('spine'); ap.add_argument('verts')
ap.add_argument('--cont', type=float, default=40.0); ap.add_argument('--thr', type=float, default=0.5)
ap.add_argument('--minlen', type=int, default=8); ap.add_argument('--json'); ap.add_argument('--mask-out')
ap.add_argument('--a', type=int, default=128); ap.add_argument('--run', type=int, default=15)
ap.add_argument('--mode', default='straight', choices=['straight', 'color', 'both'])
ap.add_argument('--nat', action='store_true', help='chunk362:天然直輪廓排除 —— 連續邊每段(8 連通、≥--nat-minlen px)在原圖量「內 1–2px vs 外 2–3px」Lab ΔE 中位數 ≥--nat-de 且 L 階符號一致度 ≥--nat-sign → 判天然輪廓(線稿/明暗分界),不計 cont')
ap.add_argument('--nat-de', type=float, default=15.0); ap.add_argument('--nat-sign', type=float, default=0.95); ap.add_argument('--nat-minlen', type=int, default=6)
ap.add_argument('--src', default='assets/jiuwei_yanlian_char_crop.png')
ap.add_argument('--edges-out', help='chunk356:每層對連續(=硬切)邊像素座標 JSON {"U|L": [[x,y],..]},給 anchor2 pts 用')
a = ap.parse_args()
sk = json.load(open(os.path.join(a.spine, 'jiuwei.json'))); V = json.load(open(a.verts))['slots']
X0, H0 = sk['skeleton']['x'], sk['skeleton']['height']
bw = {}
for b in sk['bones']:
    p = bw.get(b.get('parent'), (0.0, 0.0)); bw[b['name']] = (p[0] + b.get('x', 0.0), p[1] + b.get('y', 0.0))
bi = [b['name'] for b in sk['bones']]
skin = sk['skins'][0]['attachments'] if isinstance(sk['skins'], list) else sk['skins']['default']
slots = [s['name'] for s in sk['slots']]; slotbone = {s['name']: s['bone'] for s in sk['slots']}
setup = cv2.imread(os.path.join(a.fr, 'setup.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)
H, W = setup.shape[:2]
A = {}
for s in slots:
    im = cv2.imread(os.path.join(a.fr, 'slots', f'setup_{s}.png'), cv2.IMREAD_UNCHANGED)
    A[s] = im[..., 3] >= a.a
order = np.full((H, W), -1, int)
for i, s in enumerate(slots): order[A[s]] = i

def layer(slot):
    att = list(skin[slot].values())[0]; fr = np.asarray(V[slot]['frames'], float)
    if att.get('type', 'region') == 'region':
        cx, cy = bw[slotbone[slot]]; cx += att['x']; cy += att['y']; w2, h2 = att['width'] / 2, att['height'] / 2
        return {'type': 'region', 'box': (cx - w2, cy - h2, cx + w2, cy + h2), 'fr': fr}
    v = att['vertices']; nuv = len(att['uvs']); P = []
    if len(v) == nuv:  # unweighted
        bx, by = bw[slotbone[slot]]; P = [(bx + v[i], by + v[i + 1]) for i in range(0, len(v), 2)]
    else:
        i = 0
        while i < len(v):
            n = v[i]; b, x, y = v[i + 1], v[i + 2], v[i + 3]; P.append((bw[bi[b]][0] + x, bw[bi[b]][1] + y)); i += 1 + 4 * n
    P = np.asarray(P); T = np.asarray(att['triangles']).reshape(-1, 3)
    # 三角索引圖(影像座標)
    tid = np.full((H, W), -1, np.int32); Pi = np.stack([P[:, 0] - X0, H0 - P[:, 1]], 1)
    for k, t in enumerate(T):
        cv2.fillPoly(tid, [np.round(Pi[t] * 16).astype(np.int32)], int(k), lineType=cv2.LINE_8, shift=4)
    return {'type': 'mesh', 'P': P, 'T': T, 'tid': tid, 'fr': fr}

def locate(L, xs, ys):
    """影像像素 → 每點插值權重 (idx[n,k], w[n,k]),k=4(region 角)或 3(mesh);不覆蓋回傳 mask False。"""
    qx = xs + 0.5 + X0; qy = H0 - (ys + 0.5)
    if L['type'] == 'region':
        x0, y0, x1, y1 = L['box']; u = (qx - x0) / (x1 - x0); v = (qy - y0) / (y1 - y0)
        ok = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
        idx = np.tile(np.arange(4), (len(xs), 1))  # BL, TL, TR, BR
        w = np.stack([(1 - u) * (1 - v), (1 - u) * v, u * v, u * (1 - v)], 1)
        return idx, w, ok
    t = L['tid'][ys, xs]; ok = t >= 0; tt = L['T'][np.maximum(t, 0)]; P = L['P']
    Aa, B, C = P[tt[:, 0]], P[tt[:, 1]], P[tt[:, 2]]
    d = (B[:, 0] - Aa[:, 0]) * (C[:, 1] - Aa[:, 1]) - (C[:, 0] - Aa[:, 0]) * (B[:, 1] - Aa[:, 1]); d[np.abs(d) < 1e-9] = 1e-9
    u = ((qx - Aa[:, 0]) * (C[:, 1] - Aa[:, 1]) - (C[:, 0] - Aa[:, 0]) * (qy - Aa[:, 1])) / d
    w_ = ((B[:, 0] - Aa[:, 0]) * (qy - Aa[:, 1]) - (qx - Aa[:, 0]) * (B[:, 1] - Aa[:, 1])) / d
    return tt, np.stack([1 - u - w_, u, w_], 1), ok

def disp(L, loc, f, xs, ys):
    idx, w, _ = loc; F = L['fr'][f].reshape(-1, 2)
    p = (F[idx] * w[..., None]).sum(1)
    return p - np.stack([xs + 0.5 + X0, H0 - (ys + 0.5)], 1)

nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
pairs = {}
for ui, U in enumerate(slots):
    au = A[U]
    for dx, dy in nb:
        sh = np.zeros_like(au); sh_ord = np.full_like(order, -1)
        # q = p + (dx,dy)
        ys, xs = np.nonzero(au)
        qx, qy = xs + dx, ys + dy; inb = (qx >= 0) & (qx < W) & (qy >= 0) & (qy < H)
        xs, ys, qx, qy = xs[inb], ys[inb], qx[inb], qy[inb]
        e = ~au[qy, qx] & (order[ys, xs] == ui)  # p 須 setup 可見(U 為最上層;被更上層蓋住的切線看不到)
        xs, ys, qx, qy = xs[e], ys[e], qx[e], qy[e]
        li = order[qy, qx]; m = (li >= 0) & (li < ui); xs, ys, qx, qy, li = xs[m], ys[m], qx[m], qy[m], li[m]
        for L_i in np.unique(li):
            L = slots[L_i]; k = (li == L_i) & A[L][ys, xs]
            if not k.any(): continue
            # 連續度:p 往內 1px vs q 往外 2px 的 setup 顏色
            px_, py_ = np.clip(xs[k] - dx, 0, W - 1), np.clip(ys[k] - dy, 0, H - 1)
            ox, oy = np.clip(xs[k] + 2 * dx, 0, W - 1), np.clip(ys[k] + 2 * dy, 0, H - 1)
            same = order[oy, ox] == L_i
            dc = np.abs(setup[py_, px_, :3] - setup[oy, ox, :3]).max(1)
            cont = same & (dc < a.cont)
            # 直線度:同方向邊像素沿切線方向連續 ≥ --run px(SAM/手繪輪廓不會長直線;split box/region 框裁 = 直線)
            img = np.zeros((H, W), np.uint8); img[ys[k], xs[k]] = 1
            ker = np.ones((a.run, 1), np.uint8) if dx != 0 else np.ones((1, a.run), np.uint8)
            st = cv2.morphologyEx(img, cv2.MORPH_OPEN, ker)[ys[k], xs[k]] > 0
            key = (U, L); d = pairs.setdefault(key, {'x': [], 'y': [], 'c': [], 's': []})
            d['x'].append(xs[k]); d['y'].append(ys[k]); d['c'].append(cont); d['s'].append(st); d.setdefault('n', []).append(np.tile([dx, dy], (int(k.sum()), 1)))

if a.nat:
    _s = cv2.imread(a.src)[:, :, :3]; LAB = cv2.cvtColor(_s, cv2.COLOR_BGR2LAB).astype(np.float32); LAB[..., 0] *= 100 / 255; LAB[..., 1:] -= 128
def natural(xs, ys, nn, c):
    """chunk362:回傳 bool[n],c 中屬「天然輪廓段」的像素。"""
    out_ = np.zeros(len(xs), bool)
    if not c.any(): return out_
    img = np.zeros((H, W), np.uint8); img[ys[c], xs[c]] = 1
    nl, lab_ = cv2.connectedComponents(img, connectivity=8); seg = lab_[ys, xs]
    def g(ox, oy): return LAB[np.clip(oy, 0, H - 1), np.clip(ox, 0, W - 1)]
    dx, dy = nn[:, 0], nn[:, 1]
    li = (g(xs - dx, ys - dy) + g(xs - 2 * dx, ys - 2 * dy)) / 2; lo = (g(xs + 2 * dx, ys + 2 * dy) + g(xs + 3 * dx, ys + 3 * dy)) / 2
    dE = np.linalg.norm(li - lo, axis=1); sg = np.sign(lo[:, 0] - li[:, 0])
    for j in range(1, nl):
        m = c & (seg == j)
        if m.sum() >= a.nat_minlen and np.median(dE[m]) >= a.nat_de and abs(sg[m].mean()) >= a.nat_sign: out_[m] = True
    return out_
nat_report = {}
layers = {}
edges = {}
out = []; maskimg = np.zeros((H, W, 3), np.uint8)
for (U, L), d in pairs.items():
    xs = np.concatenate(d['x']); ys = np.concatenate(d['y']); cc_ = np.concatenate(d['c']); st_ = np.concatenate(d['s'])
    c = st_ if a.mode == 'straight' else (cc_ if a.mode == 'color' else (st_ & cc_))
    # 去重(同一 p 多方向)
    nn_ = np.concatenate(d['n'])
    key = ys * W + xs; _, ix = np.unique(key, return_index=True); cc = np.zeros(len(key), bool)
    np.logical_or.at(cc, np.searchsorted(np.unique(key), key), c); xs, ys = xs[ix], ys[ix]; c = cc[np.searchsorted(np.unique(key), key[ix])]; nn_ = nn_[ix]
    if a.nat:
        nat = natural(xs, ys, nn_, c)
        if nat.any(): nat_report[f'{U}|{L}'] = int(nat.sum())
        c = c & ~nat
    for s in (U, L):
        if s not in layers: layers[s] = layer(s)
    LU, LL = layers[U], layers[L]; lu, ll = locate(LU, xs, ys), locate(LL, xs, ys)
    ok = lu[2] & ll[2]
    nf = min(len(LU['fr']), len(LL['fr']))
    S = np.zeros((nf, len(xs)))
    for f in range(nf):
        S[f] = np.linalg.norm(disp(LU, lu, f, xs, ys) - disp(LL, ll, f, xs, ys), axis=1)
    S[:, ~ok] = 0
    per_px = S.max(0); cm = c & ok
    edges[f'{U}|{L}'] = [[int(x), int(y)] for x, y in zip(xs[cm], ys[cm])]
    r = {'upper': U, 'lower': L, 'edge_px': int(len(xs)), 'cont_px': int(cm.sum()),
         'slip_max_all': round(float(per_px.max()) if len(xs) else 0, 3)}
    if cm.any():
        sc = per_px[cm]; j = int(np.argmax(np.where(cm, per_px, -1))); f = int(np.argmax(S[:, j]))
        r.update({'cont_slip_max': round(float(sc.max()), 3), 'cont_slip_p95': round(float(np.percentile(sc, 95)), 3),
                  'cont_over_thr_px': int((sc > a.thr).sum()), 'worst': [int(xs[j]), int(ys[j]), f],
                  'bbox': [int(xs[cm].min()), int(ys[cm].min()), int(xs[cm].max()), int(ys[cm].max())]})
        sev = np.clip(per_px / 4.0, 0, 1)
        maskimg[ys[cm], xs[cm]] = np.stack([np.zeros(cm.sum()), 255 * (1 - sev[cm]), 255 * sev[cm]], 1).astype(np.uint8)
    else:
        r.update({'cont_slip_max': 0.0, 'cont_slip_p95': 0.0, 'cont_over_thr_px': 0})
    out.append(r)
out.sort(key=lambda r: (-r['cont_slip_max'] * (r['cont_over_thr_px'] >= a.minlen), -r['cont_px']))
fails = [r for r in out if r['cont_over_thr_px'] >= a.minlen and r['cont_slip_max'] > a.thr]
o = {'n_pairs': len(out), 'n_fail': len(fails), 'AC11c': len(fails) == 0, 'pairs': out}
if a.nat: o['natural_excluded'] = nat_report
print(json.dumps({'AC11c': o['AC11c'], 'n_fail': len(fails), **({'nat': nat_report} if a.nat else {}), 'top': [(r['upper'], r['lower'], r['cont_px'], r['cont_over_thr_px'], r['cont_slip_max'], r.get('worst')) for r in out[:10]]}))
if a.json: json.dump(o, open(a.json, 'w'), indent=1)
if a.edges_out: json.dump(edges, open(a.edges_out, 'w'))
if a.mask_out:
    bg = (setup[..., :3] * 0.35).astype(np.uint8); m = maskimg.any(2); bg[m] = maskimg[m]; cv2.imwrite(a.mask_out, bg)
