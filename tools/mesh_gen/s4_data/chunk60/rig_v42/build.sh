#!/bin/bash
# chunk380 rig_v42 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v42/build.sh <w41_idle_fr> [out=rig_v42/layers_final]
#   <w41_idle_fr> = rig_v41 cfg_final 的 PER_SLOT Idle 渲染 fr 目錄(slots/setup_*.png、../spine/jiuwei.json)
# boot_right/boot_left 隱藏區(setup 非最上層)max(RGB)<10 連通塊 ≥100px → TELEA 以件自身像素重補(V 區逐位元不變)
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${2:-$D/rig_v42/layers_final}
python tools/mesh_gen/s4_hidden_flat_fix.py $D/rig_v41/layers_final $1 $O --slots boot_right,boot_left --min-area 100
