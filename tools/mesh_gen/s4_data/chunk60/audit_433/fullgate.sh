# chunk433 全閘:v80 無 REF(當 REF 幀)→ v81 含 REF(+dense)→ AC1m → gate_table(committed rig_v80/eval/final vs v81)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w80 /tmp/w81 /tmp/w80.* /tmp/w81.* $D/rig_v81/eval; mkdir -p /tmp/w80 /tmp/w81
bash $D/rig_v80/all4.sh final $RT /tmp/w80 /tmp/none > /tmp/g433_ref.log 2>&1
bash $D/rig_v80/ac1m.sh $D/rig_v80/cfg_final.json /tmp/w80/final $RT > /tmp/g433_ac1m_ref.log 2>&1
git checkout -- $D/rig_v80/eval
bash $D/rig_v81/all4.sh final $RT /tmp/w81 /tmp/w80 > /tmp/g433_new.log 2>&1
bash $D/rig_v81/ac1m.sh $D/rig_v81/cfg_final.json /tmp/w81/final $RT /tmp/w80/final > /tmp/g433_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w81/final/$A/fr/ac1m.json $D/rig_v81/eval/final/$A/ 2>/dev/null; done
git checkout -- $D/rig_v80/eval
python tools/mesh_gen/s4_gate_table.py $D/rig_v80/eval/final $D/rig_v81/eval/final --json $D/rig_v81/gate_table_v80_v81.json > /tmp/g433_table.log 2>&1
echo DONE > /tmp/g433_done
