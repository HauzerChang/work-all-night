#!/bin/bash
# chunk360 rig_v23 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v23/build.sh [out_dir=rig_v23/layers_final] [lower_offset_sigma]
# 環境變數 UL_MAXL=L(chunk360 r4):hair_under2 底墊 Telea 源排除亮髮絲(Lab L>值)。
# 環境變數 RIM=N(chunk360 r3):hair_main 距袖 ≤N px 的亮/暖反鋸齒邊改歸袖(RIM_L/RIM_B 門檻)。
# = rig_v22/build.sh,但 gap_absorb 下層(tails_mass)平移拷貝後加平滑偏移場(--lower-offset σ)消亮度階(AC5h line 在 x≈179–181 的新細線)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v23/layers_final}; S=${2:-5}; rm -rf $O
python tools/mesh_gen/s4_color_reassign.py --layers $D/rig_v21/layers_final --out $O --from hair_main --to sleeve_left --roi 160,290,275,510 --rule lab --thr 150 --thr2 -12 --grow 1 >/dev/null
python tools/mesh_gen/s4_color_reassign.py --layers $O --out $O --from hair_main --to sleeve_left --roi 205,186,275,290 --rule lab --thr 255 --thr2 -5 --grow 1 >/dev/null
python tools/mesh_gen/s4_gap_absorb.py --layers $O --out $O --to sleeve_left --roi 160,186,275,530 --k 9 --inpaint-lower tails_mass --lower-shift -14 --no-dark --lower-offset $S $GA_EXTRA
[ "${RIM:-0}" != 0 ] && python tools/mesh_gen/s4_color_reassign.py --layers $O --out $O --from hair_main --to sleeve_left --roi 150,180,280,530 --rule lab --thr ${RIM_L:-120} --thr2 ${RIM_B:--12} --grow 0 --rim $RIM
python tools/mesh_gen/s4_underlay.py --layers $O --out $O --from hair_main --cover sleeve_left --roi 174,186,275,510 --name hair_under2 --old $D/rig_v21/layers_final --fill-all --solid 14 --feather 8 ${UL_MAXL:+--src-maxL $UL_MAXL} >/dev/null
