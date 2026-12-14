#!/bin/bash
# chunk415 rig_v69 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v69/build.sh [out]
# = rig_v68/layers_final + (i8) hair_main 孤島 #4(v68 標號;9px,canvas ~(235,379),髮梢斷出的暗細段)改歸屬到 skirt
#   (skirt 該處 α==255 全墊 → setup 合成逐位元同;動畫中暗段不再拖過淺色髮面)。#2(5px @273,196 → choker)中性(speck ΔE 3.9→3.9)不採。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v69/layers_final}
python tools/mesh_gen/s4_island_reassign.py $D/rig_v68/layers_final $O --src hair_main --dst skirt --ids 4
