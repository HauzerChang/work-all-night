#!/bin/bash
# chunk425 (i2b):AC5r 貼蓋件輪廓 Γ 細線閘(s4_ridge_ghost.py;位置自基線 on−off + V 平移 null p99)。
#   bash tools/mesh_gen/s4_ac5r_gate.sh <layers> <W/T> <out.json>   (需先跑 s4_ac5g_gate.sh → <W/T>/bc 遮罩)
#   每件 n_test≥5(24px tile)才判:rate ≤ max(.10, 3×null) ∧ 最大群 ≤1。~2 秒。校準見 knowledge/s4-ac5r-seam-line.md
#   chunk426 (i2h):其餘小件 T=12 / 曝光窗 t∈[0,3) / null p97 合池 → AC5r_small(Σflag/Σtile ≤ max(.10,3×null) ∧ 單件 ≤1 tile)。校準見 knowledge/s4-ac5r-small-pool.md
set -e; LY=$1; WT=$2; OUT=$3
[ -d $WT/bc ] || { echo "AC5r skip: no $WT/bc (run s4_ac5g_gate.sh first)" >&2; exit 0; }
python tools/mesh_gen/s4_ridge_ghost.py $LY --mask-dir $WT/bc --pool-small --pool-pct ${AC5R_POOL_PCT:-97} --json $OUT --png ${OUT%.json}.png > /dev/null
python -c "import json;r=json.load(open('$OUT'));print('AC5r',r['AC5r'],r['worst'],r['worst_rate'],r['worst_group'],'judged',r['n_judged'],'sum_flag',r['sum_flag'],'| AC5r_small',r.get('AC5r_small'),{k:r['small'][k] for k in ('n_parts','n_test','flag','lim','max_part')})"
