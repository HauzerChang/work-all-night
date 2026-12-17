# qg.sh <layers> <tag> : quick AC5t + AC5g/r/h gates
L=$1; T=$2; D=tools/mesh_gen/s4_data/chunk60
Q=/tmp/q76 RIGD=$D/rig_v76 bash $D/rig_v76/quick_ac5t.sh $L $T
bash tools/mesh_gen/s4_ac5g_gate.sh $L /tmp/q76/$T /tmp/q76/ac5g_$T.json && bash tools/mesh_gen/s4_ac5r_gate.sh $L /tmp/q76/$T /tmp/q76/ac5r_$T.json && bash tools/mesh_gen/s4_ac5h_gate.sh $L /tmp/q76/$T /tmp/q76/ac5h_$T.json
python -c "
import json;r=json.load(open('/tmp/q76/ac5h_$T.json'))
for k in ['hair_front_left','hair_front_right','skirt','fox_ears','head','sleeve_left','belt','hair_main']:
  v=r['parts'].get(k); print(k, v and {x:v.get(x) for x in ['E','test','thr','judged','pass_']})"
