"""S4 chunk342:骨鏈參數離線掃描(不渲染)。對單一 chain slot 用 LBS 解析計算各幀頂點,量 AC8 剪切(同 s4_rig_mesh_distort 口徑)
+ 末梢位移 p95(AC4 代理)。用來在 render 前先篩掉必然翻面的 chain 設定。
python tools/mesh_gen/s4_chain_sweep.py --cfg cfg.json --anim Tail_Swish --slot tails_mass --grid grid.json
grid.json = [{"tag":..,"chain":{覆寫 chain 鍵},"rot":[..],"phase":[..]}, ...]
限制:只模擬 chain 骨(錨骨視為靜止,hip ty 等小量忽略);曲線用純正弦(catmull 平滑後實際略不同)→ 只作排序,最終仍以渲染 + vertex dump 驗收。
"""
import json, argparse, copy, sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import s4_rig_build as v1, s4_rig_build_v2 as v2
ap = argparse.ArgumentParser(); ap.add_argument('--cfg', required=True); ap.add_argument('--anim', default='Tail_Swish')
ap.add_argument('--slot', default='tails_mass'); ap.add_argument('--grid', required=True); ap.add_argument('--frames', type=int, default=24)
ap.add_argument('--roi', default='190,700,268,898', help='img x0,y0,x1,y1:另報此區頂點最大位移(腿旁尾巴,開縫風險)')
a = ap.parse_args(); cfg = json.load(open(a.cfg)); grid = json.load(open(a.grid))
if cfg.get('layers'): v1.D = cfg['layers'].rstrip('/') + '/'
m = json.load(open(v1.D + 'manifest.json')); p = [q for q in m['parts'] if q['id'] == a.slot][0]
img = cv2.imread(v1.D + p['file'], -1); ox, oy = p['offset']; H_, W_ = img.shape[:2]
base_ch = next(c for c in cfg['chains'] if c['slot'] == a.slot)
ea = next((e for e in cfg.get('extra_anims', []) if e['name'] == a.anim), None)
def run(g):
    ch = copy.deepcopy(base_ch); ch.update(g.get('chain', {})); ch['_img'] = img
    # 最小骨架:root/hip + chain;slot 掛 hip(tails 骨在 hip 下,setup 無旋轉 → 等價)
    hip = v1.sp(258, 372)
    sk = {'bones': [{'name': 'root'}, {'name': 'hip', 'parent': 'root', 'x': hip[0], 'y': hip[1]}],
          'slots': [{'name': a.slot, 'bone': 'hip'}],
          'skins': [{'attachments': {a.slot: {a.slot: {'x': round(v1.sp(ox + W_ / 2, oy + H_ / 2)[0] - hip[0], 2),
                                                        'y': round(v1.sp(ox + W_ / 2, oy + H_ / 2)[1] - hip[1], 2), 'width': W_, 'height': H_}}}}],
          'animations': {'Idle': {'bones': {}}}, '_dur': 1.0}
    v2.add_chain(sk, ch, None)
    att = sk['skins'][0]['attachments'][a.slot][a.slot]; names = [b['name'] for b in sk['bones']]
    w = v2.world_of(sk); par = {b['name']: b.get('parent') for b in sk['bones']}
    rot = g.get('rot') or (ea['chain_rot'][a.slot]['rot'] if ea else ch['rot']); ph = g.get('phase') or (ea['chain_rot'][a.slot]['phase'] if ea else ch['phase'])
    chain = [b[0] for b in ch['bones']]
    T = np.array(att['triangles']).reshape(-1, 3); uv = np.array(att['uvs']).reshape(-1, 2); S = np.c_[uv[:, 0] * W_, -uv[:, 1] * H_]
    keep = np.array([bool((img[:, :, 3][np.clip((uv[t] * [W_, H_]).astype(int)[:, 1], 0, H_ - 1), np.clip((uv[t] * [W_, H_]).astype(int)[:, 0], 0, W_ - 1)] >= 128).any()) for t in T])
    vv = att['vertices']; infl = []; i = 0
    while i < len(vv):
        n = vv[i]; i += 1; infl.append([(names[int(vv[i + 4 * k])], vv[i + 4 * k + 1], vv[i + 4 * k + 2], vv[i + 4 * k + 3]) for k in range(n)]); i += 4 * n
    def A(P): e1 = P[T[:, 1]] - P[T[:, 0]]; e2 = P[T[:, 2]] - P[T[:, 0]]; return e1, e2
    e1s, e2s = A(S); Ms = np.stack([e1s, e2s], -1); Mi = np.linalg.inv(Ms); As = np.linalg.det(Ms)
    worst = {'fold': 0, 'shear': 0, 'disp95': 0, 'roi_max': 0}; P0 = None
    x0, y0, x1, y1 = map(float, a.roi.split(','))
    for f in range(a.frames):
        t = f / a.frames; ang = {nm: np.deg2rad(r * np.sin(2 * np.pi * (t - q))) for nm, r, q in zip(chain, rot, ph)}
        # 世界矩陣(只 chain 有旋轉)
        M = {}
        def mat(bn):
            if bn in M: return M[bn]
            b = next(x for x in sk['bones'] if x['name'] == bn); th = ang.get(bn, 0.0)
            L = np.array([[np.cos(th), -np.sin(th), b.get('x', 0)], [np.sin(th), np.cos(th), b.get('y', 0)], [0, 0, 1]])
            M[bn] = (mat(b['parent']) @ L) if b.get('parent') else L; return M[bn]
        P = np.array([sum(wt * (mat(bn) @ [bx, by, 1])[:2] for bn, bx, by, wt in vi) for vi in infl])
        if P0 is None:
            P00 = np.array([sum(wt * (np.array(w[bn]) + [bx, by]) for bn, bx, by, wt in vi) for vi in infl])
        e1, e2 = A(P); Mf = np.stack([e1, e2], -1); r = np.linalg.det(Mf) / As
        sv = np.linalg.svd(Mf @ Mi, compute_uv=False); sh = sv[:, 0] / np.maximum(sv[:, 1], 1e-6)
        worst['fold'] = max(worst['fold'], int((r[keep] < 0).sum())); worst['shear'] = max(worst['shear'], float(np.percentile(sh[keep], 99)))
        dn = np.linalg.norm(P - P00, axis=1); worst['disp95'] = max(worst['disp95'], float(np.percentile(dn, 95)))
        ix, iy = P00[:, 0] + v1.W0 / 2, v1.H0 - P00[:, 1]; rm = (ix >= x0) & (ix <= x1) & (iy >= y0) & (iy <= y1)
        if rm.any(): worst['roi_max'] = max(worst['roi_max'], float(dn[rm].max()))
    return {k: round(v, 3) if isinstance(v, float) else v for k, v in worst.items()}
for g in grid: print(json.dumps({'tag': g['tag'], **run(g)}))
