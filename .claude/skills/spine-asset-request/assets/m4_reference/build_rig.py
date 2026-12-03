"""M4 Spine 3.8 建置:layers/ + fx/ → <out>/symbol_m4.{json,atlas,png}
python scripts/build_rig.py --layers layers --fx fx --out spine/dev [--atlas-scale 0.5] [--unit 1.0] [--params p.json]
座標:原圖像素 (x 右, y 下) → spine world ((x-OX), (OY-y)) * unit;(OX,OY) = 盤面格中心對應的原圖座標。
- 腳:2 骨(大腿/小腿)weighted mesh,根部權重給 body(貼身不動);IK 目標掛 root(爪子踩地)
- 頭/背甲/鰲牙/底墊:剛體 region
- 特效:眼光、玉紋光(加法混合,靜止 alpha 0);掃光帶用 clipping(背甲輪廓)
"""
import json, math, os, argparse, copy
import cv2, numpy as np

import sys
sys.path.insert(0, os.path.dirname(__file__))
from geo import OX, OY, LEGS, PIVOT, FANG_TIP
NAME = 'symbol_m4'

DRAW = ['under', 'L1', 'R1', 'L2', 'R2', 'L3', 'R3', 'shell', 'jade_glow', 'shine_clip', 'shine',
        'head', 'eye_glow_L', 'eye_glow_R', 'fang_L', 'fang_R']
LEG_ORDER = ['L1', 'R1', 'L2', 'R2', 'L3', 'R3']
FK_LEGS = {'R1', 'R2', 'L1'}   # 大腿躺在殼緣下的後腳:不用 IK(IK 會轉整條大腿,把殼緣下拉開)
TRIPOD = {'L1': 0, 'R2': 0, 'L3': 0, 'R1': 1, 'L2': 1, 'R3': 1}   # 三腳步態:兩組輪流踏

# ---------------- 動畫參數(迭代調這裡;位移單位 = 原圖 px) ----------------
PARAMS = {
    'dur': 0.8,
    'clack': 0.34,
    'body_ty': [[0, 0], [0.10, -14], [0.22, 46], [0.34, 32], [0.48, 40], [0.66, 6], [0.8, 0]],
    'body_s': [[0, 1, 1], [0.10, 1.03, 0.95], [0.22, 0.98, 1.05], [0.34, 1.01, 0.99], [0.50, 1, 1.01], [0.8, 1, 1]],
    'shell_s': [[0, 1, 1], [0.12, 1, 1], [0.24, 1.02, 1.02], [0.40, 1, 1], [0.8, 1, 1]],
    'head_rot': [[0, 0], [0.10, 2], [0.22, -3], [0.34, 1.5], [0.50, -1], [0.66, 0.5], [0.8, 0]],
    'head_s': [[0, 1], [0.10, 0.985], [0.22, 1.06], [0.34, 1.03], [0.55, 1.02], [0.8, 1]],
    'head_ty': [[0, 0], [0.10, 4], [0.22, -8], [0.34, -4], [0.8, 0]],
    # 鰲牙(倒牙,12/03 使用者確認):以刃中段為軸。正值=張開(上方倒牙尖往外分開、下端往內);負值=咬合(倒牙尖往中間夾)
    # 節奏沿用定案版:蓄力微夾 → 0.24 張開 → 0.34 猛夾(clack)→ 回彈 → 0.52 再張 → 0.56 小咬 → 回位
    'fang_open': [[0, 0], [0.10, -3], [0.24, 14], [0.30, 14], [0.34, -9], [0.40, 3], [0.47, -2], [0.52, 6], [0.56, -5], [0.64, 1], [0.8, 0]],
    'eye_a': [[0, 0], [0.10, 0.3], [0.20, 0.95], [0.36, 0.65], [0.50, 0.8], [0.70, 0.15], [0.8, 0]],
    'eye_s': [[0, 0.5], [0.20, 0.82], [0.36, 0.66], [0.8, 0.55]],
    'jade_a': [[0, 0], [0.26, 0], [0.40, 0.85], [0.52, 0.5], [0.62, 0.7], [0.8, 0]],
    'shine_a': [[0, 0], [0.28, 0], [0.30, 0.85], [0.56, 0.85], [0.58, 0], [0.8, 0]],
    'shine_x': [[0.28, -650, 160], [0.58, 650, -160]],
    'leg_in': 8, 'leg_spread': 40, 'tap_lift': 28, 'leg_gain': {'L1': 0.5, 'R1': 0.5, 'L2': 0.65, 'R2': 0.75, 'L3': 1.0, 'R3': 1.0}, 'tap_start': 0.38, 'tap_group_gap': 0.11, 'tap_len': 0.10,
}


def W(p, unit):
    return ((p[0] - OX) * unit, (OY - p[1]) * unit)


def rot2(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def load_rgba(p):
    return cv2.imread(p, cv2.IMREAD_UNCHANGED)


def prep_region(img, S, bleed=2):
    """atlas 用貼圖:預乘 alpha 縮圖再還原(透明區的原圖顏色不會被平均進邊緣 → 沒有別的部件色光暈);
    透明區只留 bleed px 的「自身」外擴色(直通 alpha 雙線性取樣不會出黑邊),其餘 RGB 清 0
    (就算被當成預乘 alpha 渲染,也不會整塊浮出矩形亮塊)。"""
    size = (max(1, round(img.shape[1] * S)), max(1, round(img.shape[0] * S)))
    a = img[:, :, 3].astype(np.float32) / 255.0
    pm = img[:, :, :3].astype(np.float32) * a[..., None]
    pm_s = cv2.resize(pm, size, interpolation=cv2.INTER_AREA)
    a_s = cv2.resize(a, size, interpolation=cv2.INTER_AREA)
    if pm_s.ndim == 2: pm_s = pm_s[..., None]
    solid = a_s > 1.0 / 255
    rgb = np.zeros_like(pm_s)
    rgb[solid] = pm_s[solid] / a_s[solid][:, None]
    if bleed > 0:
        k = 2 * bleed + 1
        num = cv2.blur(pm_s, (k, k)); den = cv2.blur(a_s, (k, k))
        ring = (cv2.dilate(solid.astype(np.uint8), np.ones((k, k), np.uint8)) > 0) & ~solid & (den > 1e-4)
        rgb[ring] = num[ring] / den[ring][:, None]
    out = np.zeros((size[1], size[0], 4), np.uint8)
    out[:, :, :3] = np.clip(rgb + 0.5, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(a_s * 255 + 0.5, 0, 255).astype(np.uint8)
    out[:, :, 3][~solid] = 0
    return out


def build(args, P):
    U = args.unit
    man = json.load(open(os.path.join(args.layers, 'manifest.json'), encoding='utf-8'))
    parts = {p['id']: (load_rgba(os.path.join(args.layers, p['file'])), tuple(p['offset'])) for p in man['parts']}
    fx = json.load(open(os.path.join(args.fx, 'fx_manifest.json')))
    parts['jade_glow'] = (load_rgba(os.path.join(args.fx, fx['jade_glow']['file'])), tuple(fx['jade_glow']['offset']))
    eye_img = load_rgba(os.path.join(args.fx, 'eye_glow.png'))
    shine_img = load_rgba(os.path.join(args.fx, 'shine.png'))

    # ---------- bones ----------
    bones, world = [], {}   # world[name] = (x, y, rot)

    def add_bone(name, parent, pos_img=None, rot=0.0, length=0.0, pos_world=None):
        wx, wy = pos_world if pos_world is not None else W(pos_img, U)
        b = {'name': name}
        if parent:
            px, py, pr = world[parent]
            lx, ly = rot2((wx - px, wy - py), -pr)
            b.update({'parent': parent, 'x': round(lx, 3), 'y': round(ly, 3)})
            if abs(rot - pr) > 1e-6:
                b['rotation'] = round(rot - pr, 4)
        if length:
            b['length'] = round(length, 3)
        bones.append(b); world[name] = (wx, wy, rot)

    add_bone('root', None, pos_world=(0.0, 0.0))
    add_bone('body', 'root', PIVOT['body'])
    add_bone('shell', 'body', PIVOT['shell'])
    add_bone('shine', 'shell', pos_world=(world['shell'][0] + P['shine_x'][0][1] * U, world['shell'][1] + P['shine_x'][0][2] * U))
    add_bone('head', 'body', PIVOT['head'])
    for e in ('eye_L', 'eye_R'):
        add_bone(e, 'head', PIVOT[e])
    for f in ('fang_L', 'fang_R'):   # 骨朝向刃尖(長度=到尖端),量測用
        img, (ox, oy) = parts[f]; ys, xs = np.nonzero(img[:, :, 3] > 128)
        d = np.hypot(xs + ox - PIVOT[f][0], ys + oy - PIVOT[f][1]); k = int(np.argmax(d))
        pv, tp = W(PIVOT[f], U), W((xs[k] + ox, ys[k] + oy), U)
        add_bone(f, 'head', PIVOT[f], rot=math.degrees(math.atan2(tp[1] - pv[1], tp[0] - pv[0])),
                 length=math.hypot(tp[0] - pv[0], tp[1] - pv[1]))
        add_bone(f + '_tip', f, FANG_TIP[f], rot=world[f][2])   # 倒牙尖位置(量測用,不掛圖)
    ik, leg_geo = [], {}
    for lg, g in LEGS.items():
        img, (ox, oy) = parts[lg]
        a = img[:, :, 3] > 128
        ys, xs = np.nonzero(a)
        d = np.hypot(xs + ox - g['root'][0], ys + oy - g['root'][1])
        k = int(np.argmax(d)); tip = (float(xs[k] + ox), float(ys[k] + oy))
        r, kn = W(g['root'], U), W(g['knee'], U); tp = W(tip, U)
        a1 = math.degrees(math.atan2(kn[1] - r[1], kn[0] - r[0])); l1 = math.hypot(kn[0] - r[0], kn[1] - r[1])
        a2 = math.degrees(math.atan2(tp[1] - kn[1], tp[0] - kn[0])); l2 = math.hypot(tp[0] - kn[0], tp[1] - kn[1])
        add_bone(lg + '_up', 'body', pos_world=r, rot=a1, length=l1)
        add_bone(lg + '_lo', lg + '_up', pos_world=kn, rot=a2, length=l2)
        if lg not in FK_LEGS:
            add_bone(lg + '_tgt', 'body', pos_world=tp)   # 掛 body:撐起時整隻彈起,腳根不被撕開
            cross = (kn[0] - r[0]) * (tp[1] - kn[1]) - (kn[1] - r[1]) * (tp[0] - kn[0])
            ik.append({'name': 'ik_' + lg, 'order': len(ik), 'bones': [lg + '_up', lg + '_lo'], 'target': lg + '_tgt', 'bendPositive': bool(cross > 0)})
        leg_geo[lg] = dict(root=g['root'], knee=g['knee'], tip=tip, l1=l1 / U, side=g['side'],
                           lever=((tp[0] - kn[0]) / U, (tp[1] - kn[1]) / U))

    # ---------- atlas ----------
    S = args.atlas_scale
    regions = {k: v[0] for k, v in parts.items()}
    regions['eye_glow'] = eye_img; regions['shine'] = shine_img
    scaled = {k: prep_region(v, S) for k, v in regions.items()}
    order = sorted(scaled, key=lambda n: -scaled[n].shape[0])
    pw = 256
    while True:
        x = y = sh = 0; pos = {}; ok = True
        for n in order:
            h, w = scaled[n].shape[:2]
            if w + 2 > pw: ok = False; break
            if x + w + 2 > pw: x = 0; y += sh + 2; sh = 0
            pos[n] = (x, y); x += w + 2; sh = max(sh, h)
        ph = y + sh
        if ok and ph <= pw: break
        pw *= 2
    ph = 1 << (ph - 1).bit_length()
    page = np.zeros((ph, pw, 4), np.uint8)
    for n, (px, py) in pos.items():
        im = scaled[n]; page[py:py + im.shape[0], px:px + im.shape[1]] = im
    os.makedirs(args.out, exist_ok=True)
    cv2.imwrite(os.path.join(args.out, NAME + '.png'), page)
    at = ['', NAME + '.png', f'size: {pw},{ph}', 'format: RGBA8888', 'filter: Linear,Linear', 'repeat: none']
    for n in regions:
        h, w = scaled[n].shape[:2]; px, py = pos[n]
        at += [n, '  rotate: false', f'  xy: {px}, {py}', f'  size: {w}, {h}', f'  orig: {w}, {h}', '  offset: 0, 0', '  index: -1']
    open(os.path.join(args.out, NAME + '.atlas'), 'w').write('\n'.join(at) + '\n')

    # ---------- slots & attachments ----------
    bidx = {b['name']: i for i, b in enumerate(bones)}
    slot_bone = {'under': 'body', 'shell': 'shell', 'jade_glow': 'shell', 'shine_clip': 'shell', 'shine': 'shine', 'head': 'head',
                 'eye_glow_L': 'eye_L', 'eye_glow_R': 'eye_R', 'fang_L': 'fang_L', 'fang_R': 'fang_R'}
    for lg in LEGS: slot_bone[lg] = lg + '_up'
    slots, skin = [], {}

    def region_att(name, region, bone, img_shape, center_img=None, center_world=None, rot=0.0):
        h, w = img_shape[:2]
        cx, cy = center_world if center_world is not None else W(center_img, U)
        bx, by, br = world[bone]
        lx, ly = rot2((cx - bx, cy - by), -br)
        d = {'x': round(lx, 3), 'y': round(ly, 3), 'width': round(w * U, 3), 'height': round(h * U, 3)}
        if region != name: d['path'] = region
        if abs(rot - br) > 1e-6: d['rotation'] = round(rot - br, 3)
        return d

    for n in DRAW:
        s = {'name': n, 'bone': slot_bone[n], 'attachment': n}
        if n in ('jade_glow', 'eye_glow_L', 'eye_glow_R', 'shine'):
            s['color'] = 'ffffff00'; s['blend'] = 'additive'
        slots.append(s)
        if n in ('under', 'shell', 'head', 'fang_L', 'fang_R', 'jade_glow'):
            img, (ox, oy) = parts[n]; h, w = img.shape[:2]
            skin[n] = {n: region_att(n, n, slot_bone[n], img.shape, center_img=(ox + w / 2, oy + h / 2))}
        elif n.startswith('eye_glow'):
            e = 'eye_L' if n.endswith('L') else 'eye_R'
            skin[n] = {n: region_att(n, 'eye_glow', e, eye_img.shape, center_world=world[e][:2])}
        elif n == 'shine':
            skin[n] = {n: region_att(n, 'shine', 'shine', shine_img.shape, center_world=world['shine'][:2], rot=-28)}
        elif n == 'shine_clip':
            img, (ox, oy) = parts['shell']
            # 背甲輪廓(去掉補墊區:用原圖帶內的 alpha>200,再收 4px 避免掃光溢出描邊)
            a = (img[:, :, 3] > 200).astype(np.uint8)
            a = cv2.erode(a, np.ones((9, 9), np.uint8))
            cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            c = max(cs, key=cv2.contourArea)
            c = cv2.approxPolyDP(c, 5, True)[:, 0, :]
            bx, by, br = world['shell']
            vv = []
            for (x, y) in c[::-1]:  # 逆時針
                wx, wy = W((x + ox, y + oy), U)
                lx, ly = rot2((wx - bx, wy - by), -br); vv += [round(lx, 2), round(ly, 2)]
            skin[n] = {n: {'type': 'clipping', 'end': 'shine', 'vertexCount': len(c), 'vertices': vv, 'color': 'ce3a3aff'}}
        elif n in LEGS:
            skin[n] = {n: leg_mesh(n, parts[n], leg_geo[n], world, bidx, U, args.grid)}

    # ---------- animation ----------
    anim = make_anim(P, world, leg_geo, U)
    sk = {'skeleton': {'hash': NAME, 'spine': '3.8.99', 'x': -OX * U, 'y': -(1111 - OY) * U, 'width': 1108 * U, 'height': 1111 * U, 'images': './'},
          'bones': bones, 'slots': slots, 'ik': ik, 'skins': [{'name': 'default', 'attachments': skin}],
          'events': {'clack': {}}, 'animations': {'win': anim}}
    json.dump(sk, open(os.path.join(args.out, NAME + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return sk, leg_geo


def leg_mesh(n, part, g, world, bidx, U, grid):
    img, (ox, oy) = part
    H, Wd = img.shape[:2]
    a = (img[:, :, 3] > 0).astype(np.uint8)
    xs = np.unique(np.r_[np.arange(0, Wd, grid), Wd]); ys = np.unique(np.r_[np.arange(0, H, grid), H])
    ad = cv2.dilate(a, np.ones((3, 3), np.uint8))
    vid = -np.ones((len(ys), len(xs)), int); verts, tris = [], []
    keep = np.zeros((len(ys) - 1, len(xs) - 1), bool)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            keep[j, i] = ad[ys[j]:ys[j + 1] + 1, xs[i]:xs[i + 1] + 1].any()
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            if not keep[j, i]: continue
            for jj, ii in ((j, i), (j, i + 1), (j + 1, i), (j + 1, i + 1)):
                if vid[jj, ii] < 0: vid[jj, ii] = len(verts); verts.append((xs[ii], ys[jj]))
            A, B, C, D = vid[j, i], vid[j, i + 1], vid[j + 1, i], vid[j + 1, i + 1]
            tris += [A, C, B, B, C, D]
    Pimg = np.array(verts, float) + [ox, oy]
    # 沿 根→膝→尖 的弧長參數
    r, k, t = map(np.array, (g['root'], g['knee'], g['tip']))
    def proj(p, a, b):
        ab = b - a; u = np.clip(((p - a) @ ab) / (ab @ ab), -0.5, 1.0); q = a + np.outer(u, ab)
        return u * np.linalg.norm(ab), np.linalg.norm(p - q, axis=1)
    s1, d1 = proj(Pimg, r, k); s2, d2 = proj(Pimg, k, t)
    L1 = np.linalg.norm(k - r)
    s = np.where(d1 <= d2, s1, L1 + np.maximum(s2, 0))
    wb = 1 - smoothstep(-12, 30, s)              # 根部藏在殼下:給 body
    wl = smoothstep(L1 - 16, L1 + 16, s)         # 膝以下:小腿
    wu = np.clip(1 - wb - wl, 0, 1)
    tot = wb + wu + wl; wb, wu, wl = wb / tot, wu / tot, wl / tot
    bset = [('body', wb), (n + '_up', wu), (n + '_lo', wl)]
    vout = []
    for vi in range(len(Pimg)):
        wx, wy = W(Pimg[vi], U)
        infl = [(bn, float(ww[vi])) for bn, ww in bset if ww[vi] > 1e-3]
        sw = sum(x[1] for x in infl)
        vout.append(len(infl))
        for bn, ww in infl:
            bx, by, br = world[bn]
            lx, ly = rot2((wx - bx, wy - by), -br)
            vout += [bidx[bn], round(lx, 3), round(ly, 3), round(ww / sw, 4)]
    uvs = []
    for (x, y) in verts: uvs += [round(x / Wd, 5), round(y / H, 5)]
    return {'type': 'mesh', 'uvs': uvs, 'triangles': [int(q) for q in tris], 'vertices': vout, 'hull': 0,
            'width': round(Wd * U, 2), 'height': round(H * U, 2)}


# ---------------- 曲線:一次性動畫的平滑(端點速度 0,中段 Catmull-Rom 穿透) ----------------
def smooth(keys, fields):
    n = len(keys)
    if n < 2: return keys
    ts = [k['time'] for k in keys]
    def val(i, f): return keys[i][f]
    for i in range(n - 1):
        for f_ in ('curve', 'c2', 'c3', 'c4'): keys[i].pop(f_, None)
    if n == 2:
        keys[0].update({'curve': 0.42, 'c2': 0, 'c3': 0.58, 'c4': 1}); return keys
    # 主欄位 = 變化最大的欄位
    f = max(fields, key=lambda q: max(val(i, q) for i in range(n)) - min(val(i, q) for i in range(n)))
    vs = [val(i, f) for i in range(n)]
    m = [0.0] * n
    for i in range(1, n - 1):
        a, b = vs[i] - vs[i - 1], vs[i + 1] - vs[i]
        if a * b <= 0: m[i] = 0.0               # 極值:自然減速
        else: m[i] = (vs[i + 1] - vs[i - 1]) / (ts[i + 1] - ts[i - 1])
    for i in range(n - 1):
        dt, dv = ts[i + 1] - ts[i], vs[i + 1] - vs[i]
        if abs(dv) < 1e-6 or dt <= 0:
            keys[i].update({'curve': 0.33, 'c2': 0, 'c3': 0.67, 'c4': 1}); continue
        c2 = max(-0.5, min(1.5, (m[i] * dt / 3) / dv)); c4 = max(-0.5, min(1.5, 1 - (m[i + 1] * dt / 3) / dv))
        keys[i].update({'curve': 0.3333, 'c2': round(c2, 4), 'c3': 0.6667, 'c4': round(c4, 4)})
    return keys


def make_anim(P, world, leg_geo, U):
    dur = P['dur']; bones, slots = {}, {}
    T = lambda t: round(t, 4)
    bones['body'] = {'translate': smooth([{'time': T(t), 'x': 0, 'y': round(v * U, 3)} for t, v in P['body_ty']], ['y']),
                     'scale': smooth([{'time': T(t), 'x': sx, 'y': sy} for t, sx, sy in P['body_s']], ['x', 'y'])}
    bones['shell'] = {'scale': smooth([{'time': T(t), 'x': sx, 'y': sy} for t, sx, sy in P['shell_s']], ['x', 'y'])}
    bones['head'] = {'rotate': smooth([{'time': T(t), 'angle': v} for t, v in P['head_rot']], ['angle']),
                     'scale': smooth([{'time': T(t), 'x': v, 'y': v} for t, v in P['head_s']], ['x']),
                     'translate': smooth([{'time': T(t), 'x': 0, 'y': round(v * U, 3)} for t, v in P['head_ty']], ['y'])}
    # 鰲牙:咬合段用快速曲線(不平滑,保留「啪」的力道)
    def fang(sign):
        # spine 正角＝逆時針:fang_L 逆時針＝倒牙尖往左(外)＝張開;fang_R 相反
        ks = [{'time': T(t), 'angle': round(sign * v, 3)} for t, v in P['fang_open']]
        return smooth(ks, ['angle'])
    bones['fang_L'] = {'rotate': fang(1)}
    bones['fang_R'] = {'rotate': fang(-1)}
    for e in ('eye_L', 'eye_R'):
        bones[e] = {'scale': smooth([{'time': T(t), 'x': v, 'y': v} for t, v in P['eye_s']], ['x'])}
    def acol(keys):
        out = [{'time': T(t), 'color': 'ffffff%02x' % int(round(max(0, min(1, a)) * 255))} for t, a in keys]
        for k in out[:-1]: k.update({'curve': 0.25, 'c2': 0, 'c3': 0.75, 'c4': 1})
        return out
    slots['eye_glow_L'] = {'color': acol(P['eye_a'])}
    slots['eye_glow_R'] = {'color': acol(P['eye_a'])}
    slots['jade_glow'] = {'color': acol(P['jade_a'])}
    slots['shine'] = {'color': acol(P['shine_a'])}
    sx = P['shine_x']
    bones['shine'] = {'translate': [{'time': 0, 'x': 0, 'y': 0}, {'time': T(sx[0][0]), 'x': 0, 'y': 0, 'curve': 0.3, 'c2': 0, 'c3': 0.7, 'c4': 1},
                                    {'time': T(sx[1][0]), 'x': round((sx[1][1] - sx[0][1]) * U, 2), 'y': round((sx[1][2] - sx[0][2]) * U, 2)},
                                    {'time': dur, 'x': round((sx[1][1] - sx[0][1]) * U, 2), 'y': round((sx[1][2] - sx[0][2]) * U, 2)}]}
    bones['shine']['translate'][0].update({'curve': 'stepped'})
    bones['shine']['translate'][2].update({'curve': 'stepped'})
    # 腳:IK 目標(爪尖)— 蓄力內收 → 外撐 → 依序踏步 → 回位
    for idx, lg in enumerate(LEG_ORDER):
        sd = leg_geo[lg]['side']
        ti = P['tap_start'] + TRIPOD[lg] * P['tap_group_gap'] + (idx % 2) * 0.012   # 同組微錯開,避免機械感
        gn = P.get('leg_gain', {}).get(lg, 1.0); sp, li = P['leg_spread'] * gn, P['tap_lift'] * gn   # 貼殼緣的後腳動得少
        ks = [(0, 0, 0), (0.10, -sd * P['leg_in'], 0), (0.22, sd * sp, 0), (ti, sd * sp, 0),
              (ti + P['tap_len'] * 0.45, sd * (sp + 6), li), (ti + P['tap_len'], sd * sp, 0), (0.68, sd * sp * 0.2, 0), (dur, 0, 0)]
        ks = sorted(ks)
        if lg in FK_LEGS:
            # 貼殼緣的後腳:大腿固定跟身體,只在膝蓋轉小腿。爪尖位移 d 換成小腿角度 dθ = (v × d) / |v|²(v = 膝→爪尖)
            vx, vy = leg_geo[lg]['lever']; v2 = vx * vx + vy * vy
            ang = lambda x, y: round(math.degrees((vx * y - vy * x) / v2), 3)
            bones[lg + '_lo'] = {'rotate': smooth([{'time': T(t), 'angle': ang(x, y)} for t, x, y in ks], ['angle'])}
        else:
            bones[lg + '_tgt'] = {'translate': smooth([{'time': T(t), 'x': round(x * U, 3), 'y': round(y * U, 3)} for t, x, y in ks], ['x', 'y'])}
    for tl in list(bones.values()) + list(slots.values()):
        for prop in tl.values():
            for f_ in ('curve', 'c2', 'c3', 'c4'): prop[-1].pop(f_, None)
    return {'slots': slots, 'bones': bones, 'events': [{'time': T(P['clack']), 'name': 'clack'}]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--layers', default='layers'); ap.add_argument('--fx', default='fx'); ap.add_argument('--out', default='spine/dev')
    ap.add_argument('--atlas-scale', type=float, default=0.5); ap.add_argument('--unit', type=float, default=1.0)
    ap.add_argument('--grid', type=int, default=24); ap.add_argument('--params')
    a = ap.parse_args()
    P = copy.deepcopy(PARAMS)
    if a.params:
        P.update(json.load(open(a.params)))
    sk, lg = build(a, P)
    print(json.dumps({'bones': len(sk['bones']), 'slots': len(sk['slots']), 'ik': [(i['name'], i['bendPositive']) for i in sk['ik']],
                      'tips': {k: [round(v['tip'][0]), round(v['tip'][1])] for k, v in lg.items()}}))
