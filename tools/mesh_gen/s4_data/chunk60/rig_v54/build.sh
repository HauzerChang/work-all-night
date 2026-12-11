#!/bin/bash
# chunk397 rig_v54 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v54/build.sh <w53_work(=rig_v53 all4 的 W/final,含四動畫 fr)> [out=rig_v54/layers_final]
# = rig_v53/layers_final + (a) 袖|裙|腿動態口袋靜止底墊 pocket_under(s4_pocket_underlay.py:setup 透明但原圖有內容(L≥13)的口袋 R
#   + 四動畫任一幀透明且距 R ≤30 的擴張帶;R 原圖色、其餘只由 R TELEA 外推;cfg underlay 綁 hip、插在 tails_mass 之下 = 最底層)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; O=${2:-$D/rig_v54/layers_final}
python tools/mesh_gen/s4_pocket_underlay.py $D/rig_v53/layers_final $O --src assets/jiuwei_yanlian_char_crop.png --setup $W/Idle/fr/f00.png \
  --frames $W/Idle/fr,$W/Head_Tilt/fr,$W/Arm_Sway/fr,$W/Tail_Swish/fr --bbox ${BBOX:-185,400,260,500} --dist ${DIST:-30} --mask-out $D/rig_v54/pocket_mask.png
