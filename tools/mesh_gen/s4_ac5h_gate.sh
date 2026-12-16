#!/bin/bash
# chunk427 (i2d):AC5h 形狀幽靈(s4_shape_ghost.py;曝光 H 剪影貼內部 Γ 且平行的比例 vs front 平移 null p97)。
#   bash tools/mesh_gen/s4_ac5h_gate.sh <layers> <W/T> <out.json>   (需先跑 s4_ac5g_gate.sh → <W/T>/bc)
#   判閘 = AC5h_pool(可判件 E 加權 test ≤ E 加權 thr);逐件旗標只報告(逐件 perturb 負對照 ~5% 誤報)。校準見 knowledge/s4-ac5h-shape-ghost.md
set -e; LY=$1; WT=$2; OUT=$3
[ -d $WT/bc ] || { echo "AC5h skip: no $WT/bc" >&2; exit 0; }
python tools/mesh_gen/s4_shape_ghost.py $LY --mask-dir $WT/bc --json $OUT --png ${OUT%.json}.png > /dev/null
python -c "import json;r=json.load(open('$OUT'));print('AC5h_pool',r['AC5h_pool'],r['pool'],'| per-part flags',[k for k,v in r['parts'].items() if v.get('judged') and not v['pass_']])"
