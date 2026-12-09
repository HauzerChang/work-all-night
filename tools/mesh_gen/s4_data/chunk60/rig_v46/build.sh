#!/bin/bash
# chunk384 rig_v46 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v46/build.sh <w45_work(=all4 的 W/final,含 <anim>/fr/exp.npz、Arm_Sway/spine、Arm_Sway/fr/slots)> [tmp] [out=rig_v46/layers_final]
# = rig_v45/layers_final + tails_mass 「平塊」補料 exemplar 重補:AC5w(ring pad 40)曝光怪塊 ≥30px 外擴 25px 圓核 = target_mask.png(2754px,只 H)
#   → s4_patch_fill(Criminisi patch 13 + EM 4)→ s4_hidden_merge(只併 setup 上層 α≥250 的隱藏像素 → setup 逐位元同)。
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v46/layers_final}; mkdir -p $T
python - <<PY
import numpy as np
ds=[np.load('$W/%s/fr/exp.npz'%A) for A in ['Idle','Head_Tilt','Arm_Sway','Tail_Swish']]
np.savez_compressed('$T/exp_union.npz',exposed=np.any([d['exposed'] for d in ds],0),hidden=ds[0]['hidden'],count=np.sum([d['count'] for d in ds],0))
import json; json.dump({'flag_tiles':[]},open('$T/gate_empty.json','w'))
PY
python tools/mesh_gen/s4_patch_fill.py $D/rig_v45/layers_final $T/exp_union.npz $T/gate_empty.json $T/tails_r1.png --patch 13 --grow 0 --em 4 --target_mask $D/rig_v46/target_mask.png
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/Arm_Sway/spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_hidden_merge.py $D/rig_v45/layers_final $T/exp_union.npz $T/tails_r1.png $O --opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD
