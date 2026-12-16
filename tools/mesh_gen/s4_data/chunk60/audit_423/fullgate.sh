# chunk423 全閘:v73 無 REF(當 REF)→ v74 含 REF(+dense)→ AC1m 兩版 → gate_table
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w73 /tmp/w74 /tmp/w73.* /tmp/w74.*; mkdir -p /tmp/w73 /tmp/w74
bash $D/rig_v73/all4.sh final $RT /tmp/w73 /tmp/none > /tmp/g423_v73.log 2>&1
bash $D/rig_v73/ac1m.sh $D/rig_v73/cfg_final.json /tmp/w73/final $RT > /tmp/g423_ac1m73.log 2>&1
git checkout -- $D/rig_v73/eval
bash $D/rig_v74/all4.sh final $RT /tmp/w74 /tmp/w73 > /tmp/g423_v74.log 2>&1
bash $D/rig_v74/ac1m.sh $D/rig_v74/cfg_final.json /tmp/w74/final $RT /tmp/w73/final > /tmp/g423_ac1m74.log 2>&1
python tools/mesh_gen/s4_gate_table.py $D/rig_v73/eval/final $D/rig_v74/eval/final --json $D/rig_v74/gate_table_v73_v74.json > /tmp/g423_table.log 2>&1
echo DONE > /tmp/g423_done
