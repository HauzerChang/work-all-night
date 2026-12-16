# chunk427 全閘:v75 無 REF(當 REF)→ v76 含 REF(+dense)→ AC1m 兩版 → gate_table
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w75 /tmp/w76 /tmp/w75.* /tmp/w76.*; mkdir -p /tmp/w75 /tmp/w76
bash $D/rig_v75/all4.sh final $RT /tmp/w75 /tmp/none > /tmp/g427_v75.log 2>&1
bash $D/rig_v75/ac1m.sh $D/rig_v75/cfg_final.json /tmp/w75/final $RT > /tmp/g427_ac1m75.log 2>&1
git checkout -- $D/rig_v75/eval
bash $D/rig_v76/all4.sh final $RT /tmp/w76 /tmp/w75 > /tmp/g427_v76.log 2>&1
bash $D/rig_v76/ac1m.sh $D/rig_v76/cfg_final.json /tmp/w76/final $RT /tmp/w75/final > /tmp/g427_ac1m76.log 2>&1
python tools/mesh_gen/s4_gate_table.py $D/rig_v75/eval/final $D/rig_v76/eval/final --json $D/rig_v76/gate_table_v75_v76.json > /tmp/g427_table.log 2>&1
echo DONE > /tmp/g427_done
