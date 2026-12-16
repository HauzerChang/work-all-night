"""chunk423:加 --full(LP 也旋轉 = LP 尺度方向錯合成案)。chunk422 校準:tails V 內挑 B×B 方塊 → HF 旋轉 rot°(LP 保留)→ 標為 front∧exposed(複製 mask dir)。
python synth.py <layers_in> <maskdir_in> <layers_out> <maskdir_out> --n 16 --B 24 --rot 90 --seed 0 [--none]"""
import argparse, json, os, shutil, sys, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen'); import s4_orient_ghost as og
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ('li', 'mi', 'lo', 'mo')]
ap.add_argument('--n', type=int, default=16); ap.add_argument('--B', type=int, default=24); ap.add_argument('--rot', type=float, default=90)
ap.add_argument('--seed', type=int, default=0); ap.add_argument('--full', action='store_true', help='整塊(LP+HF)旋轉');ap.add_argument('--band', type=float, default=0, help='>0:旋轉 bgr−G_band(中頻+HF),保留 σband 底色');ap.add_argument('--none', action='store_true', help='負對照:只標 H 不改 RGB')
a = ap.parse_args(); rng = np.random.default_rng(a.seed); S = 'tails_mass'
shutil.rmtree(a.lo, ignore_errors=True); shutil.copytree(a.li, a.lo); shutil.rmtree(a.mo, ignore_errors=True); shutil.copytree(a.mi, a.mo)
man = json.load(open(os.path.join(a.li, 'manifest.json'))); P = next(p for p in man['parts'] if p['id'] == S)
C = og.canvas(a.li, P); al = C[..., 3] >= 128; mk = dict(np.load(os.path.join(a.mi, S + '.npz')))
ale = cv2.erode(al.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0; V = ale & ~cv2.dilate(mk['front'].astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
B = a.B; T = 12; cand = []
for y in range(0, og.H0 - B, T):
    for x in range(0, og.W0 - B, T):
        if V[y:y + B, x:x + B].all(): cand.append((y, x))
rng.shuffle(cand); pick = []
for c in cand:
    if all(abs(c[0] - p[0]) >= 2 * B or abs(c[1] - p[1]) >= 2 * B for p in pick): pick.append(c)
    if len(pick) >= a.n: break
bgr = C[..., :3].astype(np.float32); LP = cv2.GaussianBlur(bgr, (0, 0), a.band if a.band > 0 else 2.5); HF = bgr - LP; out = bgr.copy()
M = cv2.getRotationMatrix2D((B / 2 - .5, B / 2 - .5), a.rot, 1.0); sel = np.zeros((og.H0, og.W0), bool)
for y, x in pick:
    pad = 8; hp = HF[y - pad:y + B + pad, x - pad:x + B + pad]
    Mp = cv2.getRotationMatrix2D(((B + 2 * pad) / 2 - .5,) * 2, a.rot, 1.0)
    hr = cv2.warpAffine(hp, Mp, (B + 2 * pad, B + 2 * pad), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[pad:-pad, pad:-pad]
    if not a.none: out[y:y + B, x:x + B] = hr if a.full else LP[y:y + B, x:x + B] + hr
    sel[y:y + B, x:x + B] = True
R = C.copy(); R[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
x0, y0 = P['offset']; im = cv2.imread(os.path.join(a.li, P['file']), -1); h, w = im.shape[:2]
cv2.imwrite(os.path.join(a.lo, P['file']), R[y0:y0 + h, x0:x0 + w])
mk['front'] = mk['front'] | sel; mk['exposed'] = mk['exposed'] | sel; mk['baked'] = mk['baked'] & ~sel
np.savez_compressed(os.path.join(a.mo, S + '.npz'), **mk)
cv2.imwrite(os.path.join(a.mo, 'sel.png'), sel.astype(np.uint8) * 255)
print(json.dumps({'n': len(pick), 'px': int(sel.sum()), 'pick': pick}))
