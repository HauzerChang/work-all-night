#!/bin/bash
# chunk387 rig_v49 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v49/build.sh <w48_work(=rig_v48 all4 的 W/final,含 expc_ac5w、Arm_Sway/spine、Arm_Sway/fr/slots)> [tmp] [out=rig_v49/layers_final] [grow=16]
# = rig_v48/layers_final + (n)AC5L 長直軸向軟接縫 Poisson 柔化(s4_long_line 線遮罩;s4_seam_soften --cut 3 軟邊跨越帶、Ω = dilate(line,grow)∩H;只 H,s4_hidden_merge α≥250 → setup 逐位元同)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v49/layers_final}; G=${4:-16}; mkdir -p $T
L0=$D/rig_v48/layers_final; C=$W/expc_ac5w
python - <<PY
import sys,argparse,json,tempfile,numpy as np; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L0/manifest.json')); A=argparse.Namespace(layers='$L0',work='$W',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
_,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']=='tails_mass'),None,tempfile.mkdtemp()); np.savez_compressed('$T/hid_tails_mass.npz',hidden=hid,exposed=cnt>0)
PY
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/Arm_Sway/spine/jiuwei.json'))['slots']))")
MG="--opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD"
python tools/mesh_gen/s4_long_line.py $L0 $W --exp-cache $C --slots tails_mass --mask-dir $T/m0 >/dev/null
python tools/mesh_gen/s4_seam_soften.py $L0 tails_mass $T/m0/tails_mass.png $T/tails.png --mode poisson --grow $G --cut 3 --hid $T/hid_tails_mass.npz
python tools/mesh_gen/s4_hidden_merge.py $L0 $T/hid_tails_mass.npz $T/tails.png $O --slot tails_mass $MG
