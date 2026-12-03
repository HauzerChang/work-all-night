#!/bin/bash
# chunk345 hair_main 接縫底墊帶:bash tools/mesh_gen/s4_data/chunk60/rig_v8/underlay.sh <band> <out_dir>
# 輸入 rig_v7/layers + rig_v1/rest_fg.png → <out_dir>/layers、<out_dir>/rest_fg.png
set -e; B=$1; O=$2; mkdir -p $O
python tools/mesh_gen/s4_seam_underlay.py --layers tools/mesh_gen/s4_data/chunk60/rig_v7/layers --rest tools/mesh_gen/s4_data/chunk60/rig_v1/rest_fg.png \
  --out-layers $O/layers --out-rest $O/rest_fg.png --front hair_main --back rest,tails_mass --band $B --report $O/underlay_report.json
