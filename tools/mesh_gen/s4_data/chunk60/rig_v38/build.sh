#!/bin/bash
# chunk376 rig_v38 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v38/build.sh <w37_work>(需先跑 rig_v37/all4.sh final → <w37_work>/final/<anim>/fr)[out=rig_v38/layers_final]
# = rig_v35/layers_final + (1) tails_mass 曝光隱藏區重補(四動畫曝光聯集;rig_v6 參數)只併 setup 上層合成 α≥250 的像素 + (2) hair_main 交界 α 裂縫補實
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; O=${2:-$D/rig_v38/layers_final}; T=$(mktemp -d)
python - <<PY
import numpy as np
ds=[np.load('$W/final/%s/fr/exp.npz'%A) for A in ['Idle','Head_Tilt','Arm_Sway','Tail_Swish']]
np.savez_compressed('$T/exp_union.npz',exposed=np.any([d['exposed'] for d in ds],0),hidden=ds[0]['hidden'],count=np.sum([d['count'] for d in ds],0))
PY
python tools/mesh_gen/s4_texture_gate.py $D/rig_v35/layers_final $T/exp_union.npz --calib --json $T/gate_union.json
python tools/mesh_gen/s4_patch_fill.py $D/rig_v35/layers_final $T/exp_union.npz $T/gate_union.json $T/tails_r1.png --patch 13 --grow 6 --smooth 11 --em 4 --foreign 1.0 --residue 3 --alpha_close 7
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/final/Arm_Sway/spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_hidden_merge.py $D/rig_v35/layers_final $T/exp_union.npz $T/tails_r1.png $T/L2 --opaque 250 --setup-slots $W/final/Arm_Sway/fr/slots --order $ORD
python tools/mesh_gen/s4_alpha_crack_close.py $T/L2 $O --near hair_main
