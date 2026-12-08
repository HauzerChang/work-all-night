#!/bin/bash
# chunk379 rig_v41 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v41/build.sh <w40_idle_fr> <spine-webgl.js> [out=rig_v41/layers_final]
#   <w40_idle_fr> = rig_v40 cfg_final 的 PER_SLOT Idle 渲染 fr 目錄(含 setup.png、slots/、../spine/jiuwei.json)
# (1) s4_wrong_top_fix thr40/min40(多層):清掉「上層件隱藏補料蓋住下層可見內容」—— head 蓋 choker 領結、sleeve_left 蓋手環、leg_left/leg_right 蓋靴口
# (2) 以 (1) 重渲染 setup 再跑 thr30/min20:head 蓋臉緣髮絲 3 處 + sleeve_left 小塊
set -e; D=tools/mesh_gen/s4_data/chunk60; F=$1; RT=$2; O=${3:-$D/rig_v41/layers_final}; T=$(mktemp -d)
python tools/mesh_gen/s4_wrong_top_fix.py $D/rig_v40/layers_final $F $T/La
python -c "import json;c=json.load(open('$D/rig_v40/cfg_final.json'));c['layers']='$T/La';json.dump(c,open('$T/cfg.json','w'))"
python tools/mesh_gen/s4_rig_build_v2.py --cfg $T/cfg.json --out $T/spine >/dev/null; PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $T/spine $T/fr $RT 1 Idle >/dev/null
python tools/mesh_gen/s4_wrong_top_fix.py $T/La $T/fr $O --thr 30 --min-area 20 --mask-out ${O%/}_wrongtop_mask2.png
