#!/bin/bash
# chunk428 rig_v77 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v77/build.sh [out]
# = rig_v76/layers_final + (i2d2) AC5h 旗標細縫的線稿重歸屬(s4_crack_reown_fix.py):
#   hair_front_left/right、skirt —— close(α,2)\α ∩ dilate(E∩par,6) ∩ setup α≥250 的 V/H 細縫:
#   最近前件 q 取 α=255、RGB=畫到 q 為止的合成色(線稿跟前件走);本件 α=255、RGB=TELEA 本件色;
#   (棄用 --clean-behind:r5 全閘 AC5w 未改善且多出 AC12g 5px(earrings/hfr 碎塊);見 audit_428/gate_r5_cleanbehind.log)
#   in/bc = bake_census v76 quick 四動畫。
#   (棄用:hfr close r=4 —— 那是髮束間露 earrings 的合法空隙,會把 114px 耳環色歸給 head;in/bc_r2 留作紀錄)
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v77/layers_final}
python tools/mesh_gen/s4_crack_reown_fix.py $D/rig_v76/layers_final $O --mask-dir $D/rig_v77/in/bc --parts hair_front_left,hair_front_right,skirt --r 2
