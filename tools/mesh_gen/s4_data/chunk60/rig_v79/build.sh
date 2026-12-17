#!/bin/bash
# chunk431 rig_v79 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v79/build.sh [out] [work]
# = rig_v78/build.sh 全流程,唯一差異:tails_mass 平塊 HF 注入加 (i7) 限幅 --e-cap 1.3 --hf-clip 95
#   (gain 1.6 搬來的來源塊含單點暗白高反差筆觸 @(y288–304,x160–180) → AC5t_r crack;限幅後注入對 AC5t_r 的代價歸零,AC5p_knn 仍 439)。
D=tools/mesh_gen/s4_data/chunk60
HFA="--split 16 --ow 20 --gain 1.6 --e-cap 1.3 --hf-clip 95" SKA="--split 12" bash $D/audit_431/build_var.sh ${1:-$D/rig_v79/layers_final} ${2:-/tmp/b79}
