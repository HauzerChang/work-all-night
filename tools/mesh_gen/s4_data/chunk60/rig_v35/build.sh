#!/bin/bash
# chunk373 rig_v35 layers+rest_fg:bash tools/mesh_gen/s4_data/chunk60/rig_v35/build.sh [out=rig_v35/layers_final] [setup_slots=<v33/v34 final Arm_Sway fr/slots>] [rest_out]
# = rig_v33/layers_final 再跑 s4_foreign_island --rest-in(v33 已無 manifest→manifest 碎塊;這次把 S=rest_* 的碎塊 O over rest_fg)
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v35/layers_final}; SS=${2:-/tmp/w34/final/Arm_Sway/fr/slots}; RO=${3:-$D/rig_v35/rest_fg_v35.png}; shift 3 || true
ORDER=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$SS/../../spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_foreign_island.py --layers $D/rig_v33/layers_final --out $O --setup-slots $SS --order $ORDER --rest-in $D/rig_v25/rest_fg_v25.png --rest-out $RO --report $O.fi_report.json "$@"
mv $O.fi_report.json $O/foreign_island_report.json
