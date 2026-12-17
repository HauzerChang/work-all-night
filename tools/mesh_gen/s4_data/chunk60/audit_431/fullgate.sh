# chunk431 全閘:v78 無 REF(當 REF 幀)→ v79 含 REF(+dense)→ AC1m(json 只複製進 v79 eval)→ gate_table(committed rig_v78/eval/final vs v79)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w78 /tmp/w79 /tmp/w78.* /tmp/w79.* $D/rig_v79/eval; mkdir -p /tmp/w78 /tmp/w79
bash $D/rig_v78/all4.sh final $RT /tmp/w78 /tmp/none > /tmp/g431_ref.log 2>&1
bash $D/rig_v78/ac1m.sh $D/rig_v78/cfg_final.json /tmp/w78/final $RT > /tmp/g431_ac1m_ref.log 2>&1
git checkout -- $D/rig_v78/eval
bash $D/rig_v79/all4.sh final $RT /tmp/w79 /tmp/w78 > /tmp/g431_new.log 2>&1
bash $D/rig_v79/ac1m.sh $D/rig_v79/cfg_final.json /tmp/w79/final $RT /tmp/w78/final > /tmp/g431_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w79/final/$A/fr/ac1m.json $D/rig_v79/eval/final/$A/ 2>/dev/null; done
git checkout -- $D/rig_v78/eval
python tools/mesh_gen/s4_gate_table.py $D/rig_v78/eval/final $D/rig_v79/eval/final --json $D/rig_v79/gate_table_v78_v79.json > /tmp/g431_table.log 2>&1
echo DONE > /tmp/g431_done
