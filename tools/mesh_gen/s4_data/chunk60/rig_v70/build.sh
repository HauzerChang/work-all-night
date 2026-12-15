#!/bin/bash
# chunk416 rig_v70 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v70/build.sh [out]
# = rig_v69/layers_final + (i9) 全件小島掃描(s4_island_scan.py)→ hair_under3a/3b/3c 8 個懸浮小島(209px)清 α:
#   Tail_Swish 中浮在背景上的淺紫碎屑(speck ΔE 3c 24.8→0.2);setup 全被前件蓋(cov 1.0)→ setup 0px。
#   未採:3b#1/#2(碎片在粉尾暗口袋內當塞子,清掉口袋變大)、3a#2/#3(setup 部分可見)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v70/layers_final}
python tools/mesh_gen/s4_island_scan.py clear $D/rig_v69/layers_final $O --census $D/audit_416/census.json --keys hair_under3c:2,hair_under3c:1,hair_under3c:3,hair_under3a:1,hair_under3c:5,hair_under3b:3,hair_under3c:4,hair_under3b:4
