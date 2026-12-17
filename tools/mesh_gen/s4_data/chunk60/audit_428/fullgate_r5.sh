# chunk428 r5:v77(--clean-behind、無 hfr r4)重跑;REF=/tmp/w76(fullgate.sh 已跑)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w77 /tmp/w77.* $D/rig_v77/eval; mkdir -p /tmp/w77
bash $D/rig_v77/all4.sh final $RT /tmp/w77 /tmp/w76 > /tmp/g428_new.log 2>&1
bash $D/rig_v77/ac1m.sh $D/rig_v77/cfg_final.json /tmp/w77/final $RT /tmp/w76/final > /tmp/g428_ac1m_new.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w76/final/$A/fr/ac1m.json $D/rig_v76/eval/final/$A/ 2>/dev/null; cp /tmp/w77/final/$A/fr/ac1m.json $D/rig_v77/eval/final/$A/; done
python tools/mesh_gen/s4_gate_table.py $D/rig_v76/eval/final $D/rig_v77/eval/final --json $D/rig_v77/gate_table_v76_v77.json > /tmp/g428_table.log 2>&1
echo DONE > /tmp/g428_done2
