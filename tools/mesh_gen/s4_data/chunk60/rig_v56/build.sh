#!/bin/bash
# chunk399 rig_v56 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v56/build.sh <w55_work(=rig_v55 all4 W/final)> <w56b_work(= E 版 all4 W/final,修剪用)> [out=rig_v56/layers_final]
# = rig_v55/layers_final + (d) Swish f17–f23 髮|尾楔尖:hair_under(綁 hair_main、在 tails_mass 下)反推延伸 E,再外漏反推修剪。
#   step1 s4_tail_extend.py:缺口只收 close15(渲染 α)內 & 距 setup 透明 ≥14(= AC3p 非口袋深楔)& setup 被上層蓋;畫布 pad R80/B110;色 = hair_under TELEA
#   step2 s4_underlay_trim.py:E 版渲染(w56b)的 AC14u 新外漏(不在 v55 同幀外漏)反推回圖層刪除(只刪延伸像素)
#   step1 單獨產出 /tmp/L56b 後需先跑 all4 得 w56b:BBOX 預設 62,300,150,365
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; WB=$2; O=${3:-$D/rig_v56/layers_final}
python tools/mesh_gen/s4_tail_extend.py $D/rig_v55/layers_final /tmp/L56b --slot hair_under --work $W --src assets/jiuwei_yanlian_char_crop.png \
  --bbox ${BBOX:-62,300,150,365} --maxd 100 --k 4 --pad 0,0,80,110 --seam-close 15 --close-excl-self --min-dbg 14 --anims Tail_Swish --grow 1 --mask-out $D/rig_v56/extend_mask.png
[ -z "$WB" ] && { echo "step1 done → /tmp/L56b(跑 all4 得 W56b 後再帶第二參數)"; exit 0; }
python tools/mesh_gen/s4_underlay_trim.py /tmp/L56b $O --slot hair_under --base $D/rig_v55/layers_final --work $WB --ref $W --mask-out $D/rig_v56/trim_mask.png
