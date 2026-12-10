#!/bin/bash
# chunk388 rig_v50 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v50/build.sh <w49_work(=rig_v49 all4 的 W/final,含 expc_ac5w、Arm_Sway/spine、Arm_Sway/fr/slots)> [tmp] [out=rig_v50/layers_final]
# = rig_v49/layers_final + (o)AC5o 相干崩塌(mosaic)區沿流向 LIC 平滑 + 流向白噪聲 HF 注入(s4_tex_coh low tile → close13 grow4 ∩ H;
#   s4_flow_smooth 參數:rho 8、σ_along 3、L 8、2 iters、hf 1.0;只 H,s4_hidden_merge α≥250 → setup 逐位元同)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v50/layers_final}; mkdir -p $T
L0=$D/rig_v49/layers_final; C=$W/expc_ac5w
python - <<PY
import sys,argparse,json,tempfile,numpy as np; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L0/manifest.json')); A=argparse.Namespace(layers='$L0',work='$W',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
_,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']=='tails_mass'),None,tempfile.mkdtemp()); np.savez_compressed('$T/hid_tails_mass.npz',hidden=hid,exposed=cnt>0)
PY
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/Arm_Sway/spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_tex_coh.py $L0 $W --exp-cache $C --slots tails_mass --mask-dir $T/m0 >/dev/null
python tools/mesh_gen/s4_flow_smooth.py $L0 tails_mass $T/m0/tails_mass.png $T/hid_tails_mass.npz $T/tails.png --rho 8 --sa 3 --L 8 --iters 2 --hf 1.0
python tools/mesh_gen/s4_hidden_merge.py $L0 $T/hid_tails_mass.npz $T/tails.png $O --slot tails_mass --opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD
