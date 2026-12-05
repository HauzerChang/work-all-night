#!/bin/bash
# chunk359 rig_v22 layers 重現:bash tools/mesh_gen/s4_data/chunk60/rig_v22/build.sh [out_dir=rig_v22/layers_final]
# 基底 rig_v21/layers_final(需先 rig_v18 → rig_v20 → rig_v21 build.sh)。
# hair_main 內整條左臂(肩/紅臂環/上臂半透明袖)改歸 sleeve_left(Lab 規則:亮 or 暖 = 臂;藍紫髮、近黑中性留);
# 袖↔舊袖之間 setup 露出 tails_mass 的縱縫吸收進袖(tails 該處以 x−14 平移自身毛紋重補;近黑中性不吸);
# hair_main 被搬走處(setup 被袖蓋)建底墊 hair_under2(插 sleeve_left 之下、綁 hair_main;距髮 ≤14px 實 + 8px 淡出)。
# 骨權重:cfg_final sleeve_left anchor2 —— arm_l 點集(搬入像素,s70)、chest 點集(x≥256 肩頸交界,s30)、原 hand_l 腕線最後。
# 點集重產:anchor_pts_final.json = 搬入像素 4px 格點(arm)、袖 x≥256 像素隔行(chest)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v22/layers_final}; rm -rf $O
python tools/mesh_gen/s4_color_reassign.py --layers $D/rig_v21/layers_final --out $O --from hair_main --to sleeve_left --roi 160,290,275,510 --rule lab --thr 150 --thr2 -12 --grow 1
python tools/mesh_gen/s4_color_reassign.py --layers $O --out $O --from hair_main --to sleeve_left --roi 205,186,275,290 --rule lab --thr 255 --thr2 -5 --grow 1
python tools/mesh_gen/s4_gap_absorb.py --layers $O --out $O --to sleeve_left --roi 160,186,275,530 --k 9 --inpaint-lower tails_mass --lower-shift -14 --no-dark
python tools/mesh_gen/s4_underlay.py --layers $O --out $O --from hair_main --cover sleeve_left --roi 174,186,275,510 --name hair_under2 --old $D/rig_v21/layers_final --fill-all --solid 14 --feather 8
