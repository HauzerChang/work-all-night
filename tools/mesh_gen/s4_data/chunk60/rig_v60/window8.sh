#!/bin/bash
# chunk403 (g2):8× 密取樣時窗邊緣稽核 AC3w + 單密幀尖峰普查(s4_window_edge.py)。候選與 REF 各 8× PER_SLOT 渲染(~45 秒/動畫)。
# bash window8.sh <cand cfg.json> <ref cfg.json> <spine-webgl.js> <out_dir> [anims="Tail_Swish:192:2.0 Idle:96:3.0 Head_Tilt:192:2.4 Arm_Sway:192:2.4"]
# 產出 <out>/{cand,ref}/<A>/{spine,frD<N>}、<out>/we_<A>.json;AC3w = 每個 slot_vis 開/關 key ±2 個 8× 幀內 cand core_max ≤ ref+5 或 <25。
# ⚠️ 需 chunk403 修過的 s4_seam_pocket.py(>99 幀不截斷);反推用的 s4_tail_extend.py 也已改數值排序。
set -e; C=$1; R=$2; RT=$3; O=$4; ANIMS=${5:-"Tail_Swish:192:2.0 Idle:96:3.0 Head_Tilt:192:2.4 Arm_Sway:192:2.4"}
for an in $ANIMS; do IFS=: read A N DUR <<< "$an"
  for s in cand:$C ref:$R; do t=${s%%:*}; cf=${s#*:}; w=$O/$t/$A
    [ -f $w/frD$N/f$N.png ] && continue
    python tools/mesh_gen/s4_rig_build_v2.py --cfg $cf --out $w/spine >/dev/null
    PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $w/spine $w/frD$N $RT $N $A >/dev/null; done
  python tools/mesh_gen/s4_window_edge.py $O/cand/$A/frD$N $O/ref/$A/frD$N --cfg $C --anim $A --dur $DUR --json $O/we_$A.json \
   | python -c "import json,sys;r=json.load(sys.stdin);print('$A','AC3w',r['AC3w'],'core',r['ref_core_sum'],'->',r['core_sum'],'max',r['ref_core_max'],'->',r['core_max'],'new_spikes',[(s['k'],s['core_max'],s['at']) for s in r['spikes'] if not s['ref_spike']],'flash',[(f['slot'],f['k'],f['core_max']) for f in r['flash']])"
done
