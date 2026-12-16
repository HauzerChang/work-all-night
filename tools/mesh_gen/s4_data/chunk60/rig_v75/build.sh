#!/bin/bash
# chunk425 rig_v75 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v75/build.sh [out]
# = rig_v74/layers_final + (i2b) boot_right 貼 Γ 殘亮線修補:
#   AC5r(s4_ridge_ghost,v74)boot_right 旗標 tile (288,576)(288,600);in/bc = bake_census v74 quick 四動畫(--opaque 250)。
#   s4_seam_line_fix:H 側 t∈[0,1.5] 沿 Γ 法線抄 t=3 的同件較深 H 像素(只動 front∩α≥250 → setup 不可見);99px。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v75/layers_final}
python tools/mesh_gen/s4_seam_line_fix.py $D/rig_v74/layers_final $O --part boot_right --mask-dir $D/rig_v75/in/bc --tiles 288,576,288,600
