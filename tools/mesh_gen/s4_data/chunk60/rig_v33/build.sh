#!/bin/bash
# chunk370 rig_v33 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v33/build.sh [out=rig_v33/layers_final] [setup_slots=<v31 final 任一動畫 fr/slots>]
# = rig_v32/build.sh 去掉 --skip hair_main(hair_main 3 個遠端 1–2px 雜點也搬回下件)。AC6v2 hair_main 改 --pin-bones chest 後不再依賴雜點(見 README)。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v33/layers_final}; SS=${2:-/tmp/w31/final/Arm_Sway/fr/slots}; shift 2 || true
ORDER=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$SS/../../spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_foreign_island.py --layers $D/rig_v31/layers_final --out $O --setup-slots $SS --order $ORDER --report $O.fi_report.json "$@"
mv $O.fi_report.json $O/foreign_island_report.json
