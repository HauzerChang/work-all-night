"""S4 chunk351:AC12d 前件「攜帶暗邊」閘 —— 切件外緣夾帶原圖暗縫/暗髮(α=255 的近黑中性色),前件擺開後被帶進亮區成暗條。
python tools/mesh_gen/s4_dark_carry.py <fr_dir> --slot sleeve_left [--json J] [--png P]
逐幀:slot 為最上層貢獻者(per-slot α≥200 且 final 與 slot RGB 差<12)∧ final 近黑中性(Y<70、chroma<28)∧ setup 合成同位置亮(Y≥110)
→ 「新引入暗像素」;open 3x3 去單點雜訊後計數。AC12d = 每幀 max ≤ thr(預設 40;以 setup 幀 0 與 Idle 為負對照校準)。
袖口紅褐滾邊(chroma 高)不計;setup 本來就暗處不計。"""
import json, argparse, glob, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--slot', default='sleeve_left'); ap.add_argument('--json'); ap.add_argument('--png')
ap.add_argument('--thr', type=int, default=40); a = ap.parse_args()
st = cv2.imread(os.path.join(a.fr, 'setup.png'), -1)[:, :, :3].astype(np.int16); Ys = cv2.cvtColor(st.astype(np.uint8), cv2.COLOR_BGR2GRAY)
frames = sorted(f for f in glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png')))
per, worst = [], (0, None, None)
for f in frames:
    i = os.path.basename(f)[1:3]; F = cv2.imread(f, -1)[:, :, :3].astype(np.int16)
    s = cv2.imread(os.path.join(a.fr, 'slots', f'f{i}_{a.slot}.png'), -1)
    top = (s[:, :, 3] >= 200) & (np.abs(F - s[:, :, :3].astype(np.int16)).max(2) < 12)
    Y = cv2.cvtColor(F.astype(np.uint8), cv2.COLOR_BGR2GRAY); ch = F.max(2) - F.min(2)
    m = (top & (Y < 70) & (ch < 28) & (Ys >= 110)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n = int(m.sum()); per.append(n)
    if n > worst[0]: worst = (n, i, m)
res = {'slot': a.slot, 'per_frame': per, 'max': max(per), 'mean': round(float(np.mean(per)), 1), 'worst_frame': worst[1], 'thr': a.thr, 'AC12d': max(per) <= a.thr}
if a.png and worst[2] is not None:
    F = cv2.imread(os.path.join(a.fr, f'f{worst[1]}.png')); v = F.copy(); v[worst[2] > 0] = (0, 255, 0); cv2.imwrite(a.png, np.hstack([F, v]))
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps(res))
