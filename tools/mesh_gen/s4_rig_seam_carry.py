"""S4 chunk342:AC3s 「攜帶天然縫」修正(大擺幅動畫用)。
python tools/mesh_gen/s4_rig_seam_carry.py <render fr 目錄> <spine 目錄> <verts_all.json>
問題:AC3s 把「被包住的透明」當裂縫。大擺幅時,部件自己的外輪廓凹口(例:兩條尾巴之間的背景)整塊滑到別的靜止部件旁 → 被包住 → 誤判。
方法:對每個 seam 像素 p(frame f),找出所有幾何覆蓋 p 的 slot(vertex dump 精確三角形 / region 四角),
      以重心座標反推回該 slot 的 setup 位置 q(uv → 圖層位置;setup 無旋轉)。
      若任一覆蓋 slot 的 q 在 setup 合成中是「可見背景」(alpha<128)→ 這是隨部件一起移動的天然縫(carried)→ 排除;
      否則(沒有 slot 覆蓋 p,或 q 在 setup 被不透明像素蓋住=藏起來的洞)→ 真縫。
步驟 2(detach):剩餘縫元件外擴 2px 碰到的 slot 集合中,若沒有任何一對 slot 的骨樹距離 ≤ 2(同骨/父子/兄弟)
      → 兩個非關節相連的部件自然分開(例:尾尖從髮梢下擺出,head 系 vs hip 系)→ 排除。關節處裂縫(袖↔軀幹、尾 r↔腿)保留。
AC3s_c:扣除 carried + detach 後每幀 ≤ 60 px 且最大連通 < 25(同 AC3s 門檻)。
"""
import json, sys, cv2, numpy as np, os
fr_dir, sp_dir, vj = sys.argv[1:4]
sk = json.load(open(os.path.join(sp_dir, 'jiuwei.json'))); V = json.load(open(vj))['slots']
M = np.load(os.path.join(fr_dir, 'seam_masks.npz'))['m']
su = cv2.imread(os.path.join(fr_dir, 'setup.png'), -1)[:, :, 3] >= 128
W0, H0 = 460, 898
# 每 slot:setup 時的 img 座標(uv → 圖層位置)。region / mesh 都以 setup vertex 位置 = 1:1 原圖。
geo = {}
for nm, R in V.items():
    if R['type'] is None: continue
    att = sk['skins'][0]['attachments'][nm][nm]; Wd, Hd = att['width'], att['height']
    if R['type'] == 'mesh':
        T = np.array(att['triangles']).reshape(-1, 3)
    else:
        T = np.array([[0, 1, 2], [0, 2, 3]])
    # setup 世界頂點:找第一個非 null 幀的 setup?vertex dump 沒存 setup → 用 uv 與該 slot setup 外框(render 的 setup_<slot>.png bbox 不可靠)
    # 改用:region/mesh 的 setup 世界位置 = 由 json 計算(無旋轉骨架)
    names = [b['name'] for b in sk['bones']]; w = {}
    for b in sk['bones']:
        px, py = w.get(b.get('parent'), (0, 0)); w[b['name']] = (px + b.get('x', 0), py + b.get('y', 0))
    sb = next(s['bone'] for s in sk['slots'] if s['name'] == nm)
    if R['type'] == 'mesh':
        vv = att['vertices']; uvs = np.array(att['uvs']).reshape(-1, 2)
        if len(vv) == len(att['uvs']):
            S = np.array(vv, float).reshape(-1, 2) + w[sb]
        else:
            S = []; i = 0
            while i < len(vv):
                n = vv[i]; i += 1; acc = np.zeros(2)
                for k in range(n):
                    bi, bx, by, wt = vv[i:i + 4]; i += 4; acc += wt * (np.array(w[names[int(bi)]]) + [bx, by])
                S.append(acc)
            S = np.array(S)
    else:
        cx, cy = w[sb][0] + att.get('x', 0), w[sb][1] + att.get('y', 0); hw, hh = Wd / 2, Hd / 2
        S = np.array([[cx - hw, cy - hh], [cx - hw, cy + hh], [cx + hw, cy + hh], [cx + hw, cy - hh]])  # BL,UL,UR,BR
    S = np.c_[S[:, 0] + W0 / 2, H0 - S[:, 1]]
    geo[nm] = (T, S)
def to_img(fr):
    P = np.array(fr, float).reshape(-1, 2); return np.c_[P[:, 0] + W0 / 2, H0 - P[:, 1]]
import glob
slot_bone = {x['name']: x['bone'] for x in sk['slots']}; parent = {b['name']: b.get('parent') for b in sk['bones']}
def anc(b):
    r = []
    while b: r.append(b); b = parent[b]
    return r
def bdist(a, b):
    A, B = anc(a), anc(b); c = next(x for x in A if x in B); return A.index(c) + B.index(c)
def slot_alpha(f):
    return {q.split(f'f{f:02d}_', 1)[1][:-4]: cv2.imread(q, -1)[:, :, 3] >= 128 for q in glob.glob(os.path.join(fr_dir, 'slots', f'f{f:02d}_*.png'))}
# chunk358:底墊件 '<x>_under'(s4_underlay.py)視為與同骨的本體件同一部件(否則與本體同骨 → 天然分離縫被誤留)
# chunk359:多個底墊件(hair_under2…)→ 名稱規則 '_under' + 可選數字;本體件不得是另一底墊件(否則 hair_under→hair_under2 互指,天然縫被誤留)
import re; _isU = lambda x: re.search(r'_under\d*[a-z]?$', x) is not None  # chunk400:+[a-z]?(hair_under3a 幀相依分組件)
UNDER = {u: next((x for x in slot_bone if x != u and not _isU(x) and slot_bone[x] == slot_bone[u]), u) for u in slot_bone if _isU(u)}
detached = []
out = []; kept_masks = []
for f in range(len(M)):
    sm = M[f].copy(); ys, xs = np.nonzero(sm)
    if len(xs) == 0: out.append((0, 0)); kept_masks.append(sm); detached.append([]); continue
    pts = np.c_[xs, ys].astype(float) + 0.5; carried = np.zeros(len(pts), bool)
    for nm, (T, S) in geo.items():
        fr = V[nm]['frames'][f] if f < len(V[nm]['frames']) else None
        if fr is None: continue
        P = to_img(fr)
        for t in T:
            a, b, c = P[t]; Mx = np.array([b - a, c - a]).T
            if abs(np.linalg.det(Mx)) < 1e-9: continue
            lo, hi = np.minimum(np.minimum(a, b), c) - 1, np.maximum(np.maximum(a, b), c) + 1
            sel = np.where(~carried & (pts[:, 0] >= lo[0]) & (pts[:, 0] <= hi[0]) & (pts[:, 1] >= lo[1]) & (pts[:, 1] <= hi[1]))[0]
            if len(sel) == 0: continue
            L = np.linalg.solve(Mx, (pts[sel] - a).T).T
            ins = (L.min(1) >= -1e-6) & (L.sum(1) <= 1 + 1e-6)
            if not ins.any(): continue
            sa, sb_, sc = S[t]; q = sa + L[ins, :1] * (sb_ - sa) + L[ins, 1:] * (sc - sa)
            qi = np.clip(q.astype(int), [0, 0], [W0 - 1, H0 - 1])
            carried[sel[ins]] |= ~su[qi[:, 1], qi[:, 0]]
    sm[ys[carried], xs[carried]] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(sm.astype(np.uint8)); det = []
    for k in range(1, n):
        ring = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        touch = sorted({UNDER.get(nm, nm) for nm, al in slot_alpha(f).items() if (al & ring).any()})
        if touch and not any(bdist(slot_bone[x], slot_bone[y]) <= 2 for i, x in enumerate(touch) for y in touch[i + 1:]):
            sm[lab == k] = False; det.append([int(st[k, 4]), touch])
    detached.append(det)
    n, _, st, _ = cv2.connectedComponentsWithStats(sm.astype(np.uint8))
    out.append((int(sm.sum()), int(st[1:, 4].max()) if n > 1 else 0)); kept_masks.append(sm)
res = {'seams_carry_per_frame': out, 'detached': detached, 'AC3s_c': all(h <= 60 and b < 25 for h, b in out)}
json.dump(res, open(os.path.join(fr_dir, 'seam_carry.json'), 'w'))
if os.environ.get('SEAM_KEPT'): np.savez_compressed(os.path.join(fr_dir, 'seam_kept.npz'), m=np.array(kept_masks))  # chunk351:真縫位置診斷
print(json.dumps({'AC3s_c': res['AC3s_c'], 'max': [max(o[0] for o in out), max(o[1] for o in out)]}))
