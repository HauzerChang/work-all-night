#!/bin/bash
# chunk381 rig_v43 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v43/build.sh <w42_work(=rig_v42 all4 的 W/final)> <spine-webgl.js> <tmp> [out=rig_v43/layers_final]
# 兩段擬態補料重補(AC5x,s4_exposure_census → s4_mimic_fill;只改 H 區 → setup 逐位元同):
#  s1 = v42 普查(無 sheer 豁免)曝光擬態塊 ≥40px:boot_right / leg_right / tails_mass
#  s2 = s1 重建渲染後再普查(sheer=sleeve_left 豁免)≥20px:tails_mass / boot_right / boot_left / hair_front_right
#       (hair_main / hair_front_left / choker 頸部擬態不補:r2 補了退 AC12n 頸肩暗 → 頸部「擬態」是保護色)
set -e; D=tools/mesh_gen/s4_data/chunk60; W42=$1; RT=$2; T=$3; O=${4:-$D/rig_v43/layers_final}; SRC=assets/jiuwei_yanlian_char_crop.png
mkdir -p $T
python tools/mesh_gen/s4_exposure_census.py $D/rig_v42/layers_final $SRC $W42 --sheer '' --mask-dir $T/m1 >/dev/null
python tools/mesh_gen/s4_mimic_fill.py $D/rig_v42/layers_final $T/m1 $T/L1 --slots boot_right,leg_right,tails_mass --min-blob 40
python -c "import json;c=json.load(open('$D/rig_v42/cfg_final.json'));c['layers']='$T/L1';json.dump(c,open('$T/cfg1.json','w'))"
python tools/mesh_gen/s4_rig_build_v2.py --cfg $T/cfg1.json --out $T/spine1 >/dev/null
for AN in "Idle 12" "Head_Tilt 24" "Arm_Sway 24" "Tail_Swish 24"; do set -- $AN; W=$T/w1/$1
  (mkdir -p $W && rm -rf $W/spine && cp -r $T/spine1 $W/spine && PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $W/spine $W/fr $RT $2 $1 >/dev/null
   ALL=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/spine/jiuwei.json'))['slots']))")
   node tools/mesh_gen/s4_rig_vertex_dump.js $W/spine $W/verts_all.json $RT $ALL $2 $1 >/dev/null) & done; wait
python tools/mesh_gen/s4_exposure_census.py $T/L1 $SRC $T/w1 --mask-dir $T/m2 >/dev/null
python tools/mesh_gen/s4_mimic_fill.py $T/L1 $T/m2 $O --slots tails_mass,boot_right,boot_left,hair_front_right --min-blob 20
