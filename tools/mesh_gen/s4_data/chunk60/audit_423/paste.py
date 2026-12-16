"""全畫布 RGBA → 寫回 layers 的 slot 檔(只改 mask 內;mask 省略=全部)。python paste.py <layers_in> <slot> <canvas.png> <layers_out> [mask.png|npz:key]"""
import json, os, shutil, sys, cv2, numpy as np
li, slot, cv, lo = sys.argv[1:5]; mk = sys.argv[5] if len(sys.argv) > 5 else None
if os.path.abspath(lo) != os.path.abspath(li): shutil.rmtree(lo, ignore_errors=True); shutil.copytree(li, lo)
P = next(p for p in json.load(open(os.path.join(li, 'manifest.json')))['parts'] if p['id'] == slot)
im = cv2.imread(os.path.join(li, P['file']), -1); x0, y0 = P['offset']; h, w = im.shape[:2]; f = cv2.imread(cv, -1)[y0:y0 + h, x0:x0 + w]
if mk:
    if mk.startswith('npz:'): f_, k = mk[4:].rsplit(':', 1); m = np.load(f_)[k]
    else: m = cv2.imread(mk, 0) > 0
    m = m[y0:y0 + h, x0:x0 + w]; o = im.copy(); o[m] = f[m]
else: o = f
cv2.imwrite(os.path.join(lo, P['file']), o); print(int((o != im).any(2).sum()))
