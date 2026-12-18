# chunk435 全閘:v82 無 REF(當 REF 幀)→ v83 含 REF(+dense)→ AC1m → gate_table(committed rig_v82/eval/final vs v83)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w82 /tmp/w83 /tmp/w82.* /tmp/w83.* $D/rig_v83/eval; mkdir -p /tmp/w82 /tmp/w83
bash $D/rig_v82/all4.sh final $RT /tmp/w82 /tmp/none > /tmp/g435_ref.log 2>&1
bash $D/rig_v82/ac1m.sh $D/rig_v82/cfg_final.json /tmp/w82/final $RT > /tmp/g435_ac1m_ref.log 2>&1
git checkout -- $D/rig_v82/eval
bash $D/rig_v83/all4.sh final $RT /tmp/w83 /tmp/w82 > /tmp/g435_new.log 2>&1
bash $D/rig_v83/ac1m.sh $D/rig_v83/cfg_final.json /tmp/w83/final $RT /tmp/w82/final > /tmp/g435_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w83/final/$A/fr/ac1m.json $D/rig_v83/eval/final/$A/ 2>/dev/null; done
git checkout -- $D/rig_v82/eval
python tools/mesh_gen/s4_gate_table.py $D/rig_v82/eval/final $D/rig_v83/eval/final --json $D/rig_v83/gate_table_v82_v83.json > /tmp/g435_table.log 2>&1
echo DONE > /tmp/g435_done
