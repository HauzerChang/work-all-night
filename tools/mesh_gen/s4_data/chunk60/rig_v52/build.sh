#!/bin/bash
# chunk390 rig_v52 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v52/build.sh <w51_work(=rig_v51 all4 的 W/final,含 expc_ac5w、Arm_Sway/fr/slots)> [tmp] [out=rig_v52/layers_final]
# = rig_v51/layers_final + (r) 紗罩對比回復:tails_mass 在 sleeve_left(紗袖)下的曝光 H 只放大 L 高頻(s4_veil_restore,σ2、feather 6、k 二分到 r_sd=1.0)
#   → 放大後潛伏的 y≈438 橫向軟接縫冒過 AC5L → s4_long_line 線遮罩 + s4_seam_soften poisson(grow 6、cut 3,只 H)→ s4_hidden_merge α≥250(setup 逐位元同)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v52/layers_final}; G=${G:-6}; mkdir -p $T
L0=$D/rig_v51/layers_final; C=$W/expc_ac5w
rm -rf $T/LA; python tools/mesh_gen/s4_veil_restore.py $L0 $W $T/LA --exp-cache $C --slot tails_mass --target 1.0 --sigma 2 --feather 6
python - <<PY
import sys,argparse,json,tempfile,numpy as np; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L0/manifest.json')); A=argparse.Namespace(layers='$L0',work='$W',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
_,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']=='tails_mass'),None,tempfile.mkdtemp()); np.savez_compressed('$T/hid_tails_mass.npz',hidden=hid,exposed=cnt>0)
PY
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/Arm_Sway/spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_long_line.py $T/LA $W --exp-cache $C --slots tails_mass --mask-dir $T/m0 >/dev/null
python tools/mesh_gen/s4_seam_soften.py $T/LA tails_mass $T/m0/tails_mass.png $T/tails.png --mode poisson --grow $G --cut 3 --hid $T/hid_tails_mass.npz
rm -rf $O; python tools/mesh_gen/s4_hidden_merge.py $T/LA $T/hid_tails_mass.npz $T/tails.png $O --slot tails_mass --opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD
