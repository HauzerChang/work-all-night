"""S4 rig_v2:在 rig_v1(s4_rig_build.py)產物上做後處理。
python tools/mesh_gen/s4_rig_build_v2.py --cfg cfg.json --out DIR
cfg 鍵:
  smooth: true            → 所有 bone timeline 用 catmull_smooth(穿透式切線,只在極值減速;spine-ai-editor curve_tools)
  smooth: "hermite"       → (chunk374)wave() 產的正弦 timeline 用「精確 sine 導數」的 Hermite bezier(速度在每鍵連續,
                            非均勻鍵距/邊界 0、dur 切分鍵也不煞車);無導數的 timeline(ears twitch)沿用 catmull
  params: {...}           → 覆寫 v1 PARAMS(同 s4_rig_build --params)
  chains: [ {slot, bones:[[name,pivot_img],...], anchor_bone, line:[[x,y],[x,y]], s_scale, rot:[amp..], phase:[..], grid} ]
          → 把該 slot 的 region 轉成 weighted mesh:頂點依「離身體錨線距離 s」分配權重
            s 小 → anchor_bone(貼身不動),s 大 → 沿骨鏈逐段(根→中→尖)擺動並相位 lag。
"""
import json, sys, os, math, argparse, copy
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import s4_rig_build as v1
# chunk415:skill 同步路徑會變(skills/synced → plugins/synced/*/{spine-ai-editor,lula}/skills/...);找不到 curve_tools 時
#   以前靜默 ct=None → 曲線退化、動畫與歷史基線不同(415 實測 AC5t_r Idle .093→.115)。現在多路徑搜尋,找不到就 fail(S4_ALLOW_NO_CT=1 才放行)。
import glob as _glob
_CT_GLOBS = ['/root/.claude/skills/synced/*/spine-ai-editor/assets',
             '/root/.claude/plugins/synced/*/spine-ai-editor/skills/spine-ai-editor/assets',
             '/root/.claude/plugins/synced/*/*/skills/spine-ai-editor/assets',
             os.path.expanduser('~/.claude/skills/spine-ai-editor/assets'),
             os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.claude', 'skills', 'spine-ai-editor', 'assets')]
CT = next((d for g in _CT_GLOBS for d in sorted(_glob.glob(g)) if os.path.isfile(os.path.join(d, 'curve_tools.py'))), None)
if CT: sys.path.insert(0, CT)
try:
    import curve_tools as ct
except ImportError:
    if os.environ.get('S4_ALLOW_NO_CT') != '1':
        raise SystemExit('s4_rig_build_v2: curve_tools.py not found (searched %s); set S4_ALLOW_NO_CT=1 to build without it' % _CT_GLOBS)
    ct = None

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def seg_dist(p, a, b):
    p, a, b = map(np.asarray, (p, a, b)); ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + np.outer(t, ab)) if p.ndim > 1 else p - (a + t * ab), axis=-1)

def world_of(sk):
    w = {}
    for b in sk['bones']:
        if 'parent' in b: px, py = w[b['parent']]; w[b['name']] = (px + b.get('x', 0), py + b.get('y', 0))
        else: w[b['name']] = (b.get('x', 0), b.get('y', 0))
    return w

BUILT = {}   # chunk365:slot → (頂點 img 座標, 骨序, 權重) 供 copy_from 錨

def add_chain(sk, ch, atlas_dir):
    slot = ch['slot']
    # 新骨
    names = [b['name'] for b in sk['bones']]
    w = world_of(sk)
    for nm, par, pv in ch['bones']:
        if nm in names: continue
        wx, wy = v1.sp(*pv); px, py = w[par]
        sk['bones'].append({'name': nm, 'parent': par, 'x': round(wx - px, 2), 'y': round(wy - py, 2)})
        w[nm] = (wx, wy); names.append(nm)
    bidx = {n: i for i, n in enumerate(names)}
    # 圖層像素
    skin = sk['skins'][0]['attachments'][slot]; att = skin[slot]
    W, H = att['width'], att['height']
    sb = next(s['bone'] for s in sk['slots'] if s['name'] == slot)
    cxw, cyw = w[sb][0] + att['x'], w[sb][1] + att['y']           # region 中心 world
    ox, oy = cxw - W / 2 + v1.W0 / 2, v1.H0 - (cyw + H / 2)          # region 左上 img
    img = ch['_img']; a = (img[:, :, 3] > 0).astype(np.uint8)
    g = ch.get('grid', 16)
    xs = np.unique(np.r_[np.arange(0, W, g), W]); ys = np.unique(np.r_[np.arange(0, H, g), H])
    nx, ny = len(xs), len(ys)
    ad = cv2.dilate(a, np.ones((3, 3), np.uint8))
    keep_cell = np.zeros((ny - 1, nx - 1), bool)
    for j in range(ny - 1):
        for i in range(nx - 1):
            keep_cell[j, i] = ad[ys[j]:ys[j + 1] + 1, xs[i]:xs[i + 1] + 1].any()
    vid = -np.ones((ny, nx), int); verts = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            if not keep_cell[j, i]: continue
            for jj, ii in ((j, i), (j, i + 1), (j + 1, i), (j + 1, i + 1)):
                if vid[jj, ii] < 0: vid[jj, ii] = len(verts); verts.append((xs[ii], ys[jj]))
    tris = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            if not keep_cell[j, i]: continue
            A, B, C, D = vid[j, i], vid[j, i + 1], vid[j + 1, i], vid[j + 1, i + 1]
            tris += [A, C, B, B, C, D]
    P = np.array(verts, float); Pimg = P + [ox, oy]
    # 權重:s = 離錨線距離 / s_scale
    if ch.get('center') is not None:
        # chunk342:扇形件(九尾)改「徑向環帶」權重 —— s = 離尾根中心距離;骨鏈 pivot 也放近中心,
        # 段間相位 lag 變成繞同一點的旋渦(環帶沿自身滑動),而非垂直條帶繞不同 pivot 轉 → 剪切撕開凹口。
        s = np.linalg.norm(Pimg - np.asarray(ch['center'], float), axis=1) / ch['s_scale']
    else:
        s = seg_dist(Pimg, ch['line'][0], ch['line'][1]) / ch['s_scale']
    if ch.get('swing_side') is not None:
        # chunk342:有號側別 —— 只有錨線「擺動側」(含 swing_side 參考點那側)的頂點跟骨鏈;
        # 另一側(例:尾巴夾在雙腿間那條)s 乘 far_damp(0 = 釘在 anchor)。無號距離會讓兩側都甩出去開縫。
        L0, L1 = np.asarray(ch['line'][0], float), np.asarray(ch['line'][1], float)
        cr = lambda q: (L1[0] - L0[0]) * (q[..., 1] - L0[1]) - (L1[1] - L0[1]) * (q[..., 0] - L0[0])
        ref = np.sign(cr(np.asarray(ch['swing_side'], float)))
        sd = ref * cr(Pimg) / np.linalg.norm(L1 - L0)          # 有號垂距(擺動側 > 0)
        # 平滑 ramp(side_ramp px):硬切在徑向模式下 s 於線上不連續 → 三角翻面(chunk342 r3 Idle fold 8)
        R = ch.get('side_ramp', 0.0); fd = ch.get('far_damp', 0.0)
        f = (sd > 0).astype(float) if R <= 0 else smoothstep(-R, R, sd)
        s = s * (fd + (1 - fd) * f)
    chain = [b[0] for b in ch['bones']]
    lv = ch.get('levels', [0.15, 0.5, 0.95])          # anchor→chain0 交接 / chain0→chain1 / ...
    # 依序權重:anchor, chain[0], chain[1], ... 用連續分段 smoothstep
    seq = [ch['anchor_bone']] + chain
    Wt = np.zeros((len(P), len(seq)))
    # 將 s 映射到 [0, len(seq)-1] 連續索引
    knots = [0.0] + lv[:len(seq) - 1]
    for k in range(len(P)):
        sv = s[k]
        pos = 0.0
        for q in range(len(knots) - 1):
            if sv >= knots[q]: pos = q + min(1.0, (sv - knots[q]) / (knots[q + 1] - knots[q]))
        pos = min(pos, len(seq) - 1)
        lo = int(math.floor(pos)); fr = pos - lo; fr = fr * fr * (3 - 2 * fr)
        Wt[k, lo] += 1 - fr
        if lo + 1 < len(seq): Wt[k, lo + 1] += fr
    for an2 in ch.get('anchor2', []):
        # chunk348:第二錨(例:rest_sleeve_r 左緣 x=330 與 rest_torso 硬切 → 左緣綁 chest)。
        # f2 = 1 − smoothstep(0, 1, d2/s_scale2):線上 100% anchor2,s_scale2 px 外 0;其他權重按 (1−f2) 縮放。
        if an2.get('pts') is not None:
            # chunk356:點集錨(census --edges-out 的硬切邊像素),d2 = 離最近邊點距離
            from scipy.spatial import cKDTree
            d2 = cKDTree(np.asarray(an2['pts'], float)).query(Pimg)[0] / an2['s_scale']
        else:
            d2 = seg_dist(Pimg, an2['line'][0], an2['line'][1]) / an2['s_scale']
        f2 = 1.0 - np.clip(d2, 0, 1) ** 2 * (3 - 2 * np.clip(d2, 0, 1))
        f2 = f2 * an2.get('strength', 1.0)
        if an2.get('copy_from') is not None:
            # chunk365:權重場複製錨 —— 下層件在切邊 pts 附近改用「上層件在最近切邊點的權重向量」(上層 mesh 頂點 IDW 內插),
            # 兩件在切邊處同權重 → 同變形(Spine 加權頂點對權重線性)→ 切邊滑移 ≈0;離邊 s_scale 內平滑回本件權重。
            # 上層件須先於本件建(cfg chains 順序)。適用「接縫兩側骨相對位移大、上層又不能被釘」(rig_v27 hfr|rest_torso)的情況。
            from scipy.spatial import cKDTree
            src = BUILT[an2['copy_from']]; sP, sseq, sW = src
            ptsA = np.asarray(an2['pts'], float); ip = cKDTree(ptsA).query(Pimg)[1]
            dd, ii = cKDTree(sP).query(ptsA, k=4); wi = 1.0 / np.maximum(dd, 1e-3) ** 2; wi /= wi.sum(1, keepdims=True)
            Wp = np.einsum('pk,pkb->pb', wi, sW[ii])          # 每個切邊點的上層權重向量(在 sseq 骨上)
            for bn in sseq:
                if bn not in seq: seq = seq + [bn]; Wt = np.hstack([Wt, np.zeros((len(P), 1))])
            Wc = np.zeros_like(Wt)
            for q, bn in enumerate(sseq): Wc[:, seq.index(bn)] = Wp[ip, q]
            Wt = Wt * (1 - f2)[:, None] + Wc * f2[:, None]
            continue
        if an2['bone'] not in seq: seq = seq + [an2['bone']]; Wt = np.hstack([Wt, np.zeros((len(P), 1))])
        j2 = seq.index(an2['bone']); Wt = Wt * (1 - f2)[:, None]; Wt[:, j2] += f2
    BUILT[slot] = (Pimg.copy(), list(seq), Wt.copy())
    vout = []
    for k in range(len(P)):
        wx, wy = v1.sp(*Pimg[k]); infl = [(seq[q], Wt[k, q]) for q in range(len(seq)) if Wt[k, q] > 1e-4]
        if ch.get('_weight_renorm'):
            # chunk364:權重 round(4) 後 Σw≠1(誤差 ~1e-4)× 骨世界座標(~600px)→ setup 頂點偏 0.04px,改權重時邊緣像素變 13。
            # 先正規化,round 後把殘差補到最大權重 → Σw==1(4 位小數精確)。
            tot = sum(wt for _, wt in infl); rw = [round(float(wt) / tot, 4) for _, wt in infl]
            j = int(np.argmax(rw)); rw[j] = round(rw[j] + (1.0 - sum(rw)), 4)
            infl = [(bn, r) for (bn, _), r in zip(infl, rw)]
        vout.append(len(infl))
        for bn, wt in infl:
            vout += [bidx[bn], round(wx - w[bn][0], 2), round(wy - w[bn][1], 2), round(float(wt), 4)]
    uvs = []
    for (x, y) in P: uvs += [round(x / W, 5), round(y / H, 5)]
    skin[slot] = {'type': 'mesh', 'uvs': uvs, 'triangles': [int(t) for t in tris], 'vertices': vout,
                  'hull': 0, 'width': W, 'height': H}
    # 動畫
    tl = sk['animations']['Idle']['bones']
    for nm, amp, ph in zip(chain, ch['rot'], ch['phase']):
        tl[nm] = {'rotate': wave(amp, ph, sk['_dur'])}
    if ch.get('drop_slot_bone_anim'): tl.pop(ch['drop_slot_bone_anim'], None)
    return {'verts': len(P), 'tris': len(tris) // 3, 'weights_hist': [float((Wt[:, q] > 0.5).sum()) for q in range(len(seq))]}

def wave(amp, phase, dur):
    times = sorted(set([0.0, 1.0] + [((phase + i * 0.25) % 1.0) for i in range(4)]))
    # '_d' = 精確導數(單位/秒),供 smooth="hermite";輸出前 strip_d 移除
    return [{'time': round(t * dur, 4), 'angle': round(amp * math.sin(2 * math.pi * (t - phase)), 3),
             '_d': amp * 2 * math.pi / dur * math.cos(2 * math.pi * (t - phase))} for t in times]

def hermite_smooth(frames, key):
    """chunk374:每鍵用精確導數 _d 造 Hermite 三次(x 手柄 1/3、2/3 → 時間線性 → y 即時間三次多項式),
    速度在鍵兩側相同(stiffness 理論 0)。dv≈0 段退回 linear(兩端導數必≈0 才會發生,只在數值退化時)。"""
    for i in range(len(frames) - 1):
        f, g = frames[i], frames[i + 1]; dt = g['time'] - f['time']; dv = g[key] - f[key]
        for k in ('curve', 'c2', 'c3', 'c4'): f.pop(k, None)
        if dt <= 0 or abs(dv) < 1e-4: continue
        f['curve'] = round(1 / 3, 6); f['c2'] = round(f['_d'] * dt / 3.0 / dv, 6)
        f['c3'] = round(2 / 3, 6); f['c4'] = round(1.0 - g['_d'] * dt / 3.0 / dv, 6)
    for k in ('curve', 'c2', 'c3', 'c4'): frames[-1].pop(k, None)

def catmull_c1(frames, key, dur):
    """chunk374 r2:同 curve_tools.catmull_smooth 的切線(環形 Catmull-Rom,m=(v[i+1]-v[i-1])/(t[i+1]-t[i-1])),
    但不做 |dv|<0.05 → EASE 退回與 cy clamp(那兩處是鍵處速度跳變來源)→ 運動輪廓≈v35,速度 C1 連續。"""
    n = len(frames); ts = [f['time'] for f in frames]; vs = [f[key] for f in frames]
    if abs(vs[0] - vs[-1]) >= 0.05: return ct.catmull_smooth(frames, key, 0.0, dur)
    m = [0.0] * n
    for i in range(n):
        if i == 0 or i == n - 1: tp, vp, tn, vn = ts[-2] - dur, vs[-2], ts[1] + (dur if i == n - 1 else 0), vs[1]
        else: tp, vp, tn, vn = ts[i - 1], vs[i - 1], ts[i + 1], vs[i + 1]
        if i == n - 1: tp, tn = ts[-2], ts[1] + dur
        m[i] = (vn - vp) / (tn - tp) if tn > tp else 0.0
    m[-1] = m[0]
    for f, mi in zip(frames, m): f['_d'] = mi
    hermite_smooth(frames, key)

def strip_d(sk):
    for A in sk['animations'].values():
        for tls in A.get('bones', {}).values():
            for fr in tls.values():
                for f in fr: f.pop('_d', None)

def split_rest_v2(rest):
    # v1 的 sleeve_r 只在 x 方向重疊,上緣 y=225 是硬切線 → 肩膀轉動時裂縫(chunk338 AC3s 抓到 (370,224))。
    # v2:上緣也往上重疊 OV,torso 保留原範圍(兩者在切線帶互相覆蓋)。
    a = rest[:, :, 3]; yy, xx = np.mgrid[:v1.H0, :v1.W0]; OV = 8
    tails_r = (yy > 520 - OV) & (a > 0)
    sleeve_r = (yy <= 520) & (xx > 338 - OV) & (yy > 225 - OV) & (a > 0)
    torso = (a > 0) & (yy <= 520) & ~((xx > 338 + OV) & (yy > 225 + OV))
    return {'rest_torso': torso, 'rest_sleeve_r': sleeve_r, 'rest_tails_r': tails_r}

def params_tl(P, dur):
    tl = {}
    for bn, pr in P.items():
        if bn == 'dur' or not isinstance(pr, dict): continue
        t = {}
        if 'rotate' in pr: t['rotate'] = wave(pr['rotate'], pr['phase'], dur)
        if 'ty' in pr: t['translate'] = [{'time': k['time'], 'x': 0, 'y': k['angle'], '_d': k['_d']} for k in wave(pr['ty'], pr['phase'], dur)]
        if 'sy' in pr: t['scale'] = [{'time': k['time'], 'x': 1, 'y': round(1 + k['angle'], 4), '_d': k['_d']} for k in wave(pr['sy'], pr['phase'], dur)]
        if 'twitch' in pr:
            a, A = pr['at'] * dur, pr['twitch']
            t['rotate'] = [v1.key(0, angle=0), v1.key(a, angle=0), v1.key(a + 0.08, angle=A), v1.key(a + 0.2, angle=-A * 0.4),
                           v1.key(a + 0.34, angle=0), v1.key(dur, angle=0)]
        if t: tl[bn] = t
    return tl

def add_extra_anim(sk, ea, P_idle, chains):
    dur = ea['dur']; P = copy.deepcopy(P_idle) if ea.get('base', 'Idle') else {}
    for k, v in ea.get('params', {}).items():
        if v is None: P.pop(k, None)
        else: P[k] = v
    tl = params_tl(P, dur)
    for ch in chains:
        o = ea.get('chain_rot', {}).get(ch['slot'], {})
        rot, ph = o.get('rot', ch['rot']), o.get('phase', ch['phase'])
        for nm, amp, p in zip([b[0] for b in ch['bones']], rot, ph): tl[nm] = {'rotate': wave(amp, p, dur)}
        if ch.get('drop_slot_bone_anim'): tl.pop(ch['drop_slot_bone_anim'], None)
    sk['animations'][ea['name']] = {'bones': tl}
    return dur

def smooth_all(sk, anim='Idle', dur=None, mode=True):
    dur = dur or sk['_dur']
    for bn, tls in sk['animations'][anim]['bones'].items():
        for prop, fr in tls.items():
            if prop == 'rotate' and bn == 'ears': continue  # 抽動保留 ease
            if mode == 'hermite' and len(fr) >= 2 and all('_d' in f for f in fr):
                hermite_smooth(fr, 'angle' if prop == 'rotate' else 'y'); continue
            if mode == 'catmull_c1' and len(fr) >= 3:
                catmull_c1(fr, 'angle' if prop == 'rotate' else 'y', dur); continue
            if prop == 'rotate': ct.catmull_smooth(fr, 'angle', 0.0, dur)
            elif prop == 'translate': ct.catmull_smooth(fr, 'y', 0.0, dur)
            elif prop == 'scale': ct.catmull_smooth(fr, 'y', 1.0, dur)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cfg', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args(); cfg = json.load(open(a.cfg))
    P = copy.deepcopy(v1.PARAMS)
    for k, v in cfg.get('params', {}).items():
        if v is None: P.pop(k, None)
        else: P[k] = v
    if cfg.get('layers'):
        v1.D = cfg['layers'].rstrip('/') + '/'   # 例:rig_v2/layers(s4_seam_harmonize 產物)
    for u in cfg.get('underlay', []):
        # chunk358:上層件被改歸搬走處的底墊件(s4_underlay.py 產;manifest part),插在 below 件之下、綁 bone
        if u['name'] not in v1.BACK: v1.BACK.insert(v1.BACK.index(u['below']) if u['below'] in v1.BACK else 0, u['name'])
        v1.PART_BONE[u['name']] = u['bone']
    if cfg.get('rest_split_v2'):
        v1.split_rest = split_rest_v2
    if cfg.get('rest_fg'): v1.REST = cfg['rest_fg']   # chunk345:s4_seam_underlay 產的 rest
    if cfg.get('rest_head'):
        # chunk345:rest_torso 上端含頭頂髮(y 65–135)與右側臉後髮,綁 chest → 頭部轉 >~2° 即開縫(Head_Tilt AC3s_c 102)。
        # 把 y ≤ Yc 的 rest 切成 rest_head 綁頭骨;torso 只留 y > Yc−OV(重疊帶在臉/髮後方)。
        rh = cfg['rest_head']; Yc, OVh = rh['y'], rh.get('ov', 8); base_split = v1.split_rest
        def split_with_head(rest, _b=base_split):
            parts = _b(rest); yy = np.mgrid[:v1.H0, :v1.W0][0]; a = rest[:, :, 3] > 0
            parts['rest_torso'] = parts['rest_torso'] & (yy > Yc - OVh)
            parts['rest_head'] = a & (yy <= Yc + OVh) & (yy <= 520) & ~parts.get('rest_sleeve_r', np.zeros_like(a)) if rh.get('excl_sleeve', True) else a & (yy <= Yc + OVh)
            return parts
        v1.split_rest = split_with_head
        v1.PART_BONE['rest_head'] = rh.get('bone', 'head')
        if 'rest_head' not in v1.BACK: v1.BACK.insert(v1.BACK.index('rest_torso') + 1, 'rest_head')
    if cfg.get('rest_sleeve_cut'):
        # chunk347:y=520 直切穿過右袖半透明袖襬中段 → 手臂動時袖襬被切成兩半(上半跟 arm_r、下半跟 tails_r)。
        # 改沿袖襬下緣逐列切:x ≥ x_min 每列從 y_lo 往下找第一個連 2 列灰度 < dark 的位置 = 袖襬底(其下為暗影帶/毛),中值平滑;
        # rest_sleeve_r 延伸到 y ≤ cut+1,rest_tails_r 從 y > cut−ov 起(重疊墊底)。袖襬整片跟手臂,邊界落在袖襬/毛的天然邊。
        rc = cfg['rest_sleeve_cut']; base_split3 = v1.split_rest
        def split_cut(rest, _b=base_split3):
            parts = _b(rest); yy, xx = np.mgrid[:v1.H0, :v1.W0]; a_ = rest[:, :, 3] > 0
            g = cv2.cvtColor(np.ascontiguousarray(rest[:, :, :3]), cv2.COLOR_BGR2GRAY).astype(np.float32)
            g = cv2.blur(g, (3, 3)); xm, ylo, yhi = rc['x_min'], rc['y_lo'], rc['y_hi']; cut = np.full(v1.W0, 520.0)
            for x in range(xm, v1.W0):
                dk = g[ylo:yhi + 1, x] < rc['dark']; dd = np.nonzero(dk[:-1] & dk[1:])[0]   # 袖襬(灰度 ~65–80)下方是暗影帶(<52)再到毛
                cut[x] = ylo + dd[0] if len(dd) else 520
            k = rc.get('smooth', 9); cs = cut.copy()
            for x in range(xm, v1.W0): cs[x] = np.median(cut[max(xm, x - k // 2):x + k // 2 + 1])
            cs = np.maximum(cs, 520); CUT = np.where(xx >= xm, cs[None, :], 520.0); ov = rc.get('ov', 6)
            parts['rest_sleeve_r'] = parts['rest_sleeve_r'] | (a_ & (xx >= xm) & (yy <= CUT + 1) & (yy > 225))
            parts['rest_tails_r'] = (parts['rest_tails_r'] & ~((xx >= xm) & (yy <= CUT - ov))) & a_
            RC_INFO['cut'] = [round(float(v), 1) for v in cs[xm:]]
            return parts
        RC_INFO = {}; v1.split_rest = split_cut
    if cfg.get('rest_feather'):
        # chunk347:rest_sleeve_r(arm_r)與 rest_tails_r(tails_r)在 y≈520 硬切 → 手臂一動出現水平直切線(Arm_Sway 手腕下方)。
        # 上層件下緣 alpha 在 [y0,y1] 線性 1→0(只在 x ≥ x_min),下層 rest_tails_r 往上延伸到 y0−2 墊底 → 軟接縫。
        rf = cfg['rest_feather']; base_split2 = v1.split_rest
        def split_feather(rest, _b=base_split2):
            parts = _b(rest); yy, xx = np.mgrid[:v1.H0, :v1.W0]; a_ = rest[:, :, 3] > 0
            y0, y1, xm = rf['y0'], rf['y1'], rf.get('x_min', 0)
            parts['rest_tails_r'] = parts['rest_tails_r'] | (a_ & (yy > y0 - 2) & (xx >= xm))
            for pn in rf.get('parts', ['rest_sleeve_r']):
                ramp = np.clip((y1 - yy) / float(y1 - y0), 0, 1); ramp[xx < xm] = 1.0
                parts[pn] = parts[pn].astype(np.float32) * ramp
            return parts
        v1.split_rest = split_feather
    sk = v1.build(P, a.out); sk['_dur'] = P['dur']
    if cfg.get('smooth') == 'hermite':   # chunk374:Idle 的 v1 params timeline 同公式重產(帶 _d 導數)
        sk['animations']['Idle']['bones'].update(params_tl(P, P['dur']))
    # 讀回 atlas 的 region 像素(chains 需要 alpha)
    page = cv2.imread(a.out + '/jiuwei.png', -1); lines = open(a.out + '/jiuwei.atlas').read().split('\n')
    reg = {}
    for i, L in enumerate(lines):
        if L and not L.startswith(' ') and i + 2 < len(lines) and lines[i + 2].strip().startswith('xy'):
            x, y = map(int, lines[i + 2].split(':')[1].split(',')); w, h = map(int, lines[i + 3].split(':')[1].split(','))
            reg[L] = page[y:y + h, x:x + w]
    info = {}
    for ch in cfg.get('chains', []):
        if cfg.get('weight_renorm'): ch['_weight_renorm'] = True
        ch['_img'] = reg[ch['slot']]; info[ch['slot']] = add_chain(sk, ch, a.out)
    if cfg.get('smooth') and ct: smooth_all(sk, mode=cfg['smooth'])
    if ct: ct.strip_last_frame_curves(sk['animations']['Idle'])
    for ea in cfg.get('extra_anims', []):
        d = add_extra_anim(sk, ea, P, cfg.get('chains', []))
        if cfg.get('smooth') and ct: smooth_all(sk, ea['name'], d, mode=cfg['smooth'])
        if ct: ct.strip_last_frame_curves(sk['animations'][ea['name']])
    for sn, vis in cfg.get('slot_vis', {}).items():
        # chunk400 (d2):幀相依顯示件。setup 隱藏(attachment null),各動畫以 attachment timeline 開/關(step)。
        # vis = {"setup": false, "<anim>": [[time, true|false], ...]}(未列的動畫 = 全程隱藏)
        for s in sk['slots']:
            if s['name'] == sn and not vis.get('setup', False): s['attachment'] = None
        for an, keys in vis.items():
            if an == 'setup' or an not in sk['animations']: continue
            sk['animations'][an].setdefault('slots', {})[sn] = {'attachment': [{'time': round(float(t), 4), 'name': sn if on else None} for t, on in keys]}
    strip_d(sk); sk.pop('_dur'); sk['skeleton']['hash'] = 'jiuwei_rig_v2'
    json.dump(sk, open(a.out + '/jiuwei.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    if cfg.get('alpha_bleed'):
        # chunk356:atlas α=0 texel 的 RGB 原為近黑 → straight-alpha 雙線性取樣在「動起來的次像素切邊」混進黑 → 1px 暗線
        # (Head_Tilt y=215/x=261 實測 RGB ≈ 72% 鄰點)。逐 region 向外擴色 N 圈(只改 α=0 texel,setup 1:1 取樣不變)。
        n_it = int(cfg['alpha_bleed']) if not isinstance(cfg['alpha_bleed'], bool) else 4
        for L, i in [(L, i) for i, L in enumerate(lines) if L in reg]:
            x, y = map(int, lines[i + 2].split(':')[1].split(',')); w, h = map(int, lines[i + 3].split(':')[1].split(','))
            kt = int(cfg.get('alpha_bleed_known', 0))  # chunk360:α≤kt 的近透明 texel(常為近黑 RGB)也視為未知、一併擴色 → 否則它們把黑帶進切邊雙線性
            r = page[y:y + h, x:x + w]; known = (r[..., 3] > kt).astype(np.float32); rgb = r[..., :3].astype(np.float32)
            for _ in range(n_it):
                cs = cv2.boxFilter(rgb * known[..., None], -1, (3, 3), normalize=False, borderType=cv2.BORDER_CONSTANT)
                cn = cv2.boxFilter(known, -1, (3, 3), normalize=False, borderType=cv2.BORDER_CONSTANT)
                new = (known == 0) & (cn > 0)
                rgb[new] = cs[new] / cn[new][:, None]; known[new] = 1
            r[..., :3] = np.where((r[..., 3] <= kt)[..., None], np.clip(np.round(rgb), 0, 255).astype(np.uint8), r[..., :3])
        # 第二段:region 內容貼齊 rect 邊(框裁切件,如 rest_sleeve_r 左上 L 角)時,取樣會越過 rect 讀到 2px 打包間隙 → 間隙也擴色
        inrect = np.zeros(page.shape[:2], bool)
        for L, i in [(L, i) for i, L in enumerate(lines) if L in reg]:
            x, y = map(int, lines[i + 2].split(':')[1].split(',')); w, h = map(int, lines[i + 3].split(':')[1].split(','))
            inrect[y:y + h, x:x + w] = True
        known = (inrect & (page[..., 3] > 0)).astype(np.float32); rgb = page[..., :3].astype(np.float32)
        for _ in range(2):
            cs = cv2.boxFilter(rgb * known[..., None], -1, (3, 3), normalize=False, borderType=cv2.BORDER_CONSTANT)
            cn = cv2.boxFilter(known, -1, (3, 3), normalize=False, borderType=cv2.BORDER_CONSTANT)
            new = (known == 0) & (cn > 0) & ~inrect
            rgb[new] = cs[new] / cn[new][:, None]; known[new] = 1
        gap = ~inrect & (known > 0); page[gap, :3] = np.clip(np.round(rgb[gap]), 0, 255).astype(np.uint8)
        cv2.imwrite(a.out + '/jiuwei.png', page)
    print(json.dumps({'bones': len(sk['bones']), 'chains': info}))

if __name__ == '__main__': main()
