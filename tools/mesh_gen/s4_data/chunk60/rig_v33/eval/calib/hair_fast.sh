#!/bin/bash
# bash hair_fast.sh <cfg> <work>  → hair_main AC6v2 四動畫(只 build + vertex dump,不渲染)
CFG=$1; W=$2; RT=/tmp/rt/spine-webgl.js; export NODE_PATH=$(npm root -g)
python tools/mesh_gen/s4_rig_build_v2.py --cfg $CFG --out $W/spine >/dev/null || exit 1
for A in Idle:12 Head_Tilt:24 Arm_Sway:24 Tail_Swish:24; do a=${A%:*}; n=${A#*:}
 node tools/mesh_gen/s4_rig_vertex_dump.js $W/spine $W/v_$a.json $RT hair_main 24 $a >/dev/null
 echo -n "$a "; python tools/mesh_gen/s4_rig_cloth_metric_v2.py $W/v_$a.json --slot hair_main --axis y --spine $W/spine/jiuwei.json --pin-bones chest | python -c "import json,sys;r=json.load(sys.stdin);print(r['AC6v2'],'ratio',r['angle_ratio'],'lag',r['lag_cycle'],'bend',r['bend_p95_max'],'amp',r['root_amp_deg'],r['tip_amp_deg'])"
done
