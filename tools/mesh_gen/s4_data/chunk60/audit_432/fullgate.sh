# chunk432 全閘:v79 無 REF(當 REF 幀)→ v80 含 REF(+dense)→ AC1m(json 只複製進 v80 eval)→ gate_table(committed rig_v79/eval/final vs v80)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w79 /tmp/w80 /tmp/w79.* /tmp/w80.* $D/rig_v80/eval; mkdir -p /tmp/w79 /tmp/w80
bash $D/rig_v79/all4.sh final $RT /tmp/w79 /tmp/none > /tmp/g432_ref.log 2>&1
bash $D/rig_v79/ac1m.sh $D/rig_v79/cfg_final.json /tmp/w79/final $RT > /tmp/g432_ac1m_ref.log 2>&1
git checkout -- $D/rig_v79/eval
bash $D/rig_v80/all4.sh final $RT /tmp/w80 /tmp/w79 > /tmp/g432_new.log 2>&1
bash $D/rig_v80/ac1m.sh $D/rig_v80/cfg_final.json /tmp/w80/final $RT /tmp/w79/final > /tmp/g432_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w80/final/$A/fr/ac1m.json $D/rig_v80/eval/final/$A/ 2>/dev/null; done
git checkout -- $D/rig_v79/eval
python tools/mesh_gen/s4_gate_table.py $D/rig_v79/eval/final $D/rig_v80/eval/final --json $D/rig_v80/gate_table_v79_v80.json > /tmp/g432_table.log 2>&1
echo DONE > /tmp/g432_done
