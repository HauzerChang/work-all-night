# chunk432 r2 全閘:REF 沿用 r1 的 /tmp/w79(v79 無 REF 版,未變)→ v80(c2n)含 REF(+dense)→ AC1m → gate_table
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w80 /tmp/w80.* $D/rig_v80/eval; mkdir -p /tmp/w80
bash $D/rig_v80/all4.sh final $RT /tmp/w80 /tmp/w79 > /tmp/g432b_new.log 2>&1
bash $D/rig_v80/ac1m.sh $D/rig_v80/cfg_final.json /tmp/w80/final $RT /tmp/w79/final > /tmp/g432b_ac1m.log 2>&1
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do cp /tmp/w80/final/$A/fr/ac1m.json $D/rig_v80/eval/final/$A/ 2>/dev/null; done
git checkout -- $D/rig_v79/eval
python tools/mesh_gen/s4_gate_table.py $D/rig_v79/eval/final $D/rig_v80/eval/final --json $D/rig_v80/gate_table_v79_v80.json > /tmp/g432b_table.log 2>&1
echo DONE > /tmp/g432b_done
