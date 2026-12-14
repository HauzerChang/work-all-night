#!/bin/bash
# chunk413 rig_v68 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v68/build.sh [out]
# = rig_v67/layers_final + (i7) hair_main 底緣 3 個碎屑孤島(#4/#5/#6,25px,canvas (40–63,320–330))改歸屬到 tails_mass
#   (s4_island_reassign:tails 該處 α==255 全墊 → setup 合成逐位元同;動畫中島跟 tails 走,不再懸浮在背景口袋上)。
#   r2 改色 / r5 外緣暈邊去污 都改到 setup 可見像素 → AC1b/AC1bo/AC1f 回歸,不採(見 log/s4-2026-12-14-413.md)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v68/layers_final}
python tools/mesh_gen/s4_island_reassign.py $D/rig_v67/layers_final $O --src hair_main --dst tails_mass --ids 4,5,6
