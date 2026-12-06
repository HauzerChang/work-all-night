#!/bin/bash
# chunk367 rig_v30 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v30/build.sh [out=rig_v30/layers_final] [setup_slots=<v29 final 任一動畫 fr/slots>]
# 基底 rig_v25/layers_final。hfl(與其下 choker)在 head 完全遮蓋處(x263–269,y195–199)的暗髮隱藏底墊,頭傾時被帶上左肩成暗楔(AC12n 正對照 12)
# → 抄 setup 時 sleeve_left(肩)同位置 RGB(--mode below --skip choker,…),α 不變(底墊兼縫背襯;清 α 會在 HT f05 (271,196) 開 3px 洞,r2/r4/r5 已棄)。
# mask = rig_v30/q_hfl_v29.png(v29 四動畫 AC12n hfl 旗標反推 setup 位置聯集,s4_dark_carry --q-out);改切邊/綁定後需重產。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v30/layers_final}; SS=${2:-/tmp/w29/final/Head_Tilt/fr/slots}; rm -rf $O
ORDER=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$SS/../../spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_pad_recolor.py --layers $D/rig_v25/layers_final --out-layers $O --setup-slots $SS --order $ORDER --front hair_front_left --mask $D/rig_v30/q_hfl_v29.png --dilate 3 --mode below --skip choker,hair_main,earrings --ymax 256 --cmax 256 --report $O/pad_recolor_hfl_report.json
python tools/mesh_gen/s4_pad_recolor.py --layers $O --out-layers $O --setup-slots $SS --order $ORDER --front choker --mask $D/rig_v30/q_hfl_v29.png --dilate 3 --mode below --ymax 256 --cmax 256 --report $O/pad_recolor_choker_report.json
