#!/bin/bash
# chunk398 rig_v55 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v55/build.sh <w54_work(=rig_v54 all4 的 W/final,含四動畫 fr + verts_all.json + PER_SLOT slots)> [out=rig_v55/layers_final]
# = rig_v54/layers_final + (a2) tails_mass 擺開自身右緣露底 → 反推隱藏延伸(s4_tail_extend.py:各幀透明 & 原圖 L≥13 像素經 tails 頂點 K12 仿射
#   反推回圖層座標;只收 setup 被上層件蓋住處 → setup 不變;色 = tails 本件 TELEA)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; O=${2:-$D/rig_v55/layers_final}
python tools/mesh_gen/s4_tail_extend.py $D/rig_v54/layers_final $O --slot tails_mass --work $W --src assets/jiuwei_yanlian_char_crop.png \
  --bbox ${BBOX:-170,370,250,570} --maxd ${MAXD:-50} --mask-out $D/rig_v55/extend_mask.png
