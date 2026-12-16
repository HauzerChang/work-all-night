"""合成真值比對:truth=原 layers,cand=修後;sel 內 12px tile:θ 誤差(對 truth 自身 tile θ)、HF 能量比、LP ΔLab、HF 相關。
python truth.py <truth_layers> <cand_layers> <sel.png>"""
import json, sys, cv2, numpy as np
sys.path.insert(0, 'tools/mesh_gen'); import s4_orient_ghost as og
tl, cl, sp = sys.argv[1:4]; sel = cv2.imread(sp, 0) > 0
P = lambda l: next(p for p in json.load(open(l + '/manifest.json'))['parts'] if p['id'] == 'tails_mass')
A = og.canvas(tl, P(tl)); B = og.canvas(cl, P(cl))
def lphf(C):
    f = C[..., :3].astype(np.float32); lp = cv2.GaussianBlur(f, (0, 0), 2.5); return lp, f - lp
la, ha = lphf(A); lb, hb = lphf(B)
tA = og.tile_feats(sel, og.tensor(A), 12, 60); tB = og.tile_feats(sel, og.tensor(B), 12, 60)
dth = [og.dang(og.ang(tA[k]), og.ang(tB[k])) for k in tA if k in tB and np.hypot(*tA[k]) >= .35]
Lab = lambda x: cv2.cvtColor(np.clip(x, 0, 255).astype(np.uint8), cv2.COLOR_BGR2Lab).astype(np.float32)
dlp = np.linalg.norm(Lab(la)[sel] - Lab(lb)[sel], axis=1)
ea = (ha[sel] ** 2).sum(); eb = (hb[sel] ** 2).sum()
corr = float((ha[sel] * hb[sel]).sum() / np.sqrt(ea * eb))
print(json.dumps({'dth_med': round(float(np.median(dth)), 1), 'dth_gt30': round(float(np.mean(np.array(dth) > 30)), 2), 'n': len(dth),
                  'E_ratio': round(float(np.sqrt(eb / ea)), 2), 'dLP_med': round(float(np.median(dlp)), 2), 'hf_corr': round(corr, 2)}))
