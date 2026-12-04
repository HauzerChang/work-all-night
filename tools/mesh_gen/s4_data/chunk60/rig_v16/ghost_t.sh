#!/bin/bash
# chunk347 AC10t(獨立前件複本閘):bash tools/mesh_gen/s4_data/chunk60/rig_v15/ghost_t.sh <cfg.json> <spine-webgl.js> <work> <anim> <frames>
# cfg 的 rest_fg 中「吊牌(band 0)/右手(band 2)下方仍是前件複本(box5 均差<20)」像素塗洋紅 → 同 cfg build+render → s4_ghost_count
# 負對照:setup = 0;正對照:rig_v9/cfg_final.json(吊牌重影)。FRONT 可覆寫(預設 tag_pendant:0,hand_right:2)。
set -e; C=$1; RT=$2; A=$4; N=$5; W=$3/ghost_t_$(basename $C .json)_$A; mkdir -p $W
L=$(python -c "import json;print(json.load(open('$C'))['layers'])"); R=$(python -c "import json;print(json.load(open('$C'))['rest_fg'])")
python tools/mesh_gen/s4_force_dedup.py --layers $L --rest $R --front ${FRONT:-tag_pendant:0,hand_right:2} --marker-out $W/rest_marker.png --report $W/static.json >/dev/null
python -c "import json;c=json.load(open('$C'));c['rest_fg']='$W/rest_marker.png';json.dump(c,open('$W/cfg.json','w'))"
python tools/mesh_gen/s4_rig_build_v2.py --cfg $W/cfg.json --out $W/spine >/dev/null
node tools/mesh_gen/s4_rig_render.js $W/spine $W/fr $RT $N $A >/dev/null
python -c "import json;print('static',json.load(open('$W/static.json')).get('marker_px'))"
python tools/mesh_gen/s4_ghost_count.py $W/fr --json $W/ghost_t.json
