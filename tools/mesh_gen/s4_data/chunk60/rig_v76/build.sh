#!/bin/bash
# chunk427 rig_v76 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v76/build.sh [out]
# = rig_v75/layers_final + (i2d) leg_left AC5h 形狀幽靈修補:
#   in/bc/leg_left.npz = bake_census v75 quick 四動畫(--opaque 250)。E∩par(曝光 H 剪影貼內部 Γ ≤6px 且 |cos|>.95)8px 內、
#   front ∩ dilate(α,8) 新增 α=255、RGB = TELEA 本件色(只動 front → setup 合成 0px)。192px。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v76/layers_final}
python tools/mesh_gen/s4_shape_ghost_fix.py $D/rig_v75/layers_final $O --mask-dir $D/rig_v76/in/bc --parts leg_left --k 8 --near 8
