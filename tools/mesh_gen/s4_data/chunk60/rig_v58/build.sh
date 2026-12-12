#!/bin/bash
# chunk402 rig_v58 layers:bash rig_v58/build.sh <dense_work(= rig_v58/dense_work.sh 以 rig_v57 all4 W/final 產)> [out=rig_v58/layers_final]
# = rig_v57/layers_final + 六個幀相依顯示件(hair_under 以「密幀」反推延伸的差集;時窗見 cfg_final.json slot_vis,皆落在常規取樣時刻之間)
#   d = Swish 密 f40–43、e = Swish 密 f21–22、f = Swish 密 f10–12、g = Idle 密 f24–26、h = Head_Tilt 密 f52–54、i = Arm_Sway 密 f49–51
set -e; D=tools/mesh_gen/s4_data/chunk60; DW=$1; O=${2:-$D/rig_v58/layers_final}; B=$D/rig_v57/layers_final
rm -rf /tmp/L58acc; cp -r $B /tmp/L58acc
for g in "d Tail_Swish 40,41,42,43" "e Tail_Swish 21,22" "f Tail_Swish 10,11,12" "g Idle 24,25,26" "h Head_Tilt 52,53,54" "i Arm_Sway 49,50,51"; do set -- $g
  python tools/mesh_gen/s4_tail_extend.py $B /tmp/L58e_$1 --slot hair_under --work $DW --src assets/jiuwei_yanlian_char_crop.png --bbox 20,290,150,370 \
    --maxd 100 --k 4 --seam-close 15 --close-excl-self --min-dbg 4 --anims $2 --frames $3 --grow 1
  python tools/mesh_gen/s4_split_ext.py /tmp/L58acc /tmp/L58e_$1 /tmp/L58tmp --slot hair_under --new hair_under3$1; rm -rf /tmp/L58acc; mv /tmp/L58tmp /tmp/L58acc
done
rm -f /tmp/L58acc/*_report.json; rm -rf $O; mv /tmp/L58acc $O
