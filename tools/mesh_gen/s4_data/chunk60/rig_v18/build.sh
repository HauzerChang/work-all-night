#!/bin/bash
# chunk355 rig_v18 layers_final 重現:bash tools/mesh_gen/s4_data/chunk60/rig_v18/build.sh <rig_v18 r3(或 final)Arm_Sway 的 fr/slots 目錄(含 setup_*.png)> <spine jiuwei.json>
# 只改 07_sleeve_left.png:keep_swish_seam 內、setup 時被 hair_main 蓋住的暗縫底墊 → 混到亮度≈85(袖自身亮布中位數)
set -e; D=tools/mesh_gen/s4_data/chunk60; ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$2'))['slots']))")
python tools/mesh_gen/s4_pad_recolor.py --layers $D/rig_v15/layers_final --out-layers $D/rig_v18/layers_final --setup-slots $1 --order $ORD \
  --front sleeve_left --mask $D/rig_v14/keep_swish_seam.png --mode front --target-y 85 --report $D/rig_v18/layers_final/pad_recolor_report.json
