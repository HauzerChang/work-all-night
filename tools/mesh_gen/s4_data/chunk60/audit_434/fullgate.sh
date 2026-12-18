# chunk434 全閘:v81 無 REF(當 REF 幀)→ v82 含 REF(+dense)→ AC1m → gate_table(committed rig_v81/eval/final vs v82)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w81 /tmp/w82 /tmp/w81.* /tmp/w82.* $D/rig_v82/eval; mkdir -p /tmp/w81 /tmp/w82
bash $D/rig_v81/all4.sh final $RT /tmp/w81 /tmp/none > /tmp/g434_ref.log 2>&1
bash $D/rig_v81/ac1m.sh $D/rig_v81/cfg_final.json /tmp/w81/final $RT > /tmp/g434_ac1m_ref.log 2>&1
git checkout -- $D/rig_v81/eval
bash $D/rig_v82/all4.sh final $RT /tmp/w82 /tmp/w81 > /tmp/g434_new.log 2>&1
bash $D/rig_v82/ac1m.sh $D/rig_v82/cfg_final.json /tmp/w82/final $RT /tmp/w81/final > /tmp/g434_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w82/final/$A/fr/ac1m.json $D/rig_v82/eval/final/$A/ 2>/dev/null; done
git checkout -- $D/rig_v81/eval
python tools/mesh_gen/s4_gate_table.py $D/rig_v81/eval/final $D/rig_v82/eval/final --json $D/rig_v82/gate_table_v81_v82.json > /tmp/g434_table.log 2>&1
echo DONE > /tmp/g434_done
