#!/bin/bash
# chunk392 rig_v53 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v53/build.sh <w52_work(=rig_v52 all4 的 W/final,含 expc_ac5w、Arm_Sway/spine、Arm_Sway/fr/slots)> [tmp] [out=rig_v53/layers_final]
# = rig_v52/layers_final + (t) AC5p knn-fallback 揭露的平塊(tails_mass 袖下右緣 ~(228,312) 灰紫平滑區;舊 AC5p 因同色參照 <60 靜默略過 87 tile)
#   → s4_flat_patch --fallback knn 遮罩 → s4_hf_inject(ew ${EW:-40},避開平來源;--split ${SPLIT:-24}:大塊整體放不進 V → 依 24px 格各自搜尋;--radius ${RAD:-260}:袖下右緣 V 稀疏,140 找不到來源)→ s4_hidden_merge α≥250(只 H,setup 逐位元同)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v53/layers_final}; EW=${EW:-40}; mkdir -p $T
L0=$D/rig_v52/layers_final; C=$W/expc_ac5w
python - <<PY
import sys,argparse,json,tempfile,numpy as np; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L0/manifest.json')); A=argparse.Namespace(layers='$L0',work='$W',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
_,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']=='tails_mass'),None,tempfile.mkdtemp()); np.savez_compressed('$T/hid_tails_mass.npz',hidden=hid,exposed=cnt>0)
PY
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/Arm_Sway/spine/jiuwei.json'))['slots']))")
MG="--opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD"
python tools/mesh_gen/s4_flat_patch.py $L0 $W --exp-cache $C --slots tails_mass --fallback knn --mask-dir $T/m0 >/dev/null
python tools/mesh_gen/s4_hf_inject.py $L0 tails_mass $T/m0/tails_mass.png $T/tails.png --exp-cache $C --ew $EW --split ${SPLIT:-24} --radius ${RAD:-260}
rm -rf $O; python tools/mesh_gen/s4_hidden_merge.py $L0 $T/hid_tails_mass.npz $T/tails.png $O --slot tails_mass $MG
