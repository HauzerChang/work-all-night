"""chunk424 端到端注入:在 <part> 真實曝光 H(front∧exposed∧α)內挑 n 個 B×B 塊,
--mode band:旋轉 bgr−G_band(中頻+HF)rot°(LP 尺度方向錯,同 audit_423 synth --band);
--mode noise:加高斯雜訊 σ(負對照,方向不變);--mode none:原樣(拷貝對照)。
寫出新 layers 目錄(只換該件 png),之後走真渲染 → s4_ac5g_gate.sh。
python inject.py <layers_in> <maskdir> <layers_out> --part tails_mass --mode band --n 8 --B 24 --rot 90 --band 8 --seed 0"""
import argparse, json, os, shutil, sys, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen'); import s4_orient_ghost as og
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ('li', 'mi', 'lo')]
ap.add_argument('--part', default='tails_mass'); ap.add_argument('--mode', default='band')
ap.add_argument('--n', type=int, default=8); ap.add_argument('--B', type=int, default=24); ap.add_argument('--rot', type=float, default=90)
ap.add_argument('--band', type=float, default=8); ap.add_argument('--sigma', type=float, default=3); ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--cov', type=float, default=0.8)
a = ap.parse_args(); rng = np.random.default_rng(a.seed)
shutil.rmtree(a.lo, ignore_errors=True); shutil.copytree(a.li, a.lo)
man = json.load(open(os.path.join(a.li, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == a.part)
C = og.canvas(a.li, P); al = C[..., 3] >= 128; mk = dict(np.load(os.path.join(a.mi, a.part + '.npz')))
H = al & mk['front'] & (mk['exposed'] > 0 if mk['exposed'].dtype != bool else mk['exposed'])
B = a.B; cand = []
for y in range(8, og.H0 - B - 8, 6):
    for x in range(8, og.W0 - B - 8, 6):
        if H[y:y + B, x:x + B].mean() >= a.cov: cand.append((y, x))
rng.shuffle(cand); pick = []
for c in cand:
    if all(abs(c[0] - p[0]) >= B + 12 or abs(c[1] - p[1]) >= B + 12 for p in pick): pick.append(c)
    if len(pick) >= a.n: break
bgr = C[..., :3].astype(np.float32); out = bgr.copy(); sel = np.zeros((og.H0, og.W0), bool)
LP = cv2.GaussianBlur(bgr, (0, 0), a.band); HF = bgr - LP
for y, x in pick:
    m = al[y:y + B, x:x + B]
    if a.mode == 'band':
        pad = 8; hp = HF[y - pad:y + B + pad, x - pad:x + B + pad]
        Mp = cv2.getRotationMatrix2D(((B + 2 * pad) / 2 - .5,) * 2, a.rot, 1.0)
        hr = cv2.warpAffine(hp, Mp, (B + 2 * pad, B + 2 * pad), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[pad:-pad, pad:-pad]
        blk = LP[y:y + B, x:x + B] + hr
    elif a.mode == 'noise':
        blk = bgr[y:y + B, x:x + B] + rng.normal(0, a.sigma, (B, B, 3)).astype(np.float32)
    else:
        blk = bgr[y:y + B, x:x + B]
    out[y:y + B, x:x + B][m] = blk[m]; sel[y:y + B, x:x + B] |= m
R = C.copy(); R[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
x0, y0 = P['offset']; im = cv2.imread(os.path.join(a.li, P['file']), -1); h, w = im.shape[:2]
cv2.imwrite(os.path.join(a.lo, P['file']), R[y0:y0 + h, x0:x0 + w])
cv2.imwrite(os.path.join(a.lo, 'inject_sel.png'), sel.astype(np.uint8) * 255)
print(json.dumps({'part': a.part, 'mode': a.mode, 'blocks': len(pick), 'px': int(sel.sum()), 'cand': len(cand), 'pick': pick}))
