#!/bin/bash
# chunk378 rig_v40 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v40/build.sh <w38_setup_fr> <spine-webgl.js> [out=rig_v40/layers_final]
#   <w38_setup_fr> = rig_v38 cfg_final 的 PER_SLOT 渲染 fr 目錄(含 setup.png)
# (1) = rig_v39 的 setup 件間縫補實(k5,upper 測地,原圖色),但 sleeve_left 的補縫色改 TELEA 自身像素(--own-for;v39 sleeve 縫取原圖暗溝色 → Arm f16–20 被袖帶到亮處 AC12d 58)
# (2) 寬口袋(k21)只補「原圖 Lab-L 中位數 ≥13」的元件、整塊補滿(--whole)、不碰與 sleeve_left 相接的動態口袋(--avoid/--skip sleeve_left)
set -e; D=tools/mesh_gen/s4_data/chunk60; F=$1; RT=$2; O=${3:-$D/rig_v40/layers_final}; T=$(mktemp -d)
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$F/../spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_setup_gap_fill.py $D/rig_v38/layers_final $T/La --setup $F/setup.png --order $ORD --assign upper --geo --color src --k 5 --dil 4 --own-for sleeve_left
python -c "import json;c=json.load(open('$D/rig_v39/cfg_final.json'));c['layers']='$T/La';json.dump(c,open('$T/cfg.json','w'))"
python tools/mesh_gen/s4_rig_build_v2.py --cfg $T/cfg.json --out $T/spine >/dev/null; PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $T/spine $T/fr $RT 1 Idle >/dev/null
python tools/mesh_gen/s4_setup_gap_fill.py $T/La $O --setup $T/fr/setup.png --order $ORD --assign upper --geo --color src --k 21 --dil 10 --src-lmin 13 --whole --skip sleeve_left --avoid sleeve_left --mask-out ${O%/}_pocketmask.png
