#!/bin/bash
# chunk382 rig_v44 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v44/build.sh <w43_work(=rig_v43 all4 的 W,含 final/Idle/fr/slots)> <spine-webgl.js> <tmp> [out=rig_v44/layers_final]
# = rig_v43/layers_final 再跑 s4_foreign_island(AC12g)不動點:v41 s4_wrong_top_fix 多層清除後留下 38 個異件碎塊(149px:leg_right→boot_left 59、head→choker 34…),
# AC12g 從 v41 起 ❌ 但 bool 只印 stdout、不在 json → s4_gate_table 看不到(chunk382 補 --gate-key)。搬回下層件(O over S)。
# 同一 pass 內多件互搬會衝突(leg_right 碎塊清掉後 leg_left 碎塊又合成進同處)→ 每 pass 後重建 + setup 逐件渲染,再跑下一 pass,至 moved_px=0 或 4 pass。
set -e; D=tools/mesh_gen/s4_data/chunk60; W43=$1; RT=$2; T=$3; O=${4:-$D/rig_v44/layers_final}; mkdir -p $T
SS=$W43/final/Idle/fr/slots; IN=$D/rig_v43/layers_final
ORDER=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W43/final/Idle/spine/jiuwei.json'))['slots']))")
for P in 1 2 3 4; do
  python tools/mesh_gen/s4_foreign_island.py --layers $IN --out $T/L$P --setup-slots $SS --order $ORDER --report $T/fi$P.json | head -1
  MV=$(python -c "import json;print(json.load(open('$T/fi$P.json'))['moved_px'])"); IN=$T/L$P
  [ "$MV" = "0" ] && break
  python -c "import json;c=json.load(open('$D/rig_v43/cfg_final.json'));c['layers']='$IN';json.dump(c,open('$T/cfg$P.json','w'))"
  python tools/mesh_gen/s4_rig_build_v2.py --cfg $T/cfg$P.json --out $T/spine$P >/dev/null
  PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $T/spine$P $T/fr$P $RT 1 Idle >/dev/null; SS=$T/fr$P/slots
done
rm -rf $O; cp -r $IN $O; python -c "
import json;R=[json.load(open('$T/fi%d.json'%p)) for p in range(1,$P+1)];json.dump({'passes':R,'moved_px_per_pass':[r['moved_px'] for r in R]},open('$O/foreign_island_report.json','w'),indent=1)"
