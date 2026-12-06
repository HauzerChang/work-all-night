#!/bin/bash
# chunk362 rig_v25 layers + rest_fg:bash tools/mesh_gen/s4_data/chunk60/rig_v25/build.sh [out_dir=rig_v25/layers_final] [rest_out=rig_v25/rest_fg_v25.png]
# 基底 rig_v24/layers_final(需先 rig_v18 → v20 → v21 → v23 → v24 build.sh)+ rig_v15/rest_fg_v15.png。
# (1) sash_train|rest_tails_r x=243 框裁(census --nat 校準後最大剩餘真切;正對照 ΔE 中位 2.6):sash 右側薰衣草布片(x 232–247, y 664–686)落在 rest
#     → s4_rest_to_layer 搬進 sash_train(RGB=原圖,L≥15 排除暗靴),rest 原處 Telea 重補(α 保持,防擺開露雙份)。
# (2) head|sleeve_left y=215 框裁(Head_Tilt slip 7.6):head 層含左肩圓頂(x 230–261, y 186–215)→ 改歸 sleeve_left;
#     head 是頂層、sleeve_left 在下 → 夾在中間件(hair_front_left 395px / choker 186 / hair_main 36)的隱藏底墊會蓋到搬下的肩 → --clear 清 α(r2 無此步 setup 403px 錯)。
# (3) 同法 head 頸下胸口皮膚(choker 帶以下 x 262–281, y 199–216;r3 後殘 x=262 縱切 23px)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v25/layers_final}; RO=${2:-$D/rig_v25/rest_fg_v25.png}; T=$(mktemp -d); rm -rf $O
CL=choker,earrings,hair_main,hair_front_right,hair_front_left,fox_ears
python tools/mesh_gen/s4_rest_to_layer.py --layers $D/rig_v24/layers_final --rest $D/rig_v15/rest_fg_v15.png --out-layers $T/a --out-rest $RO --to sash_train --roi 226,655,250,692 --report $T/a/rest_to_layer_report.json
python tools/mesh_gen/s4_color_reassign.py --layers $T/a --out $T/b --from head --to sleeve_left --roi 226,186,262,219 --rule lab --thr -1 --thr2 -999 --grow 0 --clear $CL
python tools/mesh_gen/s4_color_reassign.py --layers $T/b --out $O --from head --to sleeve_left --roi 262,199,282,217 --rule lab --thr -1 --thr2 -999 --grow 0 --clear $CL
rm -rf $T
