# chunk429 r8:v78(+revert_px)重跑 v78 段(REF=/tmp/w76 沿用 fullgate.sh)
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w78 /tmp/w78.* $D/rig_v78/eval; mkdir -p /tmp/w78
bash $D/rig_v78/all4.sh final $RT /tmp/w78 /tmp/w76 > /tmp/g429r8_new.log 2>&1
bash $D/rig_v78/ac1m.sh $D/rig_v78/cfg_final.json /tmp/w78/final $RT /tmp/w76/final > /tmp/g429r8_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w78/final/$A/fr/ac1m.json $D/rig_v78/eval/final/$A/ 2>/dev/null; done
git checkout -- $D/rig_v76/eval 2>/dev/null
python tools/mesh_gen/s4_gate_table.py $D/rig_v76/eval/final $D/rig_v78/eval/final --json $D/rig_v78/gate_table_v76_v78.json > /tmp/g429r8_table.log 2>&1
echo DONE > /tmp/g429r8_done
