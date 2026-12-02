"""S4 AC8 mesh 自撕裂/剪切閘(chunk342)。
python tools/mesh_gen/s4_rig_mesh_distort.py <spine/jiuwei.json> <verts.json> --slot tails_mass [--slot ...]
背景:大擺幅(Tail_Swish)時,骨鏈權重帶交界處的三角形被剪切,兩尾間的透明凹口被拉進毛裡 → 毛中露洞。
AC3s 把 slot 自身閉運算內透明當「天然縫」扣除,看不到;像素版 self-gap(9px close)也抓不到(凹口通外側)→ 改量幾何。
指標(每幀、每三角形):面積比 r = A_frame / A_setup(setup = uv×(W,H),y 翻轉成世界向上)。剛體/平移 ≡ 1。
  - fold = r < 0 的三角形數(翻面);
  - bad_frac = r ∉ [0.67, 1.5] 的三角形比例(只算 texture 有不透明像素的三角,純透明格不算);
  - shear_p99 = 每三角最大主伸長比(singular value 比)p99 —— 剪切不改面積也會撕開凹口,所以另量。
AC8:每幀 fold=0、bad_frac ≤ 1%、shear_p99 ≤ 1.6(Idle 已目視乾淨者 1.41)。校準見 knowledge/s4-rig-v5-swish.md。
"""
import json, argparse, numpy as np, cv2, os
ap = argparse.ArgumentParser(); ap.add_argument('sk'); ap.add_argument('verts'); ap.add_argument('--slot', action='append', required=True)
ap.add_argument('--json'); a = ap.parse_args()
sk = json.load(open(a.sk)); V = json.load(open(a.verts))['slots']
page = cv2.imread(os.path.join(os.path.dirname(a.sk), 'jiuwei.png'), -1)
lines = open(os.path.join(os.path.dirname(a.sk), 'jiuwei.atlas')).read().split('\n'); reg = {}
for i, L in enumerate(lines):
    if L and not L.startswith(' ') and i + 2 < len(lines) and lines[i + 2].strip().startswith('xy'):
        x, y = map(int, lines[i + 2].split(':')[1].split(',')); w, h = map(int, lines[i + 3].split(':')[1].split(','))
        reg[L] = page[y:y + h, x:x + w, 3]
out = {}
for nm in a.slot:
    att = sk['skins'][0]['attachments'][nm][nm]; W, H = att['width'], att['height']
    T = np.array(att['triangles']).reshape(-1, 3); uv = np.array(att['uvs'], float).reshape(-1, 2)
    S = np.c_[uv[:, 0] * W, -uv[:, 1] * H]
    al = reg[nm]; keep = []
    for t in T:
        pts = (uv[t] * [W, H]).astype(np.int32); m = np.zeros_like(al); cv2.fillConvexPoly(m, pts, 1)
        keep.append(bool(((al >= 128) & (m > 0)).any()))
    keep = np.array(keep)
    def tri_mats(P):
        e1 = P[T[:, 1]] - P[T[:, 0]]; e2 = P[T[:, 2]] - P[T[:, 0]]
        return np.stack([e1, e2], -1)  # (n,2,2)
    Ms = tri_mats(S); As = np.linalg.det(Ms); Mi = np.linalg.inv(Ms)
    rows = []
    for fr in V[nm]['frames']:
        if fr is None: continue
        P = np.array(fr, float).reshape(-1, 2); Mf = tri_mats(P)
        r = np.linalg.det(Mf) / As
        J = Mf @ Mi; sv = np.linalg.svd(J, compute_uv=False); sh = sv[:, 0] / np.maximum(sv[:, 1], 1e-6)
        rk, sk_ = r[keep], sh[keep]
        rows.append({'fold': int((rk < 0).sum()), 'bad_frac': float(((rk < 0.67) | (rk > 1.5)).mean()),
                     'shear_p99': float(np.percentile(sk_, 99)), 'r_min': float(rk.min()), 'r_max': float(rk.max())})
    o = {'tris': int(keep.sum()), 'fold_max': max(x['fold'] for x in rows), 'bad_frac_max': round(max(x['bad_frac'] for x in rows), 4),
         'shear_p99_max': round(max(x['shear_p99'] for x in rows), 3), 'r_min': round(min(x['r_min'] for x in rows), 3),
         'r_max': round(max(x['r_max'] for x in rows), 3)}
    o['worst_frame'] = int(np.argmax([x['shear_p99'] for x in rows]))
    o['AC8'] = bool(o['fold_max'] == 0 and o['bad_frac_max'] <= 0.01 and o["shear_p99_max"] <= 1.6)
    out[nm] = o
print(json.dumps(out))
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
