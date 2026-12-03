"""用美術 PSD(正確答案)交叉驗證我的切圖與補圖。
python scripts/xval.py <art_psd> <my_layers_dir> <my_labels.png> <seeds.json> <src.png> <out_dir> [--map 美術圖層對應.json]
(--map:{"美術圖層名": "我的部件 id"};不給就用檔內 M4 的對應)
1. 歸屬:美術圖層由上往下合成,每個像素取最上層 → 對應到我的部件 id → 和我的 labels 比(混淆矩陣、錯誤分布圖)
2. 補圖範圍:每個部件,美術該件的完整 alpha(含被遮住、美術補畫的部分) vs 我的圖層 alpha(含補墊)
   - 隱藏區 = 美術 alpha − 可見區;量我補到多少(召回)、補過頭多少(多補)
3. 補圖內容:在「美術與我都有畫」的隱藏區,比顏色差(premultiplied)與梯度相關(紋理像不像)
"""
import sys, os, json
import numpy as np, cv2
from psd_tools import PSDImage

art_p, L, lab_p, seeds_p, src_p, out = sys.argv[1:7]
MAP_FILE = sys.argv[sys.argv.index('--map') + 1] if '--map' in sys.argv else None
os.makedirs(out, exist_ok=True)
MAP = {  # 美術圖層 → 我的部件
    'Inner_Body': 'under', 'Eye_L': 'head', 'Eye_R': 'head', 'Face_Armor': 'head', 'Shell': 'shell',
    'Front_Blade_L': 'fang_L', 'Front_Blade_L_2': 'fang_L', 'Front_Blade_R': 'fang_R', 'Front_Blade_R_2': 'fang_R',
    'Leg_L_Rear': 'L1', 'Claw_L_Rear': 'L1', 'Leg_L_Mid_1': 'L2', 'Leg_L_Mid_2': 'L2', 'Claw_L_Mid': 'L2',
    'Leg_L_Front_1': 'L3', 'Leg_L_Front_2': 'L3', 'Claw_L_Front': 'L3',
    'Leg_R_Rear': 'R1', 'Claw_R_Rear': 'R1', 'Leg_R_Mid': 'R2', 'Leg_R_Mid_1': 'R2', 'Claw_R_Mid': 'R2',
    'Leg_R_Front_1': 'R3', 'Leg_R_Front_2': 'R3', 'Claw_R_Front': 'R3'}
if MAP_FILE: MAP = json.load(open(MAP_FILE, encoding='utf-8'))
psd = PSDImage.open(art_p); W, H = psd.size
art = []   # 由下往上
def walk(g):
    for ly in g:
        if ly.is_group(): walk(ly)
        else:
            im = np.zeros((H, W, 4), np.uint8); p = np.array(ly.topil().convert('RGBA'))
            x, y = ly.left, ly.top; h, w = p.shape[:2]
            ys, xs = max(0, -y), max(0, -x); p = p[ys:, xs:]; x, y = max(0, x), max(0, y)
            im[y:y + p.shape[0], x:x + p.shape[1]] = p[:H - y, :W - x]
            art.append((ly.name, cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA)))
walk(psd)
names = ['bg'] + [p['id'] for p in json.load(open(seeds_p, encoding='utf-8'))['parts']] + ['under']
pid = {n: i for i, n in enumerate(names)}
src = cv2.imread(src_p, -1); sil = src[:, :, 3] > 128
lab = cv2.imread(lab_p, -1).astype(np.int32)

# 1. 美術可見歸屬
art_lab = np.zeros((H, W), np.int32)
for nm, im in art:   # 由下往上覆蓋
    art_lab[im[:, :, 3] > 128] = pid[MAP[nm]]
art_lab[~sil] = 0
mine = lab.copy(); mine[~sil] = 0
agree = (art_lab == mine) & sil
parts = [n for n in names[1:] if n != 'under'] + ['under']
conf = {}
for a in parts:
    row = {}
    for b in parts:
        c = int(((art_lab == pid[a]) & (mine == pid[b]) & sil).sum())
        if c: row[b] = c
    conf[a] = row
rep = {'visible_agreement': round(float(agree.sum() / sil.sum()), 4), 'confusion_art_to_mine': conf}
# 錯誤分布圖
o = (src[:, :, :3].astype(np.float32) * (src[:, :, 3:] / 255) + 255 * (1 - src[:, :, 3:] / 255)).astype(np.uint8)
err = sil & ~agree
v = (o * 0.55).astype(np.uint8); v[err] = (0, 0, 255)
n, cc, st, cen = cv2.connectedComponentsWithStats(err.astype(np.uint8))
blobs = []
for k in range(1, n):
    if st[k, 4] < 40: continue
    m = cc == k
    a = np.bincount(art_lab[m], minlength=len(names)).argmax(); b = np.bincount(mine[m], minlength=len(names)).argmax()
    blobs.append({'px': int(st[k, 4]), 'center': [int(cen[k][0]), int(cen[k][1])], 'bbox': [int(st[k, 0]), int(st[k, 1]), int(st[k, 0] + st[k, 2]), int(st[k, 1] + st[k, 3])],
                  'art_says': names[a], 'i_said': names[b]})
    cv2.putText(v, f'{names[b]}->{names[a]}', (int(cen[k][0]) - 30, int(cen[k][1])), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
blobs.sort(key=lambda r: -r['px'])
rep['ownership_errors'] = blobs
cv2.imwrite(os.path.join(out, 'ownership_errors.png'), v)

# 2/3. 補圖範圍與內容
man = {p['id']: p for p in json.load(open(os.path.join(L, 'manifest.json'), encoding='utf-8'))['parts']}
def my_full(p_):
    p = man[p_]; im = cv2.imread(os.path.join(L, p['file']), -1); c = np.zeros((H, W, 4), np.uint8)
    x, y = p['offset']; h, w = im.shape[:2]; c[y:y + h, x:x + w] = im; return c
fill_rep = {}
tiles = []
for p_ in parts:
    a_full = np.zeros((H, W, 4), np.float32)
    for nm, im in art:
        if MAP[nm] == p_:
            f = im.astype(np.float32) / 255; al = f[:, :, 3:]
            a_full[:, :, :3] = f[:, :, :3] * al + a_full[:, :, :3] * (1 - al); a_full[:, :, 3:] = al + a_full[:, :, 3:] * (1 - al)
    a_alpha = a_full[:, :, 3] > 0.5
    vis = art_lab == pid[p_]
    a_hidden = a_alpha & ~vis
    m = my_full(p_); m_alpha = m[:, :, 3] > 128
    m_own = mine == pid[p_]
    m_fill = m_alpha & ~m_own
    inter = a_hidden & m_fill
    r = {'art_hidden_px': int(a_hidden.sum()), 'my_fill_px': int(m_fill.sum()),
         'fill_recall': round(float(inter.sum() / max(1, a_hidden.sum())), 3),        # 美術補的地方,我補到幾成
         'fill_over': round(float((m_fill & ~a_alpha).sum() / max(1, m_fill.sum())), 3)}  # 我補的地方,有幾成美術根本沒畫(多補)
    if inter.sum() > 50:
        am = (a_full[:, :, :3] * 255); mm = m[:, :, :3].astype(np.float32)
        r['fill_color_mae'] = round(float(np.abs(am - mm).mean(2)[inter].mean()), 1)
        ga = cv2.Laplacian(cv2.cvtColor(am.astype(np.uint8), cv2.COLOR_BGR2GRAY), cv2.CV_32F); gm = cv2.Laplacian(cv2.cvtColor(mm.astype(np.uint8), cv2.COLOR_BGR2GRAY), cv2.CV_32F)
        r['fill_detail_art'] = round(float(np.abs(ga)[inter].mean()), 1); r['fill_detail_mine'] = round(float(np.abs(gm)[inter].mean()), 1)
    fill_rep[p_] = r
    # 視覺:美術完整件 | 我的完整件 | 範圍差(綠=都有、紅=美術有我沒有、藍=我多補)
    ys, xs = np.nonzero(a_alpha | m_alpha)
    if not len(xs): continue
    x0, y0, x1, y1 = max(0, xs.min() - 10), max(0, ys.min() - 10), min(W, xs.max() + 10), min(H, ys.max() + 10)
    bg = np.array([90, 90, 90], np.float32)
    def onbg(c4):
        c4 = c4.astype(np.float32); al = c4[:, :, 3:] / 255 if c4.max() > 1.5 else c4[:, :, 3:]
        rgb = c4[:, :, :3] if c4.max() > 1.5 else c4[:, :, :3] * 255
        return (rgb * al + bg * (1 - al)).astype(np.uint8)
    A = onbg(a_full * 255)[y0:y1, x0:x1]; B = onbg(m)[y0:y1, x0:x1]
    D = np.full((y1 - y0, x1 - x0, 3), 40, np.uint8)
    D[(a_alpha & m_alpha)[y0:y1, x0:x1]] = (70, 160, 70); D[(a_hidden & ~m_alpha)[y0:y1, x0:x1]] = (40, 40, 230); D[(m_fill & ~a_alpha)[y0:y1, x0:x1]] = (230, 120, 40)
    D[(vis)[y0:y1, x0:x1] & ~m_alpha[y0:y1, x0:x1]] = (0, 200, 255)
    row = np.hstack([A, np.full((y1 - y0, 4, 3), 255, np.uint8), B, np.full((y1 - y0, 4, 3), 255, np.uint8), D])
    sc = min(1.0, 900 / row.shape[1])
    row = cv2.resize(row, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    cv2.putText(row, p_, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    cv2.imwrite(os.path.join(out, f'fill_{p_}.png'), row)
rep['fill'] = fill_rep
json.dump(rep, open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'visible_agreement': rep['visible_agreement'], 'top_errors': blobs[:12], 'fill': fill_rep}, ensure_ascii=False, indent=0))
