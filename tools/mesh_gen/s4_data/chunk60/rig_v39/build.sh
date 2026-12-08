#!/bin/bash
# chunk377 rig_v39 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v39/build.sh <w38_work>(需先跑 rig_v38/all4.sh final → <w38_work>/final/Idle/fr/setup.png)[out=rig_v39/layers_final]
# = rig_v38/layers_final + setup 件間透明縫(close5 & α<128,≥2 切件 4px 內)以測地成長歸給 draw order 最上件、原圖色、α=255
set -e; D=tools/mesh_gen/s4_data/chunk60; W=$1; O=${2:-$D/rig_v39/layers_final}
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/final/Idle/spine/jiuwei.json'))['slots']))")
python tools/mesh_gen/s4_setup_gap_fill.py $D/rig_v38/layers_final $O --setup $W/final/Idle/fr/setup.png --order $ORD --assign upper --geo --color src --k 5 --dil 4 --mask-out ${O%/}_gapmask.png
