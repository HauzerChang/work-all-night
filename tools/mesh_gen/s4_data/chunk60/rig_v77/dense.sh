#!/bin/bash
# chunk401 (e):密取樣回歸閘 AC3d/AC14d(s4_dense_gate.py)。需先跑過 all4.sh(用 $W/$T/<anim>/spine 與 REF 的 $RW/final/<anim>/spine)。
# bash dense.sh <tag> <spine-webgl.js> <work> <refwork> [anims="Tail_Swish:24 Idle:12 Head_Tilt:24 Arm_Sway:24"] [mult=4]
# 每動畫:候選與 REF 各 PER_SLOT 渲染 mult×N 幀(REF 密渲染快取在 $RW/final/<anim>/frD<mult*N>,存在就重用)→ AC3d(每密幀 core_max 增 ≤5 或 <25)、AC14d(底墊外漏超量 ≤20)
# 結果寫 rig_v77/eval/<tag>/<anim>/ac3d.json(s4_gate_table 收得到)。依序跑(PER_SLOT 96 幀 × 4 動畫並行會 OOM 風險)。
# chunk418 (f2):環境變數 FP_SRC 傳給 s4_dense_gate(AC14d 足跡排除;chunk419 起 AC3d 也吃);空 = 舊行為
T=$1; RT=$2; W=$3; RW=$4; ANIMS=${5:-"Tail_Swish:24 Idle:12 Head_Tilt:24 Arm_Sway:24"}; M=${6:-4}
D=${RIGD:-tools/mesh_gen/s4_data/chunk60/rig_v77}
UL=$(python -c "import json;print(','.join(u['name'] for u in json.load(open('$D/cfg_$T.json')).get('underlay',[])))")
for an in $ANIMS; do A=${an%%:*}; N=$(( ${an##*:} * M ))
  CS=$W/$T/$A/spine; RS=$RW/final/$A/spine; CF=$W/$T/$A/frD$N; RF=$RW/final/$A/frD$N
  [ -d $CS ] || { echo "缺 $CS(先跑 all4.sh)"; exit 1; }; [ -d $RS ] || { echo "缺 REF $RS"; exit 1; }
  rm -rf $CF; PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $CS $CF $RT $N $A >/dev/null
  [ -f $RF/f00.png ] || PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $RS $RF $RT $N $A >/dev/null
  ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$CS/jiuwei.json'))['slots']))")
  mkdir -p $D/eval/$T/$A
  python tools/mesh_gen/s4_dense_gate.py $CF $RF --order $ORD --underlay $UL $( [ -f $W/$T/$A/fr/ac3p.json ] && echo --regular $W/$T/$A/fr/ac3p.json ) --step $M ${FP_SRC:+--fp-src $FP_SRC} --json $D/eval/$T/$A/ac3d.json \
    | python -c "import json,sys;r=json.load(sys.stdin);print('$A','AC3d',r['AC3d'],'worst_inc',r['worst_inc'],'core',r['ref_core_sum'],'->',r['core_sum'],'aligned',r.get('aligned'),'AC14d',r['AC14d'],{k:v['max_excess'] for k,v in r['underlay'].items()},'fail',r['AC3d_fail'][:4])"
done
