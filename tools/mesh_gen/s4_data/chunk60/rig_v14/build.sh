#!/bin/bash
# chunk351 rig_v14 layers_final 重現:bash tools/mesh_gen/s4_data/chunk60/rig_v14/build.sh <rig_v13 final Arm_Sway 的 fr/slots 目錄(含 setup_*.png)> <spine jiuwei.json>
set -e; D=tools/mesh_gen/s4_data/chunk60; ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$2'))['slots']))")
python tools/mesh_gen/s4_halo_transfer.py --layers $D/rig_v13/layers_final --rest $D/rig_v10/rest_fg_fd2.png --setup-slots $1 \
  --out-layers $D/rig_v14/layers_final --out-rest /tmp/_rest_unused.png --front sleeve_left --order $ORD \
  --keep-over hand_left --fringe 3 --ymax 110 --keep-mask $D/rig_v14/keep_swish_seam.png --report $D/rig_v14/layers_final/halo_report.json
