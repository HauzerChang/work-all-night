"""M4 切件 + 底層補墊(CPU baseline,S4 s4_underfill 同法)。
python scripts/make_layers.py <src.png> <labels.png> <seeds.json> <out_dir>
- 每件 = labels 該編號的像素(保留原 alpha);內部切線做 0.8px 柔邊(外輪廓不動)
- 補墊:被「前方件」蓋住、且在「自身閉包 ∪ 外擴 bleed」內的區域 → 先放原圖像素(2px,讓靜止時柔邊下方仍是原色),其餘 TELEA 外擴補色
- under:原圖暗腔像素 + 身體核心區的暗色底墊(永遠在最後面,只在部件縫隙露出)
輸出 <out_dir>/<id>.png(裁切後)+ manifest.json(offset/size/z)+ fill_report.json + preview_fill.png
"""
import sys, json, os
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geo import LEGS

src, lab_p, seeds_p, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
rgba = cv2.imread(src, cv2.IMREAD_UNCHANGED)
H, W = rgba.shape[:2]
lab = cv2.imread(lab_p, cv2.IMREAD_UNCHANGED)
S = json.load(open(seeds_p, encoding='utf-8'))
parts = S['parts']
al0 = rgba[:, :, 3]
sil = al0 > 0
# 前後順序(z 小 = 前);繪製順序 = z 大到小
Z = {'fang_L': 0, 'fang_R': 0, 'head': 2, 'shell': 3, 'L3': 5, 'R3': 5, 'L2': 6, 'R2': 6, 'L1': 7, 'R1': 7, 'under': 9}
BLEED = {'shell': 34, 'head': 12, 'under': 0, 'fang_L': 0, 'fang_R': 0}
CLOSE_OVR = {'head': 31}
DEFAULT_BLEED = 28
DARK_FILL = {'head': 60}
CLOSE = 25
masks = {p['id']: lab == i for i, p in enumerate(parts, 1)}
masks.setdefault('under', np.zeros((H, W), bool))

def hull_of(m):
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    h = np.zeros(m.shape, np.uint8)
    big = [c for c in cs if cv2.contourArea(c) > 2000]
    if big:
        cv2.fillPoly(h, [cv2.convexHull(np.vstack(big))], 1)
    return h > 0

HULL_FILL = {'head'}   # 鰲牙根部:頭部凸包內 = 嘴腔(補暗色),凸包外 = 背景


def extrude_along_axis(c, own, region, g, fallback):
    """腳是圓柱:補墊像素沿「根→膝」軸往膝方向找第一個自身不透明像素,複製其顏色(截面明暗沿軸不變)。"""
    r, k = np.array(g['root'], float), np.array(g['knee'], float)
    u = (k - r) / np.linalg.norm(k - r)
    out = fallback.copy()
    ys, xs = np.nonzero(region)
    solid = own & (c[:, :, 3] > 200)
    Hh, Ww = own.shape
    found = np.zeros(len(xs), bool); col = np.zeros((len(xs), 3), np.uint8)
    for step in range(1, 46):   # 只接受 45px 內的軸向命中;更遠(側面被遮)改用 TELEA,避免抓到別處像素成條紋
        todo = ~found
        if not todo.any(): break
        qx = np.clip(np.round(xs[todo] + u[0] * step).astype(int), 0, Ww - 1)
        qy = np.clip(np.round(ys[todo] + u[1] * step).astype(int), 0, Hh - 1)
        hit = solid[qy, qx]
        idx = np.flatnonzero(todo)[hit]
        col[idx] = c[qy[hit], qx[hit], :3]; found[idx] = True
    out[ys[found], xs[found]] = col[found]
    return out


def leg_capsule(own, g, margin=3):
    """沿 根→膝→爪尖 折線的圓柱範圍:半徑取腳本身像素到折線距離的 95 百分位 + margin。"""
    Hh, Ww = own.shape
    ys, xs = np.nonzero(own)
    r = np.array(g['root'], float); k = np.array(g['knee'], float)
    d0 = np.hypot(xs - r[0], ys - r[1]); t = np.array([xs[np.argmax(d0)], ys[np.argmax(d0)]], float)
    line = np.full((Hh, Ww), 255, np.uint8)
    cv2.line(line, tuple(int(v) for v in r), tuple(int(v) for v in k), 0, 1)
    cv2.line(line, tuple(int(v) for v in k), tuple(int(v) for v in t), 0, 1)
    dist = cv2.distanceTransform(line, cv2.DIST_L2, 5)
    rad = float(np.percentile(dist[own], 95)) + margin
    return dist <= rad


def ell(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))

layers, rep = {}, {}
for pid, m in masks.items():
    if pid == 'under':
        continue
    # 柔邊:只在跟其他部件交界處柔化(背景交界保留原 alpha 反鋸齒)
    own_or_bg = (m | ~sil).astype(np.float32)
    soft = cv2.GaussianBlur(own_or_bg, (0, 0), 0.8)
    a = (al0.astype(np.float32) * np.where(m, np.clip(soft * 1.0, 0, 1), 0)).astype(np.uint8)
    c = rgba.copy(); c[:, :, 3] = a
    front = np.zeros((H, W), bool)
    for q, mq in masks.items():
        if q != pid and Z[q] < Z[pid]:
            front |= mq
    bl = BLEED.get(pid, DEFAULT_BLEED)
    m8 = m.astype(np.uint8)
    reg = np.zeros((H, W), bool)
    if bl > 0:
        reg = ((cv2.morphologyEx(m8, cv2.MORPH_CLOSE, ell(CLOSE_OVR.get(pid, CLOSE) // 2)) > 0) | (cv2.dilate(m8, ell(bl)) > 0)) & ~m & front
        if pid in HULL_FILL:
            # 嘴腔:凸包內、但只在頭部實際像素 30px 內(凸包下緣是一條直線,鰲牙張開會露出直邊暗板);
            # alpha 在 6→30px 漸淡,露出時像陰影,不是一塊板
            dist = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
            hull_reg = hull_of(m) & ~m & front & (dist < 30)
            taper = np.clip(1.0 - (dist - 6.0) / 24.0, 0, 1)
            reg |= hull_reg
        if pid in LEGS:
            # 腳:補墊只在「自身凸包」內(延續圓柱外形);腳根 70px 內才允許外擴到殼/頭底下。
            # 否則補墊會沿著前方腳的輪廓長出一條帶子,前腳一移開就露出「鬼腳」
            yy_, xx_ = np.mgrid[:H, :W]
            rx, ry = LEGS[pid]['root']
            near_root = np.hypot(xx_ - rx, yy_ - ry) < 70
            body_front = np.zeros((H, W), bool)
            for q in ('shell', 'head', 'fang_L', 'fang_R'):
                body_front |= masks[q]
            # 腳根附近的外擴只限「殼/頭/鰲牙底下」(腳根伸進身體的部分);別隻腳後面只延續自己的圓柱外形。
            # 12/03:R2 的腳根補墊墊到 R3 大腿後面,R3 一踏步就露出鋸齒下緣的暗帶
            # 12/03:不用整隻腳的凸包(L 形腳的凸包會包進大腿與小腿之間的三角區,R3/L3 一踏步就露出橫條紋),
            # 改成沿骨架線 根→膝→爪 的圓柱範圍(半徑 = 腳本身的粗細 + 3px)
            reg &= leg_capsule(m, LEGS[pid]) | (near_root & body_front)
            # 殼/頭/鰲牙底下的「側面」補墊只留 6px 平滑邊:腳往下擺時露出的是殼下陰影(腹底層),
            # 不是 28px 外擴補墊的鋸齒上緣(線上檢視器 12/02 抓到 R2 殼緣下的灰色碎邊)
            lateral = reg & body_front & ~near_root
            reg &= ~(lateral & ~(cv2.dilate(m8, ell(12)) > 0))
            reg = cv2.morphologyEx(reg.astype(np.uint8), cv2.MORPH_OPEN, ell(2)) > 0
            # 12/03:只留跟本體相連的補墊(L2 有 439/188px 兩塊脫離本體的補墊碎片,前腳一移開就浮在空中)
            n_, cc_, st_, _ = cv2.connectedComponentsWithStats((m | reg).astype(np.uint8), connectivity=4)
            keep = np.zeros(n_, bool)
            for k_ in np.unique(cc_[m]): keep[k_] = True
            keep[0] = False
            reg &= keep[cc_]
    # 2px 原圖帶:靜止時前件柔邊下面仍是原色
    band = np.zeros((H, W), bool)
    rest = reg & ~band
    if rest.any():
        known = c[:, :, :3].copy()
        src_px = m | band
        if pid in DARK_FILL:  # 嘴腔:只用暗色像素外推,避免把眼框銀色帶進鰲牙底下(張開時會變鬼影)
            g = cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_BGR2GRAY)
            src_px = src_px & (g < DARK_FILL[pid])
        hole = (~src_px).astype(np.uint8)  # 只用自身像素(+原圖帶)外推
        fill = cv2.inpaint(known, hole, 6, cv2.INPAINT_TELEA)
        if pid in DARK_FILL:
            lum = cv2.cvtColor(fill, cv2.COLOR_BGR2GRAY).astype(np.float32)
            k = np.minimum(1.0, 40.0 / np.maximum(lum, 1))[..., None]
            fill = (fill.astype(np.float32) * k).astype(np.uint8)
        if pid in LEGS:
            fill = extrude_along_axis(c, m, rest, LEGS[pid], fill)
        c[:, :, :3] = np.where(rest[..., None], fill, c[:, :, :3])
    c[:, :, 3] = np.where(reg, 255, c[:, :, 3])
    if pid in HULL_FILL and bl > 0:
        soft_only = hull_reg & ~(((cv2.morphologyEx(m8, cv2.MORPH_CLOSE, ell(CLOSE_OVR.get(pid, CLOSE) // 2)) > 0) | (cv2.dilate(m8, ell(bl)) > 0)))
        c[:, :, 3] = np.where(soft_only, (taper * 255).astype(np.uint8), c[:, :, 3])
    layers[pid] = c
    rep[pid] = {'own_px': int(m.sum()), 'fill_px': int(reg.sum()), 'bleed': bl}

# ---- under:原圖暗腔 + 身體核心暗色底墊 ----
core = np.zeros((H, W), np.uint8)
for q in ('head', 'shell', 'under'):
    core |= masks[q].astype(np.uint8)
# 腳根附近(離頭/殼 60px 內)也算核心
legs = np.zeros((H, W), np.uint8)
for q in ('L1', 'L2', 'L3', 'R1', 'R2', 'R3'):
    legs |= masks[q].astype(np.uint8)
near = (cv2.dilate(core, ell(110)) > 0) & (legs > 0)   # 腳根貼身 110px 內 = 腹底
core = ((core > 0) | near).astype(np.uint8)
core = cv2.morphologyEx(core, cv2.MORPH_CLOSE, ell(40))
yy, xx = np.mgrid[:H, :W]
core = (core > 0) & (yy > 430)               # 只墊下半身(背甲上半不需要)
# 剪影先做閉運算(腳根之間的小空隙也算身體),避免底墊邊緣沿著腳輪廓變成鋸齒細條
sil_c = cv2.morphologyEx(sil.astype(np.uint8), cv2.MORPH_CLOSE, ell(20)) > 0
core &= cv2.erode(sil_c.astype(np.uint8), ell(3)) > 0
head_close = cv2.dilate(masks['head'].astype(np.uint8), ell(28)) > 0   # 鰲牙下只墊貼著頭部 28px 內(=頭層嘴腔漸淡範圍)(不用凸包:凸包下緣直線會露出暗板)
core &= ~((masks['fang_L'] | masks['fang_R']) & ~head_close)   # 鰲牙伸出嘴外的部分不墊(張開時該露出背景)
core |= (masks['fang_L'] | masks['fang_R']) & head_close & (yy > 430)   # 鰲牙根貼頭 28px 內要墊(頭前撲時頭層嘴腔會移開)
core &= ~((legs > 0) & ~near)                                    # 腳的外段不墊(腳移開該露出背景,不是黑塊)
# 平滑成一團腹部陰影:開運算去掉細條,邊緣柔化(露出時像陰影,不是硬邊黑塊)
core = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_OPEN, ell(12)) > 0
soft = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 4.0)
soft = np.clip((soft - 0.15) / 0.7, 0, 1)
_b = rgba[:, :, :3].astype(int); _sat = _b.max(2) - _b.min(2)
dark = rgba[:, :, :3][(masks['head'] | masks['under']) & (cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_BGR2GRAY) < 60) & (_sat < 18) & (al0 > 250)]
base = np.median(dark, 0) if len(dark) else np.array([40, 38, 42])
base = np.maximum(base, [34, 36, 40])   # 不要純黑:暗灰棕陰影
rng = np.random.default_rng(3)
und = np.zeros((H, W, 4), np.uint8)
grad = np.clip((yy - 430) / 500.0, 0, 1)[..., None]
col = base[None, None, :] * (1.15 - 0.35 * grad) + rng.normal(0, 3, (H, W, 1))
und[:, :, :3] = np.clip(col, 0, 255).astype(np.uint8)
und[:, :, 3] = (soft * 255).astype(np.uint8)
um = masks['under']
und[um] = rgba[um]
layers['under'] = und
rep['under'] = {'own_px': int(um.sum()), 'fill_px': int(core.sum()), 'base_bgr': [int(v) for v in base]}

manifest = {'source': os.path.basename(src), 'size': [W, H], 'parts': []}
for pid, c in layers.items():
    ys, xs = np.nonzero(c[:, :, 3] > 0)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    cv2.imwrite(os.path.join(out, pid + '.png'), c[y0:y1, x0:x1])
    manifest['parts'].append({'id': pid, 'file': pid + '.png', 'offset': [x0, y0], 'size': [x1 - x0, y1 - y0], 'z': Z[pid]})
json.dump(manifest, open(os.path.join(out, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(rep, open(os.path.join(out, 'fill_report.json'), 'w'), ensure_ascii=False, indent=1)

# 預覽:每件單獨(補墊區洋紅框)+ 重組比對
tiles = []
for pid in sorted(layers, key=lambda k: -Z[k]):
    c = layers[pid]; bg = np.full((H, W, 3), 235, np.uint8)
    a = c[:, :, 3:] / 255.0
    o = (c[:, :, :3] * a + bg * (1 - a)).astype(np.uint8)
    if pid != 'under':
        reg = (c[:, :, 3] == 255) & ~masks[pid]
        edge = cv2.morphologyEx(reg.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
        o[edge] = (255, 0, 255)
    o = cv2.resize(o, (W // 3, H // 3), interpolation=cv2.INTER_AREA)
    cv2.putText(o, pid, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    tiles.append(o)
while len(tiles) % 4:
    tiles.append(np.full_like(tiles[0], 255))
rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
cv2.imwrite(os.path.join(out, 'preview_fill.png'), np.vstack(rows))
# 重組(靜止姿勢)vs 原圖
comp = np.zeros((H, W, 4), np.float32)
for pid in sorted(layers, key=lambda k: -Z[k]):
    c = layers[pid].astype(np.float32) / 255.0
    a = c[:, :, 3:]
    comp[:, :, :3] = c[:, :, :3] * a + comp[:, :, :3] * (1 - a)
    comp[:, :, 3:] = a + comp[:, :, 3:] * (1 - a)
comp8 = (comp * 255).astype(np.uint8)
cv2.imwrite(os.path.join(out, 'recompose.png'), comp8)
o = rgba.astype(np.float32)
pm = lambda x: x[:, :, :3] * (x[:, :, 3:] / 255.0)
diff = np.abs(pm(comp8.astype(np.float32)) - pm(o)).max(2)
inside = al0 > 200
print(json.dumps({'recompose_premult_mae_inside': round(float(diff[inside].mean()), 3),
                  'recompose_p99': round(float(np.percentile(diff[inside], 99)), 2),
                  'alpha_iou': round(float(((comp8[:, :, 3] >= 128) & (al0 >= 128)).sum() / ((comp8[:, :, 3] >= 128) | (al0 >= 128)).sum()), 4),
                  'parts': rep}, ensure_ascii=False))
