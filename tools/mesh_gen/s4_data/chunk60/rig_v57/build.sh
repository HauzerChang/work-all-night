#!/bin/bash
# chunk400 rig_v57 layers:bash rig_v57/build.sh <w56_work(= rig_v56 all4 W/final)> <probe_work(= 三件全顯示 Swish 渲染 W,含 Tail_Swish/{fr,verts_all.json,spine})> [out=rig_v57/layers_final]
# = rig_v56/layers_final + 三個幀相依顯示件 hair_under3a/b/c(hair_under 反推延伸,分組:a=f05、b=f13(seam-close 25)、c=f17–f20)
#   step1 s4_tail_extend.py --frames(分組)→ s4_split_ext.py 拆成獨立 part(只含比 hair_under 多出的像素)
#   step2 c 以全顯示渲染做 s4_underlay_trim.py --base-empty --frames 17,18,19,20 修剪外漏
#   顯示時窗在 cfg_final.json slot_vis(setup 隱藏;Tail_Swish key 提早 0.01s;a 關 0.47 = 密取樣 r4 修正)
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; PW=$2; O=${3:-$D/rig_v57/layers_final}; B=$D/rig_v56/layers_final
rm -rf /tmp/L57acc; cp -r $B /tmp/L57acc
for g in "a 5 15" "b 13 25" "c 17,18,19,20 15"; do set -- $g
  python tools/mesh_gen/s4_tail_extend.py $B /tmp/L57e_$1 --slot hair_under --work $W --src assets/jiuwei_yanlian_char_crop.png --bbox 20,290,150,370 \
    --maxd 100 --k 4 --seam-close $3 --close-excl-self --min-dbg 4 --anims Tail_Swish --frames $2 --grow 1
  python tools/mesh_gen/s4_split_ext.py /tmp/L57acc /tmp/L57e_$1 /tmp/L57tmp --slot hair_under --new hair_under3$1; rm -rf /tmp/L57acc; mv /tmp/L57tmp /tmp/L57acc
done
[ -z "$PW" ] && { rm -rf $O; mv /tmp/L57acc $O; echo "step1 only(未修剪)→ $O"; exit 0; }
python tools/mesh_gen/s4_underlay_trim.py /tmp/L57acc $O --slot hair_under3c --base /tmp/L57acc --base-empty --work $PW --ref $W --anims Tail_Swish --frames 17,18,19,20
rm -f $O/*_report.json
