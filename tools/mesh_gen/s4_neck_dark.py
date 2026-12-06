"""S4 chunk367:AC12n 頸肩「被帶出的隱藏暗」閘 —— 包 s4_dark_carry.py(--chroma 255 --open 2 --qvis 1 --roi)跑多件、逐幀加總。
旗標 = 件為最上層 ∧ final Y<70 ∧ setup 合成同位置 Y≥110 ∧ 非 co-move ∧ 反推該件 setup 位置 q 時本件在 q 不是最上層(= setup 被上層蓋住的暗底墊被帶出來)。
與 AC12d 差別:不限中性色(choker 紅鍊、暗紅底墊也算)、open 2(保留 2px 細楔)、qvis(本來就看得到、只是跟件剛性移動的暗特徵不算)。
校準(chunk367,v29):正對照 Head_Tilt f21 hfl 肩上暗楔(目視明確)= 12;負對照:tag_pendant 左緣天然暗紅布(rest_torso x341–347 y456–494)以 ROI 排除,
hfr 頸後髮被頸緣移開露出(hfr 原本在頸後、物理合理)= qvis/top 判定不計(混色 AA 像素不屬單一件)。
python tools/mesh_gen/s4_neck_dark.py <fr> --spine S --verts V [--slots a,b] [--roi x0,y0,x1,y1] [--thr 4] [--json J]"""
import argparse, json, subprocess, sys, os, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('fr'); ap.add_argument('--spine', required=True); ap.add_argument('--verts', required=True)
ap.add_argument('--slots', default='hair_front_left,hair_front_right,choker,earrings,hair_main,head,rest_torso,rest_head,sleeve_left')
ap.add_argument('--roi', default='225,170,365,245'); ap.add_argument('--thr', type=int, default=4); ap.add_argument('--json')
a = ap.parse_args(); T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 's4_dark_carry.py')
per, tot = {}, None
for s in a.slots.split(','):
    out = subprocess.run([sys.executable, T, a.fr, '--slot', s, '--spine', a.spine, '--verts', a.verts, '--chroma', '255', '--open', '2', '--qvis', '1', '--roi', a.roi], capture_output=True, text=True, check=True).stdout
    r = json.loads(out.strip().splitlines()[-1]); per[s] = {'max': r['max'], 'mean': r['mean'], 'worst_frame': r['worst_frame']}
    v = np.array(r['per_frame']); tot = v if tot is None else tot + v
res = {'AC12n': int(tot.max()) <= a.thr, 'max': int(tot.max()), 'worst_frame': int(tot.argmax()), 'mean': round(float(tot.mean()), 2), 'thr': a.thr, 'roi': a.roi, 'per_slot': {k: v for k, v in per.items() if v['max']}}
if a.json: json.dump(res, open(a.json, 'w'), indent=1)
print(json.dumps(res))
