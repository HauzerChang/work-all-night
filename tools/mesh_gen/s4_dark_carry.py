"""S4 chunk351:AC12d 前件「攜帶暗邊」閘 —— 切件外緣夾帶原圖暗縫/暗髮(α=255 的近黑中性色),前件擺開後被帶進亮區成暗條。
python tools/mesh_gen/s4_dark_carry.py <fr_dir> --slot sleeve_left [--json J] [--png P]
逐幀:slot 為最上層貢獻者(per-slot α≥200 且 final 與 slot RGB 差<12)∧ final 近黑中性(Y<70、chroma<28)∧ setup 合成同位置亮(Y≥110)
→ 「新引入暗像素」;open 3x3 去單點雜訊後計數。AC12d = 每幀 max ≤ thr(預設 40;以 setup 幀 0 與 Idle 為負對照校準)。
袖口紅褐滾邊(chroma 高)不計;setup 本來就暗處不計。
chunk355 `--spine DIR --verts verts_all.json`(co-move 排除):旗標像素 p 反推前件 setup 位置 q(重心座標);
找本幀 p 處前件之下最上層不透明件 U(per-slot α≥200,draw order)並反推 U 的 setup 位置 r;
若 setup 時 q 之下最上層件也是 U 且 |r−q|≤--comove-tol(3px)→ 暗與其下層一起剛性移動(袖口內陰影隨手走)= 外觀與 setup 相同,排除。
(chunk355 實測:rig_v17 Arm_Sway f17 的 171 px 中 147 落在「setup 下方=hand_left、袖/手同移 Δ≈1.5px」。)"""
import json, argparse, glob, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--slot', default='sleeve_left'); ap.add_argument('--json'); ap.add_argument('--png')
ap.add_argument('--thr', type=int, default=40); ap.add_argument('--spine'); ap.add_argument('--verts'); ap.add_argument('--comove-tol', type=float, default=3.0); ap.add_argument('--q-out', help='(需 --spine)殘留旗標像素反推回前件 setup 位置的聯集遮罩 png(修圖目標)')
a = ap.parse_args()
CM = None
if a.spine and a.verts:
    W0, H0 = 460, 898; sk = json.load(open(os.path.join(a.spine, 'jiuwei.json'))); VV = json.load(open(a.verts))['slots']
    bn = [b['name'] for b in sk['bones']]; wb = {}
    for b in sk['bones']:
        px, py = wb.get(b.get('parent'), (0, 0)); wb[b['name']] = (px + b.get('x', 0), py + b.get('y', 0))
    order = [x['name'] for x in sk['slots']]; sbone = {x['name']: x['bone'] for x in sk['slots']}
    def geo(nm):
        att = sk['skins'][0]['attachments'][nm][nm]
        if 'vertices' in att:
            vv = att['vertices']
            if len(vv) == len(att['uvs']): S = np.array(vv, float).reshape(-1, 2) + wb[sbone[nm]]
            else:
                S = []; i = 0
                while i < len(vv):
                    n = vv[i]; i += 1; acc = np.zeros(2)
                    for k in range(n):
                        bi, bx, by, wt = vv[i:i + 4]; i += 4; acc += wt * (np.array(wb[bn[int(bi)]]) + [bx, by])
                    S.append(acc)
                S = np.array(S)
            T = np.array(att['triangles']).reshape(-1, 3)
        else:
            cx, cy = wb[sbone[nm]][0] + att.get('x', 0), wb[sbone[nm]][1] + att.get('y', 0); hw, hh = att['width'] / 2, att['height'] / 2
            S = np.array([[cx - hw, cy - hh], [cx - hw, cy + hh], [cx + hw, cy + hh], [cx + hw, cy - hh]]); T = np.array([[0, 1, 2], [0, 2, 3]])
        return T, np.c_[S[:, 0] + W0 / 2, H0 - S[:, 1]]
    G = {}
    def back(nm, fi, pts):
        if nm not in G: G[nm] = geo(nm)
        T, S = G[nm]; fr = VV.get(nm, {}).get('frames', [None] * (fi + 1))
        out = np.full((len(pts), 2), np.nan)
        if fi >= len(fr) or fr[fi] is None: return out
        P = np.array(fr[fi], float).reshape(-1, 2); P = np.c_[P[:, 0] + W0 / 2, H0 - P[:, 1]]
        for t in T:
            A_, B_, C_ = P[t]; m = np.array([B_ - A_, C_ - A_]).T
            if abs(np.linalg.det(m)) < 1e-9: continue
            l = np.linalg.solve(m, (pts - A_).T).T; ok = (l[:, 0] >= -1e-6) & (l[:, 1] >= -1e-6) & (l.sum(1) <= 1 + 1e-6) & np.isnan(out[:, 0])
            if ok.any(): a0, b0, c0 = S[t]; out[ok] = a0 + l[ok, 0:1] * (b0 - a0) + l[ok, 1:2] * (c0 - a0)
        return out
    below = order[:order.index(a.slot)]
    SA = {n: cv2.imread(os.path.join(a.fr, 'slots', f'setup_{n}.png'), -1) for n in below if os.path.exists(os.path.join(a.fr, 'slots', f'setup_{n}.png'))}
    def top_under(alpha, y, x):
        for n in reversed(below):
            if n in alpha and alpha[n] is not None and alpha[n][y, x, 3] >= 200: return n
        return None
    def comove(fi, m):
        ys, xs = np.nonzero(m)
        if len(xs) == 0: return m, 0
        pts = np.c_[xs, ys] + 0.5; q = back(a.slot, fi, pts)
        FA = {n: cv2.imread(os.path.join(a.fr, 'slots', f'f{fi:02d}_{n}.png'), -1) for n in below}
        keep = np.ones(len(xs), bool); groups = {}
        for k, (x, y) in enumerate(zip(xs, ys)):
            u = top_under(FA, y, x)
            if u is None or np.isnan(q[k, 0]): continue
            qx, qy = int(np.clip(q[k, 0] - 0.5, 0, W0 - 1)), int(np.clip(q[k, 1] - 0.5, 0, H0 - 1))
            if top_under(SA, qy, qx) != u: continue
            groups.setdefault(u, []).append(k)
        for u, ks in groups.items():
            r = back(u, fi, pts[ks]); d = np.hypot(*(r - q[ks]).T); keep[np.array(ks)[d <= a.comove_tol]] = False
        m2 = np.zeros_like(m); m2[ys[keep], xs[keep]] = 1; return m2, int((~keep).sum())
    CM = comove
st = cv2.imread(os.path.join(a.fr, 'setup.png'), -1)[:, :, :3].astype(np.int16); Ys = cv2.cvtColor(st.astype(np.uint8), cv2.COLOR_BGR2GRAY)
frames = sorted(f for f in glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png')))
per, worst, excl = [], (0, None, None), []; QU = np.zeros((898, 460), np.uint8)
for f in frames:
    i = os.path.basename(f)[1:3]; F = cv2.imread(f, -1)[:, :, :3].astype(np.int16)
    s = cv2.imread(os.path.join(a.fr, 'slots', f'f{i}_{a.slot}.png'), -1)
    top = (s[:, :, 3] >= 200) & (np.abs(F - s[:, :, :3].astype(np.int16)).max(2) < 12)
    Y = cv2.cvtColor(F.astype(np.uint8), cv2.COLOR_BGR2GRAY); ch = F.max(2) - F.min(2)
    m = (top & (Y < 70) & (ch < 28) & (Ys >= 110)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    if CM is not None: m, nex = CM(int(i), m); excl.append(nex)
    n = int(m.sum()); per.append(n)
    if a.q_out and CM is not None and n:
        yy, xx = np.nonzero(m); qq = back(a.slot, int(i), np.c_[xx, yy] + 0.5); qq = qq[~np.isnan(qq[:, 0])]
        QU[np.clip((qq[:, 1] - 0.5).round().astype(int), 0, 897), np.clip((qq[:, 0] - 0.5).round().astype(int), 0, 459)] = 255
    if n > worst[0]: worst = (n, i, m)
res = {'slot': a.slot, 'per_frame': per, 'max': max(per), 'mean': round(float(np.mean(per)), 1), 'worst_frame': worst[1], 'thr': a.thr, 'AC12d': max(per) <= a.thr}
if CM is not None: res['comove_excluded'] = excl; res['comove_tol'] = a.comove_tol
if a.png and worst[2] is not None:
    F = cv2.imread(os.path.join(a.fr, f'f{worst[1]}.png')); v = F.copy(); v[worst[2] > 0] = (0, 255, 0); cv2.imwrite(a.png, np.hstack([F, v]))
if a.q_out and CM is not None: cv2.imwrite(a.q_out, QU); res['q_union_px'] = int((QU > 0).sum())
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps(res))
