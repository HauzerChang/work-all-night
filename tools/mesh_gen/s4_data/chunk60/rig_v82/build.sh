#!/bin/bash
# chunk434 rig_v82 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v82/build.sh [out]
# = rig_v81/layers_final + recolor_patch.json(skirt 13 + belt 5 px,圖層內座標 x,y,B,G,R,A)。
# 來源:audit_434/recolor_true.py(真渲染 v76 vs v81 setup 差 >8 且 v76 α≥250 → 由後到前把頂層件 RGB 改回 v76 真渲染色;
#   chunk428 crack_reown 用舊 −z 畫序合成色填,真渲染偏離原圖 dE 0→6–13)。patch = 該腳本輸出的逐像素 diff(重跑需 v76/v81 真渲染)。
D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v82/layers_final}
if [ "$(realpath -m $O)" != "$(realpath $D/rig_v82/layers_final)" ]; then rm -rf $O; cp -r $D/rig_v81/layers_final $O; fi
python - "$O" <<'PY'
import sys,json,cv2
O=sys.argv[1]; P=json.load(open('tools/mesh_gen/s4_data/chunk60/rig_v82/recolor_patch.json'))
for f,px in P.items():
    im=cv2.imread(f'{O}/{f}',-1)
    for x,y,*c in px: im[y,x]=c
    cv2.imwrite(f'{O}/{f}',im)
print('patched',{k:len(v) for k,v in P.items()})
PY
