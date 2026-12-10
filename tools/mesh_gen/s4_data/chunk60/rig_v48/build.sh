#!/bin/bash
# chunk386 rig_v48 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v48/build.sh <w47_work(=rig_v47 all4 的 W/final,含 expc_ac5w、Arm_Sway/spine、Arm_Sway/fr/slots)> [tmp] [out=rig_v48/layers_final]
# = rig_v47/layers_final + (r2)AC5b 方塊硬接縫 Poisson 柔化(s4_seam_soften:接縫跨越對導引梯度 → 0,Ω = dilate(seam,6)∩H;只 H,s4_hidden_merge α≥250 → setup 逐位元同)+(r4)Poisson 致平 tile 再注入 HF
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=${2:-$(mktemp -d)}; O=${3:-$D/rig_v48/layers_final}; mkdir -p $T
L0=$D/rig_v47/layers_final; C=$W/expc_ac5w
python - <<PY
import sys,argparse,json,tempfile,numpy as np; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L0/manifest.json')); A=argparse.Namespace(layers='$L0',work='$W',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
_,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']=='tails_mass'),None,tempfile.mkdtemp()); np.savez_compressed('$T/hid_tails_mass.npz',hidden=hid,exposed=cnt>0)
PY
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/Arm_Sway/spine/jiuwei.json'))['slots']))")
MG="--opaque 250 --setup-slots $W/Arm_Sway/fr/slots --order $ORD"
python tools/mesh_gen/s4_lp_step.py $L0 $W --exp-cache $C --slots tails_mass --mask-dir $T/m0 >/dev/null
python tools/mesh_gen/s4_seam_soften.py $L0 tails_mass $T/m0/tails_mass.png $T/tails.png --mode poisson --grow 6 --hid $T/hid_tails_mass.npz
python tools/mesh_gen/s4_hidden_merge.py $L0 $T/hid_tails_mass.npz $T/tails.png $T/L1 --slot tails_mass $MG
# r4:Poisson 讓 1 個 tile 變平(AC5p 新塊 136px @ (108,444),29% 在 Ω 內)→ 只對「碰到 Ω 的 AC5p 新旗標塊」再注入 HF(ew 40)
python tools/mesh_gen/s4_flat_patch.py $T/L1 $W --exp-cache $C --slots tails_mass --mask-dir $T/fp >/dev/null
python - <<PY
import numpy as np,cv2
f=cv2.imread('$T/fp/tails_mass.png',0)>0; st=cv2.imread('$T/m0/tails_mass.png',0)>0
om=cv2.dilate(st.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))>0
n,lb,s,_=cv2.connectedComponentsWithStats(f.astype(np.uint8),connectivity=8); out=np.zeros_like(f)
for i in range(1,n):
    if om[lb==i].any(): out|=lb==i
cv2.imwrite('$T/fp_new.png',out.astype(np.uint8)*255)
PY
python tools/mesh_gen/s4_hf_inject.py $T/L1 tails_mass $T/fp_new.png $T/tails2.png --exp-cache $C --ew 40 >/dev/null
python tools/mesh_gen/s4_hidden_merge.py $T/L1 $T/hid_tails_mass.npz $T/tails2.png $O --slot tails_mass $MG
