#!/bin/bash
# chunk408 rig_v64 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v64/build.sh [out] [Q=/tmp/q]
# = rig_v63/layers_final + 「烤進 tails 緣帶的遮擋物髮絲」HF 重注入(只 setup 被蓋像素;setup 合成逐位元同)
# 1) quick_ac5t.sh 對 v63 四動畫產 exp.npz + ac5t_r.json(~1 分)
# 2) s4_flagfill_mask.py ... 0.25 bake:補料佔比 <0.25 的 flag tile(= 幾乎全是原圖)→ 其中 = 原圖 ∩ hidden ∩ 曝光 像素(1283px)
# 3) s4_hf_inject --grow 0 --split 16 --radius 140 --ew 40 --ef-hi 1.2(保 LP 色,同件 V 搬 HF → 原圖髮絲細線被換成毛紋)
# 4) s4_hidden_merge --opaque 250(只收 setup 被蓋像素:522 收、718 setup 可見拒收)
set -e; Q=${Q:-/tmp/q}; D=tools/mesh_gen/s4_data/chunk60; L=$D/rig_v63/layers_final; O=${1:-$D/rig_v64/layers_final}
Q=$Q RIGD=$D/rig_v63 bash $D/rig_v63/quick_ac5t.sh $L v63
EX=$(ls $Q/v63/*/fr/exp.npz | paste -sd,); RJ=$(ls $Q/v63/*/ac5t_r.json | paste -sd,); mkdir -p $Q/b64/expc
python tools/mesh_gen/s4_flagfill_mask.py $L $EX $RJ $Q/b64/mask.png 0.25 bake
python - <<PY
import numpy as np
ex=None
for f in '$EX'.split(','):
  d=np.load(f); ex=d['exposed'] if ex is None else ex|d['exposed']; h=d['hidden']
np.savez_compressed('$Q/b64/expc/tails_mass.npz',front=h,cnt=ex.astype(np.int32)); np.savez_compressed('$Q/b64/hid.npz',hidden=h,exposed=ex)
PY
python tools/mesh_gen/s4_hf_inject.py $L tails_mass $Q/b64/mask.png $Q/b64/tails.png --exp-cache $Q/b64/expc --grow 0 --split 16 --radius 140 --ew 40 --ef-hi 1.2 >/dev/null
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$Q/v63/Idle/spine/jiuwei.json'))['slots']))")
rm -rf $O; python tools/mesh_gen/s4_hidden_merge.py $L $Q/b64/hid.npz $Q/b64/tails.png $O --slot tails_mass --opaque 250 --setup-slots $Q/v63/Idle/fr/slots --order $ORD
