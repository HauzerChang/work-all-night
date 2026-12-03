"""chunk345 AC6v2 校準:Swish 中 sash_train / tails_mass 骨鏈相位間距 d 掃描 → build + vertex dump → 量 lag。
python tools/mesh_gen/s4_data/chunk60/rig_v8/calib_ac6v2.py <spine-webgl.js> <work> [out.json]
期望:d=0 → |lag|<0.03(fail);d<0 → lag<0(fail);rot=0 → fail;lag 隨 d 單調增;expected = 骨鏈角相量和 的相位差。"""
import json, sys, os, subprocess, copy, numpy as np
sys.path.insert(0, 'tools/mesh_gen'); import s4_rig_cloth_metric_v2 as m
RT, WK = sys.argv[1], sys.argv[2]; OUT = sys.argv[3] if len(sys.argv) > 3 else None
base = json.load(open('tools/mesh_gen/s4_data/chunk60/rig_v7/cfg_final.json'))
def expected(rot, ph):   # 根段 ≈ 第一骨;末梢 ≈ 全鏈累積(相量和)
    z = lambda r, p: r * np.exp(-2j * np.pi * p)
    zr = z(rot[0], ph[0]); zt = sum(z(r, p) for r, p in zip(rot, ph))
    return round(float((np.angle(zr) - np.angle(zt)) / (2 * np.pi) + 0.5) % 1 - 0.5, 3)
cases = []
for slot, axis, rot, p0 in [('sash_train', 'y', [1.0, 2.0, 2.8], 0.12), ('tails_mass', 'radial', [2.5, 4.5, 6.5], 0.0)]:
    for d in [0.0, 0.04, 0.08, 0.12, 0.16, -0.08]:
        cases.append((slot, axis, rot, [p0, p0 + d, p0 + 2 * d], d))
    cases.append((slot, axis, [0.0, 0.0, 0.0], [p0] * 3, 'zero'))
res = []
for i, (slot, axis, rot, ph, d) in enumerate(cases):
    c = copy.deepcopy(base); c['extra_anims'][0]['chain_rot'][slot] = {'rot': rot, 'phase': ph}
    w = f'{WK}/c{i}'; os.makedirs(w, exist_ok=True); json.dump(c, open(f'{w}/cfg.json', 'w'))
    subprocess.run(['python', 'tools/mesh_gen/s4_rig_build_v2.py', '--cfg', f'{w}/cfg.json', '--out', f'{w}/spine'], check=True, capture_output=True)
    subprocess.run(['node', 'tools/mesh_gen/s4_rig_vertex_dump.js', f'{w}/spine', f'{w}/v.json', RT, f'{slot},head', '24', 'Tail_Swish'], check=True, capture_output=True)
    V = json.load(open(f'{w}/v.json'))['slots']
    r = m.measure(V[slot], axis, (215, 800)); r.update(slot=slot, d=d, expected=expected(rot, ph) if d != 'zero' else None)
    res.append(r); print(json.dumps(r))
    if i == 0:
        h = m.measure(V['head'], 'y', None); h.update(slot='head(region,剛體對照)'); res.append(h); print(json.dumps(h))
if OUT: json.dump(res, open(OUT, 'w'), indent=1)
