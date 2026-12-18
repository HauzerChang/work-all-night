#!/bin/bash
# chunk436 rig_v85 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v85/build.sh [out]
# = rig_v83/layers_final + sleeve_left 12 個 setup 可見封閉孔(35px;v84 的 13 孔扣 (92,349) 8px)歸前件。
# (92,349) 是 tails_mass 深 H 亮毛高光在 AC5w ring 內唯一 <12 Lab 的色參照(audit_436/perhole.json),收掉 → AC5w blob 6→66(v84 負結果機制)。
# 需 v83 真渲染 setup:Q=/tmp/q83 RIGD=.../rig_v83 bash rig_v83/quick_ac5t.sh rig_v83/layers_final v83 Idle
D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v85/layers_final}; S=${S83:-/tmp/q83/v83/Idle}
python tools/mesh_gen/s4_pinhole_reown.py $D/rig_v83/layers_final $O --parts sleeve_left --max 40 --visible-only \
  --spine $S/spine/jiuwei.json --setup-dir $S/fr/slots --judge $D/audit_436/judge_v83_line_no92.json
