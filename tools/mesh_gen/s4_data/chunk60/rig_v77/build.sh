#!/bin/bash
# chunk428 rig_v77 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v77/build.sh [out]
# = rig_v76/layers_final + (i2d2) AC5h 旗標細縫的線稿重歸屬(s4_crack_reown_fix.py):
#   r1:hair_front_left/right、skirt —— close(α,2)\α ∩ dilate(E∩par,6) ∩ setup α≥250 的 V/H 細縫:
#       最近前件 q 取 α=255、RGB=畫到 q 為止的合成色(線稿跟前件走);本件 α=255、RGB=TELEA 本件色 → setup 合成 0px。
#       in/bc = bake_census v76 quick 四動畫。
#   r2:hair_front_right 再以 close r=4(in/bc_r2 = r1 後 quick 的遮罩)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v77/layers_final}; TMP=$(mktemp -d)
python tools/mesh_gen/s4_crack_reown_fix.py $D/rig_v76/layers_final $TMP/r1 --mask-dir $D/rig_v77/in/bc --parts hair_front_left,hair_front_right,skirt --r 2
python tools/mesh_gen/s4_crack_reown_fix.py $TMP/r1 $O --mask-dir $D/rig_v77/in/bc_r2 --parts hair_front_right --r 4
mv $O/crack_reown_fix.json $O/crack_reown_fix_r2.json; cp $TMP/r1/crack_reown_fix.json $O/crack_reown_fix_r1.json; rm -rf $TMP
