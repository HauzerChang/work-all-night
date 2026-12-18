# chunk436 r3 全閘:REF = v83 全閘幀(/tmp/w83,fullgate.sh 跑完才有)→ v85 含 REF(+dense)→ AC1m → gate_table(rig_v83/eval/final vs v85)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
[ -d /tmp/w83/final/Idle/code ] || { echo "need /tmp/w83 from fullgate.sh"; exit 1; }
rm -rf /tmp/w85 /tmp/w85.* $D/rig_v85/eval; mkdir -p /tmp/w85
bash $D/rig_v85/all4.sh final $RT /tmp/w85 /tmp/w83 > /tmp/g436b_new.log 2>&1
bash $D/rig_v85/ac1m.sh $D/rig_v85/cfg_final.json /tmp/w85/final $RT /tmp/w83/final > /tmp/g436b_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w85/final/$A/fr/ac1m.json $D/rig_v85/eval/final/$A/ 2>/dev/null; done
python tools/mesh_gen/s4_gate_table.py $D/rig_v83/eval/final $D/rig_v85/eval/final --json $D/rig_v85/gate_table_v83_v85.json > /tmp/g436b_table.log 2>&1
echo DONE > /tmp/g436b_done
