#!/bin/bash
# chunk385 rig_v47 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v47/build.sh <w46_work(=rig_v46 all4 的 W/final,含 expc_ac5w、Arm_Sway/spine、Arm_Sway/fr/slots)> [tmp] [out=rig_v47/layers_final]
# = rig_v46/layers_final + AC5p 平塊「紋理注入」(s4_hf_inject:保留補料低頻色,搬本件 V 同色處 σ2.5 高頻;只 H,s4_hidden_merge α≥250 → setup 逐位元同)
#   r1:AC5p 旗標(tails_mass + boot_right)外擴 4px 注入(ew 8);r2:boot_right 殘旗標再注入(ew 40,避開平來源)。
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v47/layers_final}; mkdir -p $T
L0=$D/rig_v46/layers_final; C=$W/expc_ac5w
python - <<PY
import sys,argparse,json,tempfile,numpy as np; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L0/manifest.json')); A=argparse.Namespace(layers='$L0',work='$W',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
for s in ['tails_mass','boot_right']:
    _,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']==s),None,tempfile.mkdtemp()); np.savez_compressed('$T/hid_%s.npz'%s,hidden=hid,exposed=cnt>0)
PY
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/Arm_Sway/spine/jiuwei.json'))['slots']))")
MG="--opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD"
python tools/mesh_gen/s4_flat_patch.py $L0 $W --exp-cache $C --slots tails_mass,boot_right --mask-dir $T/m0 >/dev/null
python tools/mesh_gen/s4_hf_inject.py $L0 tails_mass $T/m0/tails_mass.png $T/tails.png --exp-cache $C >/dev/null
python tools/mesh_gen/s4_hf_inject.py $L0 boot_right $T/m0/boot_right.png $T/boot.png --exp-cache $C >/dev/null
python tools/mesh_gen/s4_hidden_merge.py $L0 $T/hid_tails_mass.npz $T/tails.png $T/L1 --slot tails_mass $MG
python tools/mesh_gen/s4_hidden_merge.py $T/L1 $T/hid_boot_right.npz $T/boot.png $T/L1 --slot boot_right $MG
python tools/mesh_gen/s4_flat_patch.py $T/L1 $W --exp-cache $C --slots boot_right --mask-dir $T/m1 >/dev/null
python tools/mesh_gen/s4_hf_inject.py $T/L1 boot_right $T/m1/boot_right.png $T/boot2.png --exp-cache $C --ew 40 >/dev/null
python tools/mesh_gen/s4_hidden_merge.py $T/L1 $T/hid_boot_right.npz $T/boot2.png $O --slot boot_right $MG
