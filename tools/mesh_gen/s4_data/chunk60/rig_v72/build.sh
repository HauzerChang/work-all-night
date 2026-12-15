#!/bin/bash
# chunk421 rig_v72 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v72/build.sh [out]
# = rig_v71/layers_final + (i2) boot_right 內「boot_left 輪廓亮邊幽靈」重紋理:
#   in/mask_boot_right.png = s4_orient_ghost(AC5g,aerode 0 版)在 v71 boot_right 的 11 個旗標 tile ∩ 曝光 ∩ baked(1020px);
#   s4_hf_inject --full --ew 40(整塊搬本件 V 同色塊 + 均色平移,含低頻;HF-only 注入無效);
#   s4_hidden_merge hidden = setup 前件 α≥250(in/hid_boot_right.npz = bake_census front)→ setup 渲染不變。
#   in/expc/boot_right.npz = bake_census(v71 quick 四動畫)front/cnt。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v72/layers_final}; T=$(mktemp -d)
python tools/mesh_gen/s4_hf_inject.py $D/rig_v71/layers_final boot_right $D/rig_v72/in/mask_boot_right.png $T/boot.png --exp-cache $D/rig_v72/in/expc --grow 2 --ew 40 --full >/dev/null
python tools/mesh_gen/s4_hidden_merge.py $D/rig_v71/layers_final $D/rig_v72/in/hid_boot_right.npz $T/boot.png $O --slot boot_right
