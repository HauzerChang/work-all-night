"""S4 chunk352:AC10f 漏切殘留閘 —— 前件漏切的末梢(GrabCut 認領遮罩)在後層留原圖複本,前件一動就留在原地(幽靈指尖)。
python tools/mesh_gen/s4_leftover_count.py <fr_dir> --front hand_right --mask claim.png --src assets/jiuwei_yanlian_char_crop.png [--json J]
逐幀:mask 內像素 ∧ 該幀前件 α<128(前件已移走)∧ final 與原圖 box3 均差 < 20(仍是原末梢顏色)→ 殘留。
機率基準 chance:同法以原圖平移 6px(8 方向)比對 → 背景色剛好接近末梢色的計數,取中位。AC10f = max ≤ chance(若給 --thr>0 則用固定門檻)。
校準(chunk352 hand_right Arm_Sway):v14 對齊 97 / 平移中位 57(fail);修後 30 / 57(pass)。"""
import json, argparse, glob, os, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--front', required=True); ap.add_argument('--mask', required=True); ap.add_argument('--src', required=True)
ap.add_argument('--json'); ap.add_argument('--thr', type=int, default=0); a = ap.parse_args()
m = cv2.imread(a.mask, 0) > 0; src0 = cv2.blur(cv2.imread(a.src)[:, :, :3].astype(np.float32), (3, 3))
FR = []
for f in sorted(glob.glob(os.path.join(a.fr, 'f[0-9][0-9].png'))):
    i = os.path.basename(f)[1:3]; F = cv2.blur(cv2.imread(f)[:, :, :3].astype(np.float32), (3, 3))
    FR.append((F, cv2.imread(os.path.join(a.fr, 'slots', f'f{i}_{a.front}.png'), -1)[:, :, 3] >= 128))
def count(src): return [int((m & ~h & (np.abs(F - src).mean(2) < 20)).sum()) for F, h in FR]
per = count(src0); sh = [max(count(np.roll(src0, (dy, dx), (0, 1)))) for dx, dy in [(6, 0), (-6, 0), (0, 6), (0, -6), (6, 6), (-6, -6), (6, -6), (-6, 6)]]
chance = int(np.median(sh)); thr = a.thr or chance
r = {'front': a.front, 'mask_px': int(m.sum()), 'per_frame': per, 'max': max(per), 'mean': round(float(np.mean(per)), 1), 'chance': chance, 'thr': thr, 'AC10f': max(per) <= thr}
if a.json: json.dump(r, open(a.json, 'w'), indent=1)
print(json.dumps(r))
