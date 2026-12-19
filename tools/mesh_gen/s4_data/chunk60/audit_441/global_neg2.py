"""chunk441 hold-out 擴充(由 audit_440/global_neg.py 改;加 brightm4/gamma105/sat95/blur06/jpeg85/resize90/resize95/mixed)。
chunk440 r5:全件「無害」擾動負對照(重匯出/微調色級別)→ 檢查 oh delta tol=0 會不會因全域參照漂移誤紅。
python global_neg.py <layers_in> <layers_out> <mode> [--seed s]  mode: noise1|noise2|bright4|gamma95|blur05|jpeg90|sat5"""
import argparse, os, shutil, sys, json, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen'); import s4_orient_ghost as og
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ('li', 'lo', 'mode')]; ap.add_argument('--seed', type=int, default=0); ap.add_argument('--part', default='tails_mass')
a = ap.parse_args(); rng = np.random.default_rng(a.seed)
shutil.rmtree(a.lo, ignore_errors=True); shutil.copytree(a.li, a.lo)
man = json.load(open(os.path.join(a.li, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == a.part)
f = os.path.join(a.li, P['file']); im = cv2.imread(f, -1); bgr = im[..., :3].astype(np.float32); m = a.mode
if m.startswith('noise'): bgr += rng.normal(0, float(m[5:]), bgr.shape)
elif m == 'bright4': bgr += 4
elif m == 'brightm4': bgr -= 4
elif m == 'gamma105': bgr = 255 * (bgr / 255) ** 1.05
elif m == 'sat95':
    hsv = cv2.cvtColor(np.clip(bgr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 0.95
    bgr = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
elif m.startswith('resize'):
    s = int(m[6:]) / 100; h, w = bgr.shape[:2]; bgr = cv2.resize(cv2.resize(bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_CUBIC)
elif m == 'mixed':
    bgr = cv2.GaussianBlur(bgr, (0, 0), 0.5) + rng.normal(0, 1.5, bgr.shape) + 2
elif m == 'gamma95': bgr = 255 * (bgr / 255) ** 0.95
elif m.startswith('blur'): bgr = cv2.GaussianBlur(bgr, (0, 0), float('0.' + m[5:]))
elif m.startswith('jpeg'): bgr = cv2.imdecode(cv2.imencode('.jpg', np.clip(bgr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, int(m[4:])])[1], 1).astype(np.float32)
elif m == 'sat5':
    hsv = cv2.cvtColor(np.clip(bgr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.05
    bgr = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
im[..., :3] = np.clip(np.round(bgr), 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(a.lo, P['file']), im)
