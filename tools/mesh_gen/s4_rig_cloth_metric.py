"""S4 布料擺動評估器 AC6(chunk 340):量某 slot 在 Idle 中是「整塊剛體轉」還是「像布一樣彎 + 末梢 lag」。
python tools/mesh_gen/s4_rig_cloth_metric.py <verts.json> --slot sash_train --axis y [--json out.json]
輸入 = s4_rig_vertex_dump.js 的精確世界頂點(v0 用光流,暗色披帛上剛體轉也量出 bend 8.2px → 誤校準,棄用)。
region 以 4 角雙線性展成 21×21 點;mesh 直接用頂點。位移 = fk − f00。
  - bend_p95:位移 − 最小平方仿射擬合 的殘差 p95(px)。剛體/仿射 ≡ 0;布料彎曲 > 0。
  - 沿 --axis(y:世界 y 高=根;x-:世界 x 大=根)取根段(前 20%)/末梢段(後 20%)平均位移,投影到末梢擺動主軸(PCA),
    tip_range/root_range 與 tip 相對 root 的相位 lag(循環 cross-correlation,單位=週期,正=末梢落後)。
AC6(布料):bend_p95_max ≥ 0.8 px 且 tip_range ≥ 2×root_range 且 lag ∈ [0.03, 0.30]。
校準見 knowledge/s4-rig-v3-cloth.md(剛體 region 必 fail、零運動必 fail)。
"""
import json, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('j'); ap.add_argument('--slot', required=True)
ap.add_argument('--axis', default='y', choices=['y', 'x-']); ap.add_argument('--json')
a = ap.parse_args(); R = json.load(open(a.j))['slots'][a.slot]
def pts(fr):
    P = np.array(fr, float).reshape(-1, 2)
    if R['type'] == 'region':   # BL,UL,UR,BR
        BL, UL, UR, BR = P; s = np.linspace(0, 1, 21); u, v = np.meshgrid(s, s); u, v = u.ravel()[:, None], v.ravel()[:, None]
        top = UL + (UR - UL) * u; bot = BL + (BR - BL) * u; return top + (bot - top) * v
    return P
F = [pts(f) for f in R['frames']]; P0 = F[0]
coord = P0[:, 1] if a.axis == 'y' else P0[:, 0]
lo, hi = np.percentile(coord, 20), np.percentile(coord, 80)
root, tip = coord >= hi, coord <= lo
A = np.c_[P0, np.ones(len(P0))]
bend, rd, td = [], [], []
for P in F:
    u = P - P0; res = u - A @ np.linalg.lstsq(A, u, rcond=None)[0]
    bend.append(float(np.percentile(np.linalg.norm(res, axis=1), 95)))
    rd.append(u[root].mean(0)); td.append(u[tip].mean(0))
# 擺動軸 = 末梢位移序列的第一主成分(chunk340:袖子根部以 x 平移為主、末梢以 y 擺為主,固定分量會量錯 lag)
RD, TD = np.array(rd[:-1]), np.array(td[:-1]); ax = np.linalg.svd(TD - TD.mean(0))[2][0]
r, t = RD @ ax, TD @ ax; rr, tr = float(np.ptp(r)), float(np.ptp(t))
n = len(r); rc, tc = r - r.mean(), t - t.mean()
cc = [float((rc * np.roll(tc, -k)).sum()) for k in range(n)]
k = int(np.argmax(cc)); lag = k / n if k <= n // 2 else (k - n) / n
out = {'slot': a.slot, 'type': R['type'], 'bend_p95_max': round(max(bend), 2), 'root_range': round(rr, 2), 'tip_range': round(tr, 2),
       'tip_root_ratio': round(tr / max(rr, 0.05), 2), 'lag_cycle': round(lag, 3)}
out['AC6_cloth'] = bool(out['bend_p95_max'] >= 0.8 and tr >= 2 * rr and 0.03 <= lag <= 0.30)
print(json.dumps(out))
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
