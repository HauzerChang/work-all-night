#!/bin/bash
# chunk409 rig_v65 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v65/build.sh [out] [Q=/tmp/q]
# = rig_v64/layers_final + 「烤入遮擋物」全件普查後的 foreign ∪ ghost 補色(兩輪;只動 setup 被 α≥250 前件蓋住的曝光 H → setup 合成不變)
# r3:census(v64) → s4_bake_fix --grow 1 --radius 5;r4:census(r3) → s4_bake_fix --grow 2 --radius 7
set -e; Q=${Q:-/tmp/q}; D=tools/mesh_gen/s4_data/chunk60; L=$D/rig_v64/layers_final; O=${1:-$D/rig_v65/layers_final}
Q=$Q RIGD=$D/rig_v64 bash $D/rig_v64/quick_ac5t.sh $L b64
AN=$(ls -d $Q/b64/*/ | sed 's:/$::' | paste -sd,)
python tools/mesh_gen/s4_bake_census.py $L $AN --opaque 250 --cache $Q/bcb64 --mask-dir $Q/cmb64 >/dev/null
python tools/mesh_gen/s4_bake_fix.py $L $Q/cmb64 $Q/Lr3 --grow 1 --radius 5
Q=$Q RIGD=$D/rig_v64 bash $D/rig_v64/quick_ac5t.sh $Q/Lr3 br3
AN=$(ls -d $Q/br3/*/ | sed 's:/$::' | paste -sd,)
python tools/mesh_gen/s4_bake_census.py $Q/Lr3 $AN --opaque 250 --cache $Q/bcbr3 --mask-dir $Q/cmbr3 >/dev/null
rm -rf $O; python tools/mesh_gen/s4_bake_fix.py $Q/Lr3 $Q/cmbr3 $O --grow 2 --radius 7; rm -f $O/bake_fix.json
# r5:r4 讓 AC5s(細條紋理閘,v53 基線)hair_front_right worse blob 52px(hf+flat)→ 在 AC5s worse blob bbox(±2px)內還原 v64 像素
#   (hair_front_left [262,193,9,6] 34px、hair_front_right [342,112,7,15] 19px;HF 重注入 r5a 仍 fail → 不採)
python - "$L" "$O" <<'PY'
import json,sys,cv2,numpy as np
A,O=sys.argv[1],sys.argv[2]; m=json.load(open(O+'/manifest.json'))
for pid,(bx,by,bw,bh) in [('hair_front_left',(262,193,9,6)),('hair_front_right',(342,112,7,15))]:
  P=next(p for p in m['parts'] if p['id']==pid); x,y=P['offset']; a=cv2.imread(A+'/'+P['file'],-1); b=cv2.imread(O+'/'+P['file'],-1); h,w=a.shape[:2]
  R=np.zeros((898,460),bool); R[max(by-2,0):by+bh+2,max(bx-2,0):bx+bw+2]=True; Rl=R[y:y+h,x:x+w]&(a!=b).any(2); b[Rl]=a[Rl]; cv2.imwrite(O+'/'+P['file'],b); print(pid,'reverted',int(Rl.sum()))
PY
