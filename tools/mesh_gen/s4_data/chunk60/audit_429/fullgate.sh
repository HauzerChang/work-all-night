# chunk429 全閘:v76 無 REF(當 REF)→ v78 含 REF(+dense)→ AC1m 兩版(json 只複製進 v78 eval)→ gate_table
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w76 /tmp/w78 /tmp/w76.* /tmp/w78.* $D/rig_v78/eval; mkdir -p /tmp/w76 /tmp/w78
bash $D/rig_v76/all4.sh final $RT /tmp/w76 /tmp/none > /tmp/g429_ref.log 2>&1
bash $D/rig_v76/ac1m.sh $D/rig_v76/cfg_final.json /tmp/w76/final $RT > /tmp/g429_ac1m_ref.log 2>&1
git checkout -- $D/rig_v76/eval
bash $D/rig_v78/all4.sh final $RT /tmp/w78 /tmp/w76 > /tmp/g429_new.log 2>&1
bash $D/rig_v78/ac1m.sh $D/rig_v78/cfg_final.json /tmp/w78/final $RT /tmp/w76/final > /tmp/g429_ac1m_new.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w78/final/$A/fr/ac1m.json $D/rig_v78/eval/final/$A/ 2>/dev/null; done
python tools/mesh_gen/s4_gate_table.py $D/rig_v76/eval/final $D/rig_v78/eval/final --json $D/rig_v78/gate_table_v76_v78.json > /tmp/g429_table.log 2>&1
echo DONE > /tmp/g429_done
