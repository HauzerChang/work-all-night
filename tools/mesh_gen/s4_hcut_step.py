"""S4 chunk347:水平直切線量測(AC11h)—— 兩層 rest 在固定 y 硬切,上層骨相對下層位移 → 畫面出現水平錯位線。
python tools/mesh_gen/s4_hcut_step.py <fr_dir> [--y 520] [--x0 340] [--x1 455] [--ctrl 480,560] [--json J]
step(y) = 每幀 x∈[x0,x1] 的 mean |gray(y+2) − gray(y−2)|(灰底合成後);excess = step − setup 同位置值。
對照:--ctrl 的其他 y(無切線)給天然基線變動(動畫本身造成的 step 變化),AC11h:excess_max ≤ max(ctrl excess_max)+2。"""
import glob, os, json, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('d'); ap.add_argument('--y', type=int, default=520); ap.add_argument('--x0', type=int, default=340)
ap.add_argument('--x1', type=int, default=455); ap.add_argument('--ctrl', default='480,560'); ap.add_argument('--json')
a = ap.parse_args()
def gray(f):
    im = cv2.imread(f, -1).astype(np.float32); al = im[:, :, 3:] / 255.0
    return cv2.cvtColor((im[:, :, :3] * al + 40 * (1 - al)).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
def step(g, y): return float(np.abs(g[y + 2, a.x0:a.x1] - g[y - 2, a.x0:a.x1]).mean())
fs = sorted(glob.glob(os.path.join(a.d, 'f[0-9]*.png'))); su = gray(os.path.join(a.d, 'setup.png')); G = [gray(f) for f in fs]
def ex(y): b = step(su, y); e = [round(step(g, y) - b, 2) for g in G]; return {'setup': round(b, 2), 'excess_max': max(e), 'excess_mean': round(float(np.mean(e)), 2)}
o = {'cut': ex(a.y), 'ctrl': {str(y): ex(int(y)) for y in a.ctrl.split(',') if y}}
o['AC11h'] = bool(o['cut']['excess_max'] <= max([v['excess_max'] for v in o['ctrl'].values()] + [0]) + 2)
print(json.dumps(o))
if a.json: json.dump(o, open(a.json, 'w'))
