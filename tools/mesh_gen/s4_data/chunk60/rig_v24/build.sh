#!/bin/bash
# chunk361 rig_v24 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v24/build.sh [out_dir=rig_v24/layers_final]
# 基底 rig_v23/layers_final(需先 rig_v18 → v20 → v21 → v23 build.sh)。
# hand_left 框裁右緣 x≈176 直切(AC11c hand_left|tails_mass,Arm_Sway slip 43):手背右側 / 指縫的藍灰底(=tails 紋理)
# 依 Lab b*<−2 且 a*<14(rule cool;膚/紅褐輪廓 b* 正)改歸 tails_mass(RGB=原圖);grow 1 吃反鋸齒;ROI(y≥486,避開袖口:r3 用 y≥476 時袖口下手底被搬走 → AC12d sleeve_left co-move 排除失效 1→38)內剩餘 <40px 孤立塊一併改歸(--islands)。tails 舊隱藏補圖貼搬入像素 4px 環 Telea 重補(--to-blend;r2 無此步 AC5h line 0.0039 ❌:原圖暗底 vs 淡補圖接縫)。r1 用 rule ref + 窄 ROI 160–178 → ROI 左緣成新直切、紅褐輪廓搬進 tails → 棄。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v24/layers_final}; rm -rf $O
python tools/mesh_gen/s4_color_reassign.py --layers $D/rig_v23/layers_final --out $O --from hand_left --to tails_mass --roi ${HL_ROI:-130,486,200,570} --rule cool --thr 14 --thr2 ${HL_B:--2} --grow ${HL_GROW:-1} --islands ${HL_ISL:-40} --to-blend ${HL_BLEND:-4} $HL_EXTRA
