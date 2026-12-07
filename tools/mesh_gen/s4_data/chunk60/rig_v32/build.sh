#!/bin/bash
# chunk369 rig_v32 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v32/build.sh [out=rig_v32/layers_final] [setup_slots=<v31 final 任一動畫 fr/slots>] [extra foreign_island args]
# 基底 rig_v31/layers_final(--skip hair_main:其 1–2px 遠端雜點撐著 hair_main mesh 末梢取樣,移除即 AC6v2 ❌,見 README r1/r3)。AC12s 全對普查(s4_speck_census.py)找到其他件的「異件碎塊」(切錯件、setup 坐在下層件上、一動就浮)→ s4_foreign_island.py 搬回下層件。
set -e; D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/rig_v32/layers_final}; SS=${2:-/tmp/w31/final/Arm_Sway/fr/slots}; shift 2 || true
ORDER=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$SS/../../spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_foreign_island.py --layers $D/rig_v31/layers_final --out $O --setup-slots $SS --order $ORDER --skip hair_main --report $O.fi_report.json "$@"
mv $O.fi_report.json $O/foreign_island_report.json
