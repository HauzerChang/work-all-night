#!/bin/bash
# chunk407 rig_v63 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v63/build.sh [Q=/tmp/q62]
# = rig_v62/layers_final + (h2) AC5t_r flag tile 內補料像素 HF 重注入(只 H;setup 逐位元同)
# 1) quick_ac5t.sh 對 v62 四動畫產 exp.npz + ac5t_r.json(~1 分)
# 2) s4_flagfill_mask.py:四動畫 flag tile 聯集、補料佔比 ≥0.25 → 只取補料像素(=原圖的不動)
# 3) s4_hf_inject --grow 0 --split 16 --radius 140 --ew 40 --ef-hi 1.2(保補料低頻色,同件 V 搬 HF,來源能量比 0.8–1.2)
# 4) s4_hidden_merge --opaque 250(只收 setup 被蓋像素)
set -e; Q=${Q:-/tmp/q62}; D=tools/mesh_gen/s4_data/chunk60; L=$D/rig_v62/layers_final; O=${1:-$D/rig_v63/layers_final}
Q=$Q bash $D/rig_v63/quick_ac5t.sh $L v62
EX=$(ls $Q/v62/*/fr/exp.npz | paste -sd,); RJ=$(ls $Q/v62/*/ac5t_r.json | paste -sd,); mkdir -p $Q/b63/expc
python tools/mesh_gen/s4_flagfill_mask.py $L $EX $RJ $Q/b63/mask.png 0.25
python - <<PY
import numpy as np
ex=None
for f in '$EX'.split(','):
  d=np.load(f); ex=d['exposed'] if ex is None else ex|d['exposed']; h=d['hidden']
np.savez_compressed('$Q/b63/expc/tails_mass.npz',front=h,cnt=ex.astype(np.int32)); np.savez_compressed('$Q/b63/hid.npz',hidden=h,exposed=ex)
PY
python tools/mesh_gen/s4_hf_inject.py $L tails_mass $Q/b63/mask.png $Q/b63/tails.png --exp-cache $Q/b63/expc --grow 0 --split 16 --radius 140 --ew 40 --ef-hi 1.2 >/dev/null
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$Q/v62/Idle/spine/jiuwei.json'))['slots']))")
rm -rf $O; python tools/mesh_gen/s4_hidden_merge.py $L $Q/b63/hid.npz $Q/b63/tails.png $O --slot tails_mass --opaque 250 --setup-slots $Q/v62/Idle/fr/slots --order $ORD
# 5) chunk407 r5:r2 版 AC5o ❌(16px split 拼貼切斷毛束 → 相干崩,新 low 群 5 > 限 4)→ 把 r2 新增的 AC5o low tile(對 v62 ac5o_v62_ref.json;r2 結果存 ac5o_r2_REJECTED.json)外擴 6px 還原 v62(1459px)
python - <<PY
import json,cv2,numpy as np
D='tools/mesh_gen/s4_data/chunk60'; a0=json.load(open(D+'/rig_v63/ac5o_v62_ref.json'))['slots']['tails_mass']['low_xy']
new=[p for p in json.load(open(D+'/rig_v63/ac5o_r2_REJECTED.json'))['slots']['tails_mass']['low_xy'] if p not in a0]
m=json.load(open(D+'/rig_v62/layers_final/manifest.json')); P=next(p for p in m['parts'] if p['id']=='tails_mass'); x0,y0=P['offset']
a=cv2.imread(D+'/rig_v62/layers_final/'+P['file'],-1); b=cv2.imread('$O/'+P['file'],-1); M=np.zeros(a.shape[:2],bool); g=6
for x,y in new: M[max(0,y-y0-g):y-y0+12+g,max(0,x-x0-g):x-x0+12+g]=True
b[M]=a[M]; cv2.imwrite('$O/'+P['file'],b); print('r5 revert tiles',len(new),'px',int(((a!=b).any(2)).sum()),'changed vs v62')
PY
