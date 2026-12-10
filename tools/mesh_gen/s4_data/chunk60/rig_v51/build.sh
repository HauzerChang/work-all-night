#!/bin/bash
# chunk389 rig_v51 layers(兩段):bash tools/mesh_gen/s4_data/chunk60/rig_v51/build.sh <w50_work(=rig_v50 all4 的 W/final,含 expc_ac5w、Arm_Sway/spine)> [tmp] [out=rig_v51/layers_final] [w51pre_work]
#   段 A(無第 4 參數)→ out = 改歸+流向補;對段 A 結果跑 rig_v51/all4.sh 得 W51pre/final → 再帶第 4 參數跑段 B:s4_exposure_census mask + s4_mimic_fill tails_mass(min-blob 20)= final
# = rig_v50/layers_final + (p)AC12v 夾縫帶改歸:像上層件(平衡 kNN ≥0.65)的 P 可見細帶 → 上層件 C(像素原樣 α255,setup 逐位元同);
#   P(tails_mass)原處 TELEA r4 → s4_flow_smooth(rho 8、σ_along 3、L 8、2 iters、hf 1.0、grow 3、close 5)沿流向毛束化(只 H ∪ 搬移帶)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v51/layers_final}; WP=$4; mkdir -p $T
if [ -n "$WP" ]; then  # 段 B:r5 擬態重補(sash 帶下 tails TELEA 混出 sash 色 → AC5x tails blob 35)
  rm -rf $T/LA; cp -r $O $T/LA
  python tools/mesh_gen/s4_exposure_census.py $T/LA assets/jiuwei_yanlian_char_crop.png $WP --mask-dir $T/mk --json $T/x.json >/dev/null
  python tools/mesh_gen/s4_mimic_fill.py $T/LA $T/mk $O --slots tails_mass --min-blob 20; exit 0
fi
L0=$D/rig_v50/layers_final; C=$W/expc_ac5w; SP=$W/Arm_Sway/spine/jiuwei.json
python tools/mesh_gen/s4_gap_reassign.py $L0 $SP $T/L1 --hf 0 --mask-out $T/mv.npz
python - <<PY
import sys,argparse,json,tempfile,numpy as np,cv2; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L0/manifest.json')); A=argparse.Namespace(layers='$L0',work='$W',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
_,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']=='tails_mass'),None,tempfile.mkdtemp()); mv=np.load('$T/mv.npz')['tails_mass']
np.savez_compressed('$T/hid_tails_mass.npz',hidden=hid|mv,exposed=cnt>0); np.savez_compressed('$T/hid_old.npz',hidden=hid); np.savez_compressed('$T/hid_mv.npz',hidden=mv); cv2.imwrite('$T/band.png',(mv*255).astype(np.uint8))
PY
python tools/mesh_gen/s4_flow_smooth.py $T/L1 tails_mass $T/band.png $T/hid_tails_mass.npz $T/tails.png --rho 8 --sa 3 --L 8 --iters 2 --hf 1.0 --grow 3 --close 5
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$SP'))['slots']))")
# 舊 H:上層件合成 α≥250 才收(同 v50);搬移帶:已被 C 以 α255 蓋住(v50 setup 渲染看不到新 C α)→ 無條件收
python tools/mesh_gen/s4_hidden_merge.py $T/L1 $T/hid_old.npz $T/tails.png $T/L2 --slot tails_mass --opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD
python tools/mesh_gen/s4_hidden_merge.py $T/L2 $T/hid_mv.npz $T/tails.png $O --slot tails_mass
