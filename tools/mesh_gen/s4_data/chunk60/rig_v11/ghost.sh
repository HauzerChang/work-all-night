#!/bin/bash
# 輸出 <work>/<tag>/ghost_<anim>/ghost.json;rig_v8 比較:RIGD=tools/mesh_gen/s4_data/chunk60/rig_v8 bash ...ghost.sh final ...(需 cfg_final 有該動畫)
# chunk346 AC10 幽靈閘:bash tools/mesh_gen/s4_data/chunk60/rig_v11/ghost.sh <tag> <spine-webgl.js> <work> <anim> <frames>
# 讀 cfg_<tag>.json 的 layers/rest_fg → marker 版(s4_ghost_mark)→ 同 cfg 換 marker 圖層 build+render → s4_ghost_count
set -e; T=$1; RT=$2; A=$4; N=$5; D=${RIGD:-tools/mesh_gen/s4_data/chunk60/rig_v11}; W=$3/$T/ghost_$A; mkdir -p $W
L=$(python -c "import json;print(json.load(open('$D/cfg_$T.json'))['layers'])"); R=$(python -c "import json;print(json.load(open('$D/cfg_$T.json'))['rest_fg'])")
python tools/mesh_gen/s4_ghost_mark.py --layers $L --rest $R --out-layers $W/layers --out-rest $W/rest_fg.png --report $W/ghost_static.json ${GHOST_ARGS} >/dev/null
python -c "import json;c=json.load(open('$D/cfg_$T.json'));c['layers']='$W/layers';c['rest_fg']='$W/rest_fg.png';json.dump(c,open('$W/cfg.json','w'))"
python tools/mesh_gen/s4_rig_build_v2.py --cfg $W/cfg.json --out $W/spine >/dev/null
node tools/mesh_gen/s4_rig_render.js $W/spine $W/fr $RT $N $A >/dev/null
python tools/mesh_gen/s4_ghost_count.py $W/fr --json $W/ghost.json
