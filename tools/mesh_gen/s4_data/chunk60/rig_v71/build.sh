#!/bin/bash
# chunk417 rig_v71 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v71/build.sh [out]
# = rig_v70/layers_final + (i9b):
#   hair_under#1(42px,髮尾旁浮在背景上的暗紫塊,4 動畫皆曝光 652 px·幀)清 α;
#   hair_under3b#1(82px,粉尾暗口袋內塞子,Swish dE 25.6)RGB 壓暗 60%(α 不動;0.45/0.6/0.75 掃描 dE 7.9/4.8/8.3 取 0.6)。
#   census = audit_417/census.json(v70 layers 上算的,島序號依此)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v71/layers_final}; T=$(mktemp -d)
python tools/mesh_gen/s4_island_scan.py shade $D/rig_v70/layers_final $T/L --census $D/audit_417/census.json --keys hair_under3b:1:0.6
python tools/mesh_gen/s4_island_scan.py clear $T/L $O --census $D/audit_417/census.json --keys hair_under:1
