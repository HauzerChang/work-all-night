# chunk435 (p4) seam_judge --line-px 校準:在各件 setup 頂層、原圖暗線稿(L*<35,8 鄰 ≥6 暗且皆本件不透明)上打 1px 假孔
#  POS(leftover):原圖不動(孔內 = 本件線稿)→ 期望 leftover
#  NEG(seam):同孔,原圖孔內換成透出件 B 40px 內頂層均色(畫師留的線稿缺口)→ 不得 leftover
#  NEG2(dark-B):B 均色也暗(L<45)的孔另計 —— 本質不可分,期望 ambiguous(不收)
# python audit_435/calib_line.py <layers> <spine.json> <setup_dir> <work> [--line-px 2 --line-margin 12]
import sys, os, json, shutil, subprocess, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen')
from s4_ridge_ghost import canvas, W0, H0
from s4_draw_order import spine_slots
L, SJ, SD, Wd = sys.argv[1:5]; extra = sys.argv[5:]
shutil.rmtree(Wd, ignore_errors=True); shutil.copytree(L, Wd + '/lay')
man = json.load(open(L + '/manifest.json')); pid = {p['id']: p for p in man['parts']}; sj = json.load(open(SJ))
stack = []
for n, att in spine_slots(sj):
    if not att: continue
    if n in pid: stack.append((n, canvas(L, pid[n])))
    elif os.path.exists(f'{SD}/setup_{n}.png'): stack.append((n, cv2.imread(f'{SD}/setup_{n}.png', -1)))
top = np.full((H0, W0), -1, int)
for i, (n, c) in enumerate(stack): top[c[..., 3] >= 128] = i
orig = cv2.imread('assets/jiuwei_yanlian_char_crop.png'); o2 = orig.copy()
Lc = cv2.cvtColor(orig, cv2.COLOR_BGR2Lab)[..., 0].astype(float) * 100 / 255; dark = Lc < 35
nd = cv2.filter2D(dark.astype(np.float32), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - dark
rng = np.random.default_rng(435); used = np.zeros((H0, W0), bool); holes = []
for i, (n, c) in enumerate(stack):
    if n not in pid: continue
    op = c[..., 3] >= 128; own = (top == i)
    full_op = cv2.erode(op.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0  # 8 鄰皆本件不透明
    below = np.zeros((H0, W0), bool)
    for j in range(i): below |= stack[j][1][..., 3] >= 128
    inner = cv2.erode(own.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    cand = np.argwhere(inner & full_op & below & dark & (nd >= 6) & ~used)
    if len(cand) < 20: continue
    img = cv2.imread(os.path.join(Wd, 'lay', pid[n]['file']), -1); x0, y0 = pid[n]['offset']; k = 0
    for y, x in cand[rng.permutation(len(cand))]:
        if used[y, x] or k >= 6: continue
        bid = max(j for j in range(i) if stack[j][1][y, x, 3] >= 128)
        ring = np.zeros((H0, W0), np.uint8); cv2.circle(ring, (int(x), int(y)), 40, 1, -1); bs = (ring > 0) & (top == bid)
        if bs.sum() < 5: continue
        col = orig[bs].mean(0); img[y - y0, x - x0, 3] = 0; o2[y, x] = col
        bL = float(cv2.cvtColor(col.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2Lab)[0, 0, 0]) * 100 / 255
        used[max(0, y - 30):y + 30, max(0, x - 30):x + 30] = True; k += 1
        holes.append(dict(part=n, xy=[int(x), int(y)], B=stack[bid][0], bL=round(bL, 1)))
    cv2.imwrite(os.path.join(Wd, 'lay', pid[n]['file']), img)
cv2.imwrite(Wd + '/orig_seam.png', o2); json.dump(holes, open(Wd + '/holes.json', 'w'), indent=1)
print('holes', len(holes), 'darkB', sum(h['bL'] < 45 for h in holes))
H = {(h['part'], tuple(h['xy'])): h for h in holes}; res = {}
for tag, og in (('POS', 'assets/jiuwei_yanlian_char_crop.png'), ('NEG', Wd + '/orig_seam.png')):
    subprocess.run(['python', 'tools/mesh_gen/s4_data/chunk60/audit_433/seam_judge.py', Wd + '/lay', '--min', '1', '--max', '1', '--orig', og,
                    '--spine', SJ, '--setup-dir', SD, '--json', f'{Wd}/{tag}.json'] + extra, capture_output=True, text=True, check=True)
    J = {(r['part'], tuple(r['xy'])): r for r in json.load(open(f'{Wd}/{tag}.json'))}
    cnt = {'light': {}, 'darkB': {}}
    for key, h in H.items():
        v = J[key]['verdict'] if key in J else 'MISSING'; g = 'darkB' if h['bL'] < 45 else 'light'
        cnt[g][v] = cnt[g].get(v, 0) + 1
    res[tag] = cnt; print(tag, cnt)
json.dump(res, open(Wd + '/calib.json', 'w'), indent=1)
