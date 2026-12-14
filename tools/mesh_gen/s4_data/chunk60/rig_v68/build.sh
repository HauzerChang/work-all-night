#!/bin/bash
# chunk413 rig_v68 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v68/build.sh [out] [Q=/tmp/q]
# = rig_v67/layers_final + (i7a) hair_main 底緣 3 個碎屑孤島(25px,canvas (40–63,320–330))改色不改 α(清 α 會在動畫破洞 → 島 = 口袋墊料)
#   + (i7c) hair_main 外緣亮 matte 暈邊去污(s4_fringe_decontam --win 5 --inner-max 3 --dl 25,改色不改 α)
set -e; Q=${Q:-/tmp/q}; mkdir -p $Q; D=tools/mesh_gen/s4_data/chunk60; L=$D/rig_v67/layers_final; O=${1:-$D/rig_v68/layers_final}; T=tools/mesh_gen/s4_island_recolor.py
python - <<PY
import numpy as np,cv2
from scipy import ndimage as nd
im=cv2.imread('$L/04_hair_main.png',-1); lab,n=nd.label(im[...,3]>=128,np.ones((3,3)))
M=np.zeros((898,460),bool); M[58:58+324,23:23+251]=np.isin(lab,[4,5,6]); assert M.sum()==25; np.savez('$Q/isl413.npz',foreign=M)
PY
B="--part hair_main --bbox 39,319,25,12 --mask-npz $Q/isl413.npz"
Q=$Q RIGD=$D/rig_v67 bash $D/rig_v67/quick_ac5t.sh $L b67 >/dev/null
python $T tag $L $Q/T413 $B >/dev/null
Q=$Q RIGD=$D/rig_v67 bash $D/rig_v67/quick_ac5t.sh $Q/T413 tag413 >/dev/null
python $T apply $L $Q/tag413 $Q/R413 --agg gmed --base-q $Q/b67 $B >/dev/null
rm -rf $O; python tools/mesh_gen/s4_fringe_decontam.py $Q/R413 $O --part hair_main --win 5 --inner-max 3 --dl 25
