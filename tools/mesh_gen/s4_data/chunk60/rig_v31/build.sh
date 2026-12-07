#!/bin/bash
# chunk368 rig_v31 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v31/build.sh [out=rig_v31/layers_final] [setup_slots=<v30 final 任一動畫 fr/slots>] [extra speck_fill args]
# 基底 rig_v30/layers_final。chunk359 lab 改歸留下:hair_main 偏藍紫小碎塊坐在左臂上 + sleeve_left 對應 α=0 針孔(setup 對齊看不出,手臂擺動成藍/白斑;AC12s 正對照)。
# → s4_speck_fill.py:(1) hair_main 小島(<60px、與袖 close7 重疊 ≥50%)搬進 sleeve_left(原圖色);(2) 袖封閉針孔中 setup 被上層蓋住者 Telea 補;setup 可見的袖褶透空不動。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v31/layers_final}; SS=${2:-/tmp/w30/final/Arm_Sway/fr/slots}; shift 2 || true
ORDER=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$SS/../../spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_speck_fill.py --layers $D/rig_v30/layers_final --out $O --setup-slots $SS --order $ORDER --slot sleeve_left --owner hair_main --foot-holes 120 --report $O.speck_report.json "$@"
mv $O.speck_report.json $O/speck_fill_report.json
