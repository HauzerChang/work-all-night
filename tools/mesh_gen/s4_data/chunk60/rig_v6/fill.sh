#!/bin/bash
# rig_v6 tails_mass 隱藏區重補(chunk343 r5 = final)。輸入 = rig_v5 layers + rig_v5 r8 Tail_Swish 渲染(PER_SLOT)。
# 1) 曝光圖:python tools/mesh_gen/s4_exposed_hidden.py <rig_v5/layers> <w>/spine <w>/verts_all.json <w>/fr --out exposure_swish_r8.npz
# 2) 紋理閘(含校準):python tools/mesh_gen/s4_texture_gate.py <rig_v5/layers> exposure_swish_r8.npz --calib --json gate_r8.json
# 3) 補圖(下行)→ 4) bash run.sh final <spine-webgl.js> <work> Tail_Swish 24(EVAL_ARGS 見 STATE_S4)/ Idle 12
set -e; D=tools/mesh_gen/s4_data/chunk60
python tools/mesh_gen/s4_patch_fill.py $D/rig_v5/layers $D/rig_v6/exposure_swish_r8.npz $D/rig_v6/gate_r8.json ${1:-/tmp/tails_final.png} \
  --patch 13 --grow 6 --smooth 11 --em 4 --foreign 1.0 --residue 3 --alpha_close 7
