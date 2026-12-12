#!/bin/bash
# chunk398:= rig_v42/ac1m.sh + --ref-excess(AC1m_r 新旗標只計 excess>tol 塊)。chunk380 AC1m:bash ac1m.sh <cfg.json> <real_work(=all4 的 W/<tag>)> <spine-webgl.js> [ref_real_work ref_code_work]
#   以 cfg 的 layers/rest_fg 產類別碼 layers(V 紅/H 綠)→ 同 cfg 重建 → PER_SLOT 渲染四動畫 → s4_motion_wrongtop eval
#   產物:<real_work>/<anim>/code/(碼渲染)、<real_work>/<anim>/fr/ac1m.json
set -e; CFG=$1; RW=$2; RT=$3; RR=$4; T=$(mktemp -d)
LY=$(python -c "import json;print(json.load(open('$CFG'))['layers'])"); RF=$(python -c "import json;print(json.load(open('$CFG'))['rest_fg'])")
python tools/mesh_gen/s4_motion_wrongtop.py make-code $LY $RF $RW/Idle/fr $T/Lc $T/rest_c.png >/dev/null
python -c "import json;c=json.load(open('$CFG'));c['layers']='$T/Lc';c['rest_fg']='$T/rest_c.png';json.dump(c,open('$T/cfg.json','w'))"
python tools/mesh_gen/s4_rig_build_v2.py --cfg $T/cfg.json --out $T/spine >/dev/null
for AN in "Idle 12" "Head_Tilt 24" "Arm_Sway 24" "Tail_Swish 24"; do set -- $AN
  (rm -rf $RW/$1/code && mkdir -p $RW/$1/code && cp -r $T/spine $RW/$1/code/spine && PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $RW/$1/code/spine $RW/$1/code/fr $RT $2 $1 >/dev/null) & done; wait
for A in Idle Head_Tilt Arm_Sway Tail_Swish; do echo -n "$A "
  python tools/mesh_gen/s4_motion_wrongtop.py eval $RW/$A/fr $RW/$A/code/fr ${RR:+--ref $RR/$A/fr $RR/$A/code/fr} --ref-excess --json $RW/$A/fr/ac1m.json --png $RW/$A/fr/ac1m.png | cut -c1-400; done
