"""S4 布料擺動評估器 AC6v2(chunk 345):以「段角度」量根→末梢相位 lag,支援徑向(扇形尾巴)。
python tools/mesh_gen/s4_rig_cloth_metric_v2.py <verts.json> --slot sash_train --axis y [--center X,Y] [--json out.json]
v1(s4_rig_cloth_metric.py)問題(chunk 345 查因):lag = 根段/末梢段「平均位移」的整數幀 cross-corr。
  - 根段位移只有 2–4px 且由父骨 + 鄰段骨反向槓桿混成 → 相位不代表根段擺動;Swish sash 根/末梢相位 0.432/0.443 → lag 0.0。
  - 24 幀解析度 0.042 週期,低於門檻 0.03 附近不可分。
  - tails_mass 是以 (215,800) 為中心的徑向扇形,用世界 x 分根/末梢 → 根/末梢錯置(tip_root_ratio 0.77)。
v2:
  - 分段:--axis y(世界 y 高=根)、x-(世界 x 大=根)、radial(離 --center(影像座標)近=根)。
  - 每段每幀以 Procrustes(2D 剛體)求相對第 0 幀的旋轉角 θ(t) → 段角度序列(含父骨共同轉動,不影響 lag)。
  - 一次諧波相位差 lag = φ_tip − φ_root(週期,正=末梢落後;次幀解析)。
  - angle_ratio = 末梢角幅 / 根角幅(布料末梢轉得比根多)。
  - 根段一次諧波能量比 h1_root 太低(<0.5)時相位不可信 → lag 記 None。
chunk370 `--spine <jiuwei.json> --pin-bones chest`:根/末梢分段**排除被 anchor2 釘在非鏈骨的頂點**(該骨權重 > --pin-w)。
  hair_main 前側一整片(軀幹上)錨 chest、設計上不擺 → y 分段的末梢帶一半是 chest 頂點,把末梢角幅稀釋(v32 靠 3 個遠端雜點
  多出的純 hr_tip 頂點才過);排除後只量真正自由擺的那片。校準見 knowledge/s4-rig-v33-hair-pinned-band.md。
AC6v2:bend_p95_max ≥ 0.8 px 且 angle_ratio ≥ 1.3 且 lag ∈ [0.03, 0.30]。校準見 knowledge/s4-rig-v8-cloth-lag.md。
"""
import json, argparse, numpy as np

def bands(P0, axis, center, frac=0.2):
    if axis == 'radial':
        cx, cy = center; c = np.array([cx - 230.0, 898.0 - cy])   # 影像→世界(s4_rig_build.sp)
        d = np.linalg.norm(P0 - c, axis=1); lo, hi = np.percentile(d, 100 * frac), np.percentile(d, 100 * (1 - frac))
        return d <= lo, d >= hi
    coord = P0[:, 1] if axis == 'y' else P0[:, 0]
    lo, hi = np.percentile(coord, 100 * frac), np.percentile(coord, 100 * (1 - frac))
    return coord >= hi, coord <= lo          # root, tip

def rot_angle(A, B):
    """B ≈ R A(各自去中心)的 R 角度(度)。"""
    a = A - A.mean(0); b = B - B.mean(0)
    s = (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum(); c = (a * b).sum()
    return float(np.degrees(np.arctan2(s, c)))

def harm(x):
    n = len(x); x = np.asarray(x) - np.mean(x); w = np.exp(-2j * np.pi * np.arange(n) / n); c = (x * w).sum()
    p1 = 2 * abs(c) ** 2 / n; tot = (x ** 2).sum()
    return 2 * abs(c) / n, float(-np.angle(c) / (2 * np.pi)), float(p1 / tot) if tot > 1e-12 else 0.0

def pts(R, fr):
    P = np.array(fr, float).reshape(-1, 2)
    if R['type'] == 'region':
        BL, UL, UR, BR = P; s = np.linspace(0, 1, 21); u, v = np.meshgrid(s, s); u, v = u.ravel()[:, None], v.ravel()[:, None]
        top = UL + (UR - UL) * u; bot = BL + (BR - BL) * u; return top + (bot - top) * v
    return P

def pinned_mask(spine_json, slot, pin_bones, pin_w):
    sk = json.load(open(spine_json)); bn = [b['name'] for b in sk['bones']]
    att = [a for sn in sk['skins'] for k, v in sn['attachments'].items() if k == slot for a in v.values()][0]
    v = att['vertices']
    if len(v) == len(att['uvs']): return None          # unweighted
    i = 0; out = []
    while i < len(v):
        n = int(v[i]); i += 1; w = 0.0
        for _ in range(n):
            if bn[int(v[i])] in pin_bones: w += v[i + 3]
            i += 4
        out.append(w > pin_w)
    return np.array(out)

def measure(R, axis, center=None, pinned=None):
    F = [pts(R, f) for f in R['frames']][:-1]   # 最後一幀 = 第 0 幀(loop)
    P0 = F[0]
    if pinned is not None and len(pinned) == len(P0):
        free = ~pinned; Pf = P0[free]; r_, t_ = bands(Pf, axis, center)
        root = np.zeros(len(P0), bool); tip = root.copy(); root[np.nonzero(free)[0][r_]] = True; tip[np.nonzero(free)[0][t_]] = True
    else:
        root, tip = bands(P0, axis, center)
    A = np.c_[P0, np.ones(len(P0))]; bend = []; th_r, th_t = [], []
    for P in F:
        u = P - P0; res = u - A @ np.linalg.lstsq(A, u, rcond=None)[0]
        bend.append(float(np.percentile(np.linalg.norm(res, axis=1), 95)))
        th_r.append(rot_angle(P0[root], P[root])); th_t.append(rot_angle(P0[tip], P[tip]))
    ar, pr, hr = harm(th_r); at, pt, ht = harm(th_t)
    lag = (pt - pr + 0.5) % 1.0 - 0.5
    ratio = at / max(ar, 1e-3)
    ok_phase = hr >= 0.5 and ht >= 0.5 and ar >= 0.05
    out = {'bend_p95_max': round(max(bend), 2), 'root_amp_deg': round(ar, 3), 'tip_amp_deg': round(at, 3),
           'angle_ratio': round(ratio, 2), 'h1_root': round(hr, 2), 'h1_tip': round(ht, 2),
           'lag_cycle': round(lag, 3) if ok_phase else None}
    out['AC6v2'] = bool(out['bend_p95_max'] >= 0.8 and ratio >= 1.3 and ok_phase and 0.03 <= lag <= 0.30)
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('j'); ap.add_argument('--slot', required=True)
    ap.add_argument('--axis', default='y', choices=['y', 'x-', 'radial']); ap.add_argument('--center', default='215,800')
    ap.add_argument('--json'); ap.add_argument('--spine'); ap.add_argument('--pin-bones', default='')
    ap.add_argument('--pin-w', type=float, default=0.5); a = ap.parse_args()
    R = json.load(open(a.j))['slots'][a.slot]
    out = {'slot': a.slot, 'type': R['type'], 'axis': a.axis, **measure(R, a.axis, tuple(map(float, a.center.split(','))),
           pinned_mask(a.spine, a.slot, set(a.pin_bones.split(',')), a.pin_w) if (a.spine and a.pin_bones) else None)}
    if a.spine and a.pin_bones: out['pin_bones'] = a.pin_bones
    print(json.dumps(out))
    if a.json: json.dump(out, open(a.json, 'w'), indent=1)
