"""用美術分層(layers_art/)建 Spine 3.8:動作節奏沿用 build_rig.py 的 PARAMS(12/02 定案),
倒牙 18°(12/03 看板決定)＋蓄力時兩支倒牙一起上移、收尾回位(12/03 看板備註)。
python scripts/build_rig_art.py --layers layers_art --fx fx_art --out spine/art_dev [--atlas-scale 0.5] [--unit 1.0]
- 每個美術圖層一個 slot,繪製順序＝美術順序(由下往上);眼光、玉紋光、掃光照舊疊上
- 腳:三段(大腿 up/小腿 lo/爪 claw)剛體;關節來自 art_geo.json(相鄰段重疊質心);L2/L3/R3 IK、L1/R1/R2 FK
- 倒牙支點＝使用者標的綠圈(在美術的安裝臂裡);安裝臂掛在刃的骨上一起轉,整體上移用父層 fang_X_mount 骨
- 圖片尺寸讀 manifest.json 的 size;--src 指原圖(預設 layers 上兩層的 Symbol_M4.png),用來限制墊底在原剪影內
"""
import sys, os, json, math, copy, argparse
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_rig as BR
from build_rig import W, rot2, smooth, prep_region, make_anim, PARAMS, LEG_ORDER, FK_LEGS, OX, OY, NAME
from geo import PIVOT

ap = argparse.ArgumentParser()
ap.add_argument('--layers', default='layers_art'); ap.add_argument('--fx', default='fx_art'); ap.add_argument('--out', default='spine/art_dev')
ap.add_argument('--atlas-scale', type=float, default=0.5); ap.add_argument('--unit', type=float, default=1.0); ap.add_argument('--params'); ap.add_argument('--src')
a = ap.parse_args(); U = a.unit
P = copy.deepcopy(PARAMS)
P['fang_open'] = [[0, 0], [0.10, -3], [0.24, 18], [0.30, 18], [0.34, -9], [0.40, 3], [0.47, -2], [0.52, 7], [0.56, -5], [0.64, 1], [0.8, 0]]
P['fang_up'] = [[0, 0], [0.10, 22], [0.62, 22], [0.80, 0]]   # 原圖 px:蓄力時上移、收尾回位
if a.params: P.update(json.load(open(a.params)))

man = json.load(open(os.path.join(a.layers, 'manifest.json'), encoding='utf-8'))
G = json.load(open(os.path.join(a.layers, 'art_geo.json')))
IW, IH = man['size']
parts = {p['id']: (cv2.imread(os.path.join(a.layers, p['file']), -1), tuple(p['offset'])) for p in man['parts']}
order = [p['id'] for p in sorted(man['parts'], key=lambda p: p['order'])]
fx = json.load(open(os.path.join(a.fx, 'fx_manifest.json')))
# 腳根墊底(root_backing):每隻腳根 70px 內、大腿範圍外擴 18px,扣掉美術已有的背甲/核心暗層/頭,
# 填核心暗層的顏色;靜止時被腳蓋住看不到,腳張開時才墊在縫裡
def _full(pid):
    im, (ox, oy) = parts[pid]; c = np.zeros((IH, IW, 4), np.uint8); c[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im; return c
_cover = np.zeros((IH, IW), bool)
for _k in ('under', 'shell', 'head'): _cover |= _full(_k)[:, :, 3] > 200
_inner = _full('under'); _dark = _inner[:, :, :3][(_inner[:, :, 3] > 250)]
_col = np.median(_dark[np.argsort(_dark.sum(1))[:len(_dark) // 2]], 0)
_bk = np.zeros((IH, IW), np.uint8); _yy, _xx = np.mgrid[:IH, :IW]
for _lg, _g in G['legs'].items():
    _th = (_full(_lg + '_up')[:, :, 3] > 0).astype(np.uint8)
    _near = np.hypot(_xx - _g['root'][0], _yy - _g['root'][1]) < 90
    _bk |= ((cv2.dilate(_th, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))) > 0) & _near).astype(np.uint8)
_src = cv2.imread(a.src or os.path.join(os.path.dirname(os.path.abspath(a.layers)), '..', 'Symbol_M4.png'), -1)
_sil = cv2.morphologyEx((_src[:, :, 3] > 128).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)) > 0
for _f in ('fang_L', 'fang_R'):   # 倒牙上移/轉動時,刃上半段旁邊會露出的地方
    _px, _py = PIVOT[_f]; _tx, _ty = G['fang_tip'][_f]
    _seg = np.zeros((IH, IW), np.uint8); cv2.line(_seg, (int(_px), int(_py) + 40), (int(_tx), int(_ty)), 1, 140)
    _body = np.zeros((IH, IW), np.uint8)   # 不含倒牙的身體範圍(閉運算填掉身體與腳之間的縫)
    for _k in parts:
        if not _k.startswith('fang'): _body |= (_full(_k)[:, :, 3] > 128).astype(np.uint8)
    _body = cv2.morphologyEx(_body, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) > 0
    _bk |= (_seg > 0) & _sil & (_yy < _py - 10)   # 只墊支點以上(刃上半段);支點以下不墊(否則倒牙上移時下半段留下暗色殘影)
_bk = (_bk > 0) & ~_cover & (cv2.erode(_sil.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)   # 只在原剪影內:靜止時完全看不到
_soft = np.clip(cv2.GaussianBlur(_bk.astype(np.float32), (0, 0), 3) * 1.6, 0, 1)
_bkimg = np.zeros((IH, IW, 4), np.uint8); _bkimg[:, :, :3] = _col.astype(np.uint8); _bkimg[:, :, 3] = (_soft * 255).astype(np.uint8)
_ys, _xs = np.nonzero(_bkimg[:, :, 3] > 0)
parts['root_backing'] = (_bkimg[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1], (int(_xs.min()), int(_ys.min())))
order = ['root_backing'] + order
cv2.imwrite(os.path.join(a.layers, 'root_backing.png'), parts['root_backing'][0])
json.dump({'offset': list(parts['root_backing'][1])}, open(os.path.join(a.layers, 'root_backing.json'), 'w'))
parts['jade_glow'] = (cv2.imread(os.path.join(a.fx, fx['jade_glow']['file']), -1), tuple(fx['jade_glow']['offset']))
eye_img = cv2.imread(os.path.join(a.fx, 'eye_glow.png'), -1); shine_img = cv2.imread(os.path.join(a.fx, 'shine.png'), -1)

bones, world = [], {}
def add_bone(name, parent, pos_img=None, rot=0.0, length=0.0, pos_world=None):
    wx, wy = pos_world if pos_world is not None else W(pos_img, U)
    b = {'name': name}
    if parent:
        px, py, pr = world[parent]; lx, ly = rot2((wx - px, wy - py), -pr)
        b.update({'parent': parent, 'x': round(lx, 3), 'y': round(ly, 3)})
        if abs(rot - pr) > 1e-6: b['rotation'] = round(rot - pr, 4)
    if length: b['length'] = round(length, 3)
    bones.append(b); world[name] = (wx, wy, rot)
def ang(p0, p1):
    a0, a1 = W(p0, U), W(p1, U); return math.degrees(math.atan2(a1[1] - a0[1], a1[0] - a0[0])), math.hypot(a1[0] - a0[0], a1[1] - a0[1])

add_bone('root', None, pos_world=(0.0, 0.0))
add_bone('body', 'root', PIVOT['body'])
add_bone('shell', 'body', PIVOT['shell'])
add_bone('shine', 'shell', pos_world=(world['shell'][0] + P['shine_x'][0][1] * U, world['shell'][1] + P['shine_x'][0][2] * U))
add_bone('head', 'body', PIVOT['head'])
for e in ('L', 'R'):
    add_bone('eye_' + e, 'head', G['eyes'][e])          # 眼光(會縮放)
    add_bone('eye_' + e + '_img', 'head', G['eyes'][e])  # 眼睛本體(不縮放)
for f in ('fang_L', 'fang_R'):
    r, L = ang(PIVOT[f], G['fang_tip'][f])
    add_bone(f + '_mount', 'head', PIVOT[f])           # 安裝臂:蓄力上移(倒牙跟著它)
    add_bone(f, f + '_mount', PIVOT[f], rot=r, length=L)
    add_bone(f + '_tip', f, G['fang_tip'][f], rot=r)
ik, leg_geo = [], {}
for lg in LEG_ORDER:
    g = G['legs'][lg]
    if g['segments'] == 3:
        r1, l1 = ang(g['root'], g['knee']); r2, l2 = ang(g['knee'], g['ankle']); r3, l3 = ang(g['ankle'], g['tip'])
        add_bone(lg + '_up', 'body', g['root'], rot=r1, length=l1)
        add_bone(lg + '_lo', lg + '_up', g['knee'], rot=r2, length=l2)
        add_bone(lg + '_claw', lg + '_lo', g['ankle'], rot=r3, length=l3)
        end = g['ankle']; lever_from = g['knee']
    else:   # 後腳:腳一段＋爪;FK 時轉爪
        r1, l1 = ang(g['root'], g['ankle']); r3, l3 = ang(g['ankle'], g['tip'])
        add_bone(lg + '_up', 'body', g['root'], rot=r1, length=l1)
        add_bone(lg + '_lo', lg + '_up', g['ankle'], rot=r3, length=l3)
        add_bone(lg + '_claw', lg + '_lo', g['tip'], rot=r3)
        end = g['tip']; lever_from = g['ankle']
    if lg not in FK_LEGS and g['segments'] == 3:
        add_bone(lg + '_tgt', 'body', end)
        kn, an, rt = W(g['knee'], U), W(g['ankle'], U), W(g['root'], U)
        cross = (kn[0] - rt[0]) * (an[1] - kn[1]) - (kn[1] - rt[1]) * (an[0] - kn[0])
        ik.append({'name': 'ik_' + lg, 'order': len(ik), 'bones': [lg + '_up', lg + '_lo'], 'target': lg + '_tgt', 'bendPositive': bool(cross > 0)})
    leg_geo[lg] = {'side': g['side'], 'lever': (g['tip'][0] - lever_from[0], -(g['tip'][1] - lever_from[1]))}

# atlas
S = a.atlas_scale
regions = {k: v[0] for k, v in parts.items()}; regions['eye_glow'] = eye_img; regions['shine'] = shine_img
scaled = {k: prep_region(v, S) for k, v in regions.items()}
order_sz = sorted(scaled, key=lambda n: -scaled[n].shape[0]); pw = 256
while True:
    x = y = sh = 0; pos = {}; ok = True
    for n in order_sz:
        h, w = scaled[n].shape[:2]
        if w + 2 > pw: ok = False; break
        if x + w + 2 > pw: x = 0; y += sh + 2; sh = 0
        pos[n] = (x, y); x += w + 2; sh = max(sh, h)
    ph = y + sh
    if ok and ph <= pw: break
    pw *= 2
ph = 1 << (ph - 1).bit_length()
page = np.zeros((ph, pw, 4), np.uint8)
for n, (px, py) in pos.items(): im = scaled[n]; page[py:py + im.shape[0], px:px + im.shape[1]] = im
os.makedirs(a.out, exist_ok=True)
cv2.imwrite(os.path.join(a.out, NAME + '.png'), page)
at = ['', NAME + '.png', f'size: {pw},{ph}', 'format: RGBA8888', 'filter: Linear,Linear', 'repeat: none']
for n in regions:
    h, w = scaled[n].shape[:2]; px, py = pos[n]
    at += [n, '  rotate: false', f'  xy: {px}, {py}', f'  size: {w}, {h}', f'  orig: {w}, {h}', '  offset: 0, 0', '  index: -1']
open(os.path.join(a.out, NAME + '.atlas'), 'w').write('\n'.join(at) + '\n')

# slots:美術順序,特效插在對應位置
SLOT_BONE = {'root_backing': 'body', 'under': 'body', 'shell': 'shell', 'head': 'head', 'eye_L_img': 'eye_L_img', 'eye_R_img': 'eye_R_img',
             'fang_L': 'fang_L', 'fang_R': 'fang_R', 'fang_L_arm': 'fang_L', 'fang_R_arm': 'fang_R',   # 安裝臂和刃一起轉(否則轉動時臂會從刃側露出一塊暗色)
             'jade_glow': 'shell', 'shine_clip': 'shell', 'shine': 'shine', 'eye_glow_L': 'eye_L', 'eye_glow_R': 'eye_R'}
for lg in LEG_ORDER:
    for seg in ('up', 'lo', 'claw'):
        SLOT_BONE[f'{lg}_{seg}'] = f'{lg}_{seg}'
    if G['legs'][lg]['segments'] == 2: SLOT_BONE[f'{lg}_claw'] = f'{lg}_lo'
draw = []
for pid in order:
    draw.append(pid)
    if pid == 'shell': draw += ['jade_glow', 'shine_clip', 'shine']
    if pid == 'head': draw += ['eye_glow_L', 'eye_glow_R']
slots, skin = [], {}
def region_att(name, region, bone, shape, center_img=None, center_world=None, rot=0.0):
    h, w = shape[:2]; cx, cy = center_world if center_world is not None else W(center_img, U)
    bx, by, br = world[bone]; lx, ly = rot2((cx - bx, cy - by), -br)
    d = {'x': round(lx, 3), 'y': round(ly, 3), 'width': round(w * U, 3), 'height': round(h * U, 3)}
    if region != name: d['path'] = region
    if abs(rot - br) > 1e-6: d['rotation'] = round(rot - br, 3)
    return d
for n in draw:
    s = {'name': n, 'bone': SLOT_BONE[n], 'attachment': n}
    if n in ('jade_glow', 'eye_glow_L', 'eye_glow_R', 'shine'): s['color'] = 'ffffff00'; s['blend'] = 'additive'
    slots.append(s)
    if n in parts:
        img, (ox, oy) = parts[n]; h, w = img.shape[:2]
        skin[n] = {n: region_att(n, n, SLOT_BONE[n], img.shape, center_img=(ox + w / 2, oy + h / 2))}
    elif n.startswith('eye_glow'):
        e = 'eye_L' if n.endswith('L') else 'eye_R'
        skin[n] = {n: region_att(n, 'eye_glow', e, eye_img.shape, center_world=world[e][:2])}
    elif n == 'shine':
        skin[n] = {n: region_att(n, 'shine', 'shine', shine_img.shape, center_world=world['shine'][:2], rot=-28)}
    elif n == 'shine_clip':
        img, (ox, oy) = parts['shell']
        m = cv2.erode((img[:, :, 3] > 200).astype(np.uint8), np.ones((9, 9), np.uint8))
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        c = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 5, True)[:, 0, :]
        bx, by, br = world['shell']; vv = []
        for (x, y) in c[::-1]:
            wx, wy = W((x + ox, y + oy), U); lx, ly = rot2((wx - bx, wy - by), -br); vv += [round(lx, 2), round(ly, 2)]
        skin[n] = {n: {'type': 'clipping', 'end': 'shine', 'vertexCount': len(c), 'vertices': vv, 'color': 'ce3a3aff'}}

anim = make_anim(P, world, leg_geo, U)
T = lambda t: round(t, 4)
for f in ('fang_L', 'fang_R'):
    tr = smooth([{'time': T(t), 'x': 0, 'y': round(v * U, 3)} for t, v in P['fang_up']], ['y'])
    for k in ('curve', 'c2', 'c3', 'c4'): tr[-1].pop(k, None)
    anim['bones'][f + '_mount'] = {'translate': tr}
sk = {'skeleton': {'hash': NAME + '_art', 'spine': '3.8.99', 'x': -OX * U, 'y': -(IH - OY) * U, 'width': IW * U, 'height': IH * U, 'images': './'},
      'bones': bones, 'slots': slots, 'ik': ik, 'skins': [{'name': 'default', 'attachments': skin}],
      'events': {'clack': {}}, 'animations': {'win': anim}}
json.dump(sk, open(os.path.join(a.out, NAME + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(json.dumps({'bones': len(bones), 'slots': len(slots), 'ik': [i['name'] for i in ik], 'atlas': [pw, ph]}))
