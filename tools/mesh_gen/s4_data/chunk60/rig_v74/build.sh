#!/bin/bash
# chunk423 rig_v74 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v74/build.sh [out]
# = rig_v73/layers_final + (i2e) tails_mass LP 尺度毛流方向修正:
#   in/mask_tails.png = s4_orient_ghost(AC5g aerode3)v73 tails_mass 27 旗標 tile ∩ front ∩ exposed(3264px;in/bc = bake_census v73 quick 四動畫);
#   s4_hf_reorient:LP σ2.5 也沿本件 V 期望毛流 LIC(--lp-L 16,只平滑不搬)+ HF LIC(L10, erefine2, gmax6, aclip1.3, aneg0.6),
#   不用 lp-guard(LP 已順向);改用 --coh-guard 0.417(= AC5o tails 門檻;修後新掉到門檻下的 12px tile 撤回,pad 0,iters 5);
#   s4_hidden_merge hidden = setup 前件 α≥250 → setup 渲染不變。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v74/layers_final}; T=$(mktemp -d)
python tools/mesh_gen/s4_hf_reorient.py $D/rig_v73/layers_final tails_mass $D/rig_v74/in/mask_tails.png $T/tails.png --mask-dir $D/rig_v74/in/bc --L 10 --gmax 6 --erefine 2 --aclip 1.3 --aneg 0.6 --lp-L 16 --coh-guard 0.417 --cg-pad 0 --cg-iters 5 >/dev/null
python tools/mesh_gen/s4_hidden_merge.py $D/rig_v73/layers_final $D/rig_v74/in/hid_tails.npz $T/tails.png $O --slot tails_mass
