#!/bin/bash
# chunk435 rig_v84 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v84/build.sh [out]
# = rig_v83/layers_final + sleeve_left 13 個 setup 可見封閉孔(seam_judge 真序 leftover,43px)歸前件(合成色 → setup 0px)。
# chunk432 legacy 序整件收 → AC12v .611→.701 ❌;真序 + judge 白名單 → AC12v 帶閉合(audit_435/sleeve_probe.json)。
# 需 v83 真渲染 setup:Q=/tmp/q83 RIGD=.../rig_v83 bash rig_v83/quick_ac5t.sh rig_v83/layers_final v83 Idle
D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v84/layers_final}; S=${S83:-/tmp/q83/v83/Idle}
python tools/mesh_gen/s4_pinhole_reown.py $D/rig_v83/layers_final $O --parts sleeve_left --max 40 --visible-only \
  --spine $S/spine/jiuwei.json --setup-dir $S/fr/slots --judge $D/audit_435/judge_true_v83_line.json
