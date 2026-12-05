#!/bin/bash
# chunk357 rig_v20 layers 重現:bash tools/mesh_gen/s4_data/chunk60/rig_v20/build.sh [out=layers_final] [stage=5]
# 基底 rig_v18/layers_final;三步框裁誤歸屬改歸(s4_color_reassign.py):
#  r1 hair_main→tails_mass 粉色尾尖(y=328 橫切)  r2 hair_main→sleeve_left 袖右半(x=174 縱切,GrabCut far40,只到袖口上 y<440)
#  r3/r5 tails_mass→sash_train 布角(x=129 縱切,HSV S>70);r5 = r3 + --inpaint 5(尾巴底墊補毛,防擺開成洞)
#  (r4 夾縫 gap --copy 試驗:n_fail 不變、AC12d hand_left 18→24 → 棄)
set -e; D=tools/mesh_gen/s4_data/chunk60; O=$D/rig_v20/${1:-layers_final}; ST=${2:-5}; rm -rf $O
python tools/mesh_gen/s4_color_reassign.py --layers $D/rig_v18/layers_final --out $O --from hair_main --to tails_mass --roi 10,260,70,330
[ $ST -ge 2 ] && python tools/mesh_gen/s4_color_reassign.py --layers $O --out $O --from hair_main --to sleeve_left --roi 170,330,235,440 --rule grabcut --far 40 --grow 0
[ $ST -eq 3 ] && python tools/mesh_gen/s4_color_reassign.py --layers $O --out $O --from tails_mass --to sash_train --roi 95,630,129,800 --rule sat --thr 70 --grow 1
[ $ST -ge 5 ] && python tools/mesh_gen/s4_color_reassign.py --layers $O --out $O --from tails_mass --to sash_train --roi 95,630,129,800 --rule sat --thr 70 --grow 1 --inpaint 5
true
