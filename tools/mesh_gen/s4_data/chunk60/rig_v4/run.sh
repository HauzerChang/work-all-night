#!/bin/bash
# 用法: bash tools/mesh_gen/s4_data/chunk60/rig_v4/run.sh <tag> <spine-webgl.js> [work_dir]
# build → PER_SLOT render → AC1–AC4/AC3s eval → vertex dump → AC6 cloth
set -e; T=$1; RT=$2; D=${RIGD:-tools/mesh_gen/s4_data/chunk60/rig_v4}; W=${3:-/tmp/s4_rig_v4}/$T
python tools/mesh_gen/s4_rig_build_v2.py --cfg $D/cfg_$T.json --out $W/spine >/dev/null
PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $W/spine $W/fr $RT >/dev/null
python tools/mesh_gen/s4_rig_eval.py $W/fr | python -c "import json,sys;r=json.load(sys.stdin);print('AC',r['AC'],'seams_max',max(s[0] for s in r['seams_per_frame']),max(s[1] for s in r['seams_per_frame']),'amp',r['amp_p95'])"
node tools/mesh_gen/s4_rig_vertex_dump.js $W/spine $W/verts.json $RT sash_train,sleeve_left,hair_main,tails_mass 24 >/dev/null
for s in "sash_train y" "sleeve_left x-"; do set -- $s; python tools/mesh_gen/s4_rig_cloth_metric.py $W/verts.json --slot $1 --axis $2; done
python tools/mesh_gen/s4_rig_motion_metric.py $W/spine/jiuwei.json 2>/dev/null | tail -1 || true
mkdir -p $D/eval/$T; cp $W/fr/sheet.png $W/fr/idle.gif $W/fr/report.json $D/eval/$T/ 2>/dev/null || true
