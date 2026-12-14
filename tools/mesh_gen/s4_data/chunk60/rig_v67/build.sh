#!/bin/bash
# chunk412 rig_v67 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v67/build.sh [out] [Q=/tmp/q]
# = rig_v66/layers_final + (i6) census foreign「緣帶」塊改色不改 α(s4_island_recolor.py --mask-npz,幾何中位 = 曝光幀底下件合成):
#   leg_left 緣條 [187,483,8,55](65px)、boot_left 緣點 [238,631,8,68](30px)。
#   skirt/tails_mass[221,453]/leg_right 同批 tag,但有樣本比 <0.5 → 自動 SKIP(tails 放寬 0.4 = r3 → AC5t_r 升,不採)。
set -e; Q=${Q:-/tmp/q}; D=tools/mesh_gen/s4_data/chunk60; L=$D/rig_v66/layers_final; O=${1:-$D/rig_v67/layers_final}; T=tools/mesh_gen/s4_island_recolor.py
Q=$Q RIGD=$D/rig_v66 bash $D/rig_v66/quick_ac5t.sh $L b66 >/dev/null
python tools/mesh_gen/s4_bake_census.py $L $Q/b66/Idle,$Q/b66/Head_Tilt,$Q/b66/Arm_Sway,$Q/b66/Tail_Swish --opaque 250 --mask-dir $Q/cen66 --cache $Q/cc66b >/dev/null
SET="leg_left:187,483,8,55:4 skirt:235,360,18,17:7 tails_mass:221,453,11,20:7 boot_left:238,631,8,68:3 leg_right:255,495,12,13:7"
p=$L; i=0; for s in $SET; do IFS=: read P B G <<< "$s"; i=$((i+1)); python $T tag $p $Q/T$i --part $P --bbox $B --mask-npz $Q/cen66/$P.npz --gstep $G >/dev/null; p=$Q/T$i; done
Q=$Q RIGD=$D/rig_v66 bash $D/rig_v66/quick_ac5t.sh $p tagA >/dev/null
p=$L; i=0; for s in $SET; do IFS=: read P B G <<< "$s"; i=$((i+1)); python $T apply $p $Q/tagA $Q/R$i --agg gmed --base-q $Q/b66 --part $P --bbox $B --mask-npz $Q/cen66/$P.npz --gstep $G >/dev/null; p=$Q/R$i; done
rm -rf $O; cp -r $p $O
