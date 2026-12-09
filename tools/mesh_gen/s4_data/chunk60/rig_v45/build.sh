#!/bin/bash
# chunk383 rig_v45 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v45/build.sh <w44_work(=all4 的 W/<tag>,含 <anim>/{spine,verts_all.json,fr})> <tmp> [out=rig_v45/layers_final] [min_blob=20](環境變數 IN = 輸入 layers,預設 rig_v44/layers_final)
# (h) AC5w 怪補料(曝光 H 色不在本件「環帶」可見色域內、也不像原圖;s4_weird_fill.py ring 模式)重補:
#  曝光怪塊 ≥min_blob → s4_mimic_fill(TELEA,已知 = 本件非怪不透明像素,只改 H → setup 不變)。
#  r1(λ 時空距離版 + patch_fill 7960px)棄:λ 版把「離可見區遠」當怪(大隱藏區內部),判據混淆。
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; T=$2; O=${3:-$D/rig_v45/layers_final}; MB=${4:-20}
IN=${IN:-$D/rig_v44/layers_final}; SRC=assets/jiuwei_yanlian_char_crop.png; mkdir -p $T
python tools/mesh_gen/s4_weird_fill.py $IN $SRC $W --exp-cache $T/expc --mask-dir $T/m --json $T/ac5w_in.json | head -1
SL=$(python -c "import json;r=json.load(open('$T/ac5w_in.json'))['slots'];print(','.join(k for k,v in r.items() if v['weird_max_blob']>=$MB))")
echo "slots: $SL"
python tools/mesh_gen/s4_mimic_fill.py $IN $T/m $O --slots $SL --min-blob $MB
cp $T/ac5w_in.json $O/ac5w_in.json
