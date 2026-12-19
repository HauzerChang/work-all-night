#!/bin/bash
# chunk424:AC5g 同材質烤入「結構」閘(方向場異常,s4_orient_ghost.py)正式進 all4。
#   bash tools/mesh_gen/s4_ac5g_gate.sh <layers> <W/T(含 Idle,Head_Tilt,Arm_Sway,Tail_Swish 渲染目錄)> <out.json>
#   1) s4_bake_census --opaque 250 四動畫曝光聯集 → front/exposed/baked masks(~70 秒,快取在 <W/T>/bcc)
#   2) s4_orient_ghost(aerode 3、距離匹配 null)全 z>0 件;每件 n_ok≥5 才判:rate ≤ max(.10, 2×null) ∧ 最大群 ≤3。
#   chunk441 (i2k):可選第 4 參數 REF_DUMP(REF 版 s4_orient_ghost --dump JSON,v85 = chunk60/audit_441/ac5g_v85_dump.json)
#     → 另存 <out>_dump.json 並跑 s4_ac5g_rel(相對 REF,--dd 12 --k 3,只報告);<out>.json 與舊版 bit-exact。
#   校準(chunk424):v71 ❌(tails 44/169 grp10、boot_right 3/15)、v73 ❌(tails 27 grp5)、v74 ✅(tails 15/159 .094 grp2);見 knowledge/s4-ac5g-gate.md
set -e; LY=$1; WT=$2; OUT=$3; REFD=$4; A=""
for a in Idle Head_Tilt Arm_Sway Tail_Swish; do [ -f $WT/$a/verts_all.json ] && A="$A${A:+,}$WT/$a"; done
[ -z "$A" ] && { echo "AC5g skip: no anim dirs under $WT" >&2; exit 0; }
F=${A%%,*}; mkdir -p $WT/bc $WT/bcc
python tools/mesh_gen/s4_bake_census.py $LY $A --mask-dir $WT/bc --cache $WT/bcc --opaque 250 --json $WT/bc.json > $WT/bc.log 2>&1
python tools/mesh_gen/s4_orient_ghost.py $LY $F --mask-dir $WT/bc --json $OUT --png ${OUT%.json}.png > /dev/null
python -c "import json;r=json.load(open('$OUT'));print('AC5g',r['AC5g'],r['worst'],r['worst_rate'],r['worst_lim'],r['worst_group'],'margin',r['min_margin_tiles'],'judged',r['n_judged'],'sum_flag',r['sum_flag'])"
if [ -n "$REFD" ]; then python tools/mesh_gen/s4_orient_ghost.py $LY $F --mask-dir $WT/bc --dump --json ${OUT%.json}_dump.json > /dev/null
 python tools/mesh_gen/s4_ac5g_rel.py $REFD ${OUT%.json}_dump.json --json ${OUT%.json}_rel.json; fi
