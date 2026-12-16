#!/bin/bash
# chunk422 rig_v73 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v73/build.sh [out]
# = rig_v72/layers_final + (i2c) tails_mass 補料/烤入毛流方向修正:
#   in/mask_tails.png = s4_orient_ghost(AC5g aerode3)v72 tails_mass 44 旗標 tile ∩ front ∩ exposed(5362px;in/bc = bake_census v72 quick 四動畫 front/exposed);
#   s4_hf_reorient:LP σ2.5 保留,HF 沿本件 V 期望毛流 LIC(L10)+ 能量 erefine2(gmax6)+ 振幅上限 aclip1.3 / 變暗 aneg0.6 / LP 守門 lp-guard45 lp-coh0.3(LP 自身方向與期望場衝突處不動,否則 AC5o 相干崩);
#   s4_hidden_merge hidden = front(setup 前件 α≥250)→ setup 渲染不變。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v73/layers_final}; T=$(mktemp -d)
python tools/mesh_gen/s4_hf_reorient.py $D/rig_v72/layers_final tails_mass $D/rig_v73/in/mask_tails.png $T/tails.png --mask-dir $D/rig_v73/in/bc --L 10 --gmax 6 --erefine 2 --aclip 1.3 --aneg 0.6 --lp-guard 45 --lp-coh 0.3 >/dev/null
python tools/mesh_gen/s4_hidden_merge.py $D/rig_v72/layers_final $D/rig_v73/in/hid_tails.npz $T/tails.png $O --slot tails_mass
