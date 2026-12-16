# chunk425 全閘:v74 無 REF(當 REF)→ v75 含 REF(+dense)→ AC1m 兩版 → gate_table
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w74 /tmp/w75 /tmp/w74.* /tmp/w75.*; mkdir -p /tmp/w74 /tmp/w75
bash $D/rig_v74/all4.sh final $RT /tmp/w74 /tmp/none > /tmp/g425_v74.log 2>&1
bash $D/rig_v74/ac1m.sh $D/rig_v74/cfg_final.json /tmp/w74/final $RT > /tmp/g425_ac1m74.log 2>&1
git checkout -- $D/rig_v74/eval
bash $D/rig_v75/all4.sh final $RT /tmp/w75 /tmp/w74 > /tmp/g425_v75.log 2>&1
bash $D/rig_v75/ac1m.sh $D/rig_v75/cfg_final.json /tmp/w75/final $RT /tmp/w74/final > /tmp/g425_ac1m75.log 2>&1
python tools/mesh_gen/s4_gate_table.py $D/rig_v74/eval/final $D/rig_v75/eval/final --json $D/rig_v75/gate_table_v74_v75.json > /tmp/g425_table.log 2>&1
echo DONE > /tmp/g425_done
