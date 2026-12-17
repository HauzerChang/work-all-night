# chunk433 seam_judge 校準:在 rig_v80 各大件 setup 頂層內部打 5–9px 假孔
#  正對照(leftover):原圖不動(孔內是本件材質)→ 期望 leftover/ambiguous,不得 seam
#  負對照(seam):同孔,但合成一份原圖,孔內換成透出件 B 鄰近均色 → 期望 seam,不得 leftover
# python audit_433/calib.py <layers_v80> <work>
import sys, os, json, shutil, subprocess, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen')
from s4_ridge_ghost import canvas, W0, H0
from s4_crack_reown_fix import order
L, Wd = sys.argv[1:3]; shutil.rmtree(Wd, ignore_errors=True); shutil.copytree(L, Wd + '/lay')
man = json.load(open(L + '/manifest.json')); P = order(man); C = {p['id']: canvas(L, p) for p in P}
top = np.full((H0, W0), -1, int)
for i, p in enumerate(P): top[C[p['id']][..., 3] >= 128] = i
rng = np.random.default_rng(433); orig = cv2.imread('assets/jiuwei_yanlian_char_crop.png'); o2 = orig.copy(); n = 0
for i, p in enumerate(P):
    if p['id'] not in ('sash_train', 'skirt', 'sleeve_left', 'hand_left', 'leg_left', 'hair_under2', 'pocket_under', 'boot_right'): continue
    own = (top == i).astype(np.uint8); inner = cv2.erode(own, np.ones((15, 15), np.uint8)) > 0
    below = np.zeros((H0, W0), bool)
    for q in P[:i]: below |= C[q['id']][..., 3] >= 128
    cand = np.argwhere(inner & below)
    if len(cand) < 50: continue
    img = cv2.imread(os.path.join(Wd, 'lay', p['file']), -1); x0, y0 = p['offset']
    for y, x in cand[rng.choice(len(cand), 3, replace=False)]:
        hh, ww = rng.integers(2, 4), rng.integers(2, 4)
        img[y - y0:y - y0 + hh, x - x0:x - x0 + ww, 3] = 0
        # B 材質:本件之下、最近一個不被本件蓋的 B 像素色(取 setup 外 B V 均色近似 = 環外 20px 內 top 為 B 的原圖色)
        bid = max(j for j in range(i) if C[P[j]['id']][y, x, 3] >= 128)
        ring = np.zeros((H0, W0), np.uint8); cv2.circle(ring, (int(x), int(y)), 40, 1, -1)
        bs = (ring > 0) & (top == bid)
        col = orig[bs].mean(0) if bs.sum() >= 5 else np.array([30, 30, 30])
        o2[y:y + hh, x:x + ww] = col; n += 1
    cv2.imwrite(os.path.join(Wd, 'lay', p['file']), img)
cv2.imwrite(Wd + '/orig_seam.png', o2); print('holes', n)
for tag, og in (('POS(leftover)', 'assets/jiuwei_yanlian_char_crop.png'), ('NEG(seam)', Wd + '/orig_seam.png')):
    r = subprocess.run(['python', 'tools/mesh_gen/s4_data/chunk60/audit_433/seam_judge.py', Wd + '/lay', '--min', '4', '--orig', og, '--json', Wd + f'/{tag[:3]}.json'], capture_output=True, text=True)
    print(tag, r.stdout.strip().splitlines()[-1])
