#!/bin/bash
# chunk435 rig_v83 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v83/build.sh [out]
# = rig_v82/layers_final + hair_main 3 個 setup 可見 1px 封閉孔歸前件(s4_pinhole_reown --spine --setup-dir --judge)。
# judge = audit_435/judge_true_v82_line.json(seam_judge --spine --min 1 --line-px 2:線稿內孔規則,calib_line 校準 NEG 0 誤判)。
# 需 v82 真渲染 setup(spine json + fr/slots):先跑 Q=/tmp/q82 RIGD=.../rig_v82 bash rig_v82/quick_ac5t.sh rig_v82/layers_final v82 Idle
D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v83/layers_final}; S=${S82:-/tmp/q82/v82/Idle}
python tools/mesh_gen/s4_pinhole_reown.py $D/rig_v82/layers_final $O --parts hair_main --max 40 --visible-only \
  --spine $S/spine/jiuwei.json --setup-dir $S/fr/slots --judge $D/audit_435/judge_true_v82_line.json
