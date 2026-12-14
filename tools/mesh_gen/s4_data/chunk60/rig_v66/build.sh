#!/bin/bash
# chunk411 rig_v66 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v66/build.sh [out] [Q=/tmp/q]
# = rig_v65/layers_final + 異件孤島「改色不改 α」(s4_island_recolor.py,Weiszfeld 幾何中位 = 四動畫曝光幀底下件合成色):
#   leg_left 灰藍島 [191,455,15,32] 209px、hair_front_left 島 [262,193,10,6] 35px;belt 島 [257,339,5,23] 無樣本(曝光時底下件不墊)→ 自動 SKIP。
#   α 逐位元不變 → 動畫破洞 0、setup 合成 0px(島 setup 全被前件 α≥250 蓋)。
set -e; Q=${Q:-/tmp/q}; D=tools/mesh_gen/s4_data/chunk60; L=$D/rig_v65/layers_final; O=${1:-$D/rig_v66/layers_final}; T=tools/mesh_gen/s4_island_recolor.py
Q=$Q RIGD=$D/rig_v65 bash $D/rig_v65/quick_ac5t.sh $L b65 >/dev/null
python $T tag $L $Q/T1 --part leg_left --bbox 191,455,15,32; python $T tag $Q/T1 $Q/T2 --part belt --bbox 257,339,5,23; python $T tag $Q/T2 $Q/T3 --part hair_front_left --bbox 262,193,10,6
Q=$Q RIGD=$D/rig_v65 bash $D/rig_v65/quick_ac5t.sh $Q/T3 tag3 >/dev/null
python $T apply $L $Q/tag3 $Q/R3a --agg gmed --base-q $Q/b65 --part leg_left --bbox 191,455,15,32
python $T apply $Q/R3a $Q/tag3 $Q/R3b --agg gmed --base-q $Q/b65 --part belt --bbox 257,339,5,23
rm -rf $O; python $T apply $Q/R3b $Q/tag3 $O --agg gmed --base-q $Q/b65 --part hair_front_left --bbox 262,193,10,6
