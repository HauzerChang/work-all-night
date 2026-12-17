# chunk428 全閘:v76 無 REF(當 REF)→ v77 含 REF(+dense)→ AC1m 兩版 → gate_table
set -x; D=tools/mesh_gen/s4_data/chunk60; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
rm -rf /tmp/w76 /tmp/w77 /tmp/w76.* /tmp/w77.*; mkdir -p /tmp/w76 /tmp/w77
bash $D/rig_v76/all4.sh final $RT /tmp/w76 /tmp/none > /tmp/g428_ref.log 2>&1
bash $D/rig_v76/ac1m.sh $D/rig_v76/cfg_final.json /tmp/w76/final $RT > /tmp/g428_ac1m_ref.log 2>&1
git checkout -- $D/rig_v76/eval
bash $D/rig_v77/all4.sh final $RT /tmp/w77 /tmp/w76 > /tmp/g428_new.log 2>&1
bash $D/rig_v77/ac1m.sh $D/rig_v77/cfg_final.json /tmp/w77/final $RT /tmp/w76/final > /tmp/g428_ac1m_new.log 2>&1
python tools/mesh_gen/s4_gate_table.py $D/rig_v76/eval/final $D/rig_v77/eval/final --json $D/rig_v77/gate_table_v76_v77.json > /tmp/g428_table.log 2>&1
echo DONE > /tmp/g428_done
