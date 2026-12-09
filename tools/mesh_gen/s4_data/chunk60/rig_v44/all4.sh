#!/bin/bash
# chunk370(同 v32):四動畫全閘一鍵(REF=上一版 final 同動畫幀,需先跑 v22 到 $REFW)。bash all4.sh <tag> <spine-webgl.js> <work> <refwork>
T=$1; RT=$2; W=$3; RW=$4; S=tools/mesh_gen/s4_data/chunk60/rig_v44/run.sh
REF=$RW/final/Idle/fr bash $S $T $RT $W Idle 12 > $W.$T.Idle.log 2>&1 &
REF=$RW/final/Head_Tilt/fr EVAL_ARGS="--face-range 2,14" bash $S $T $RT $W Head_Tilt 24 > $W.$T.Head_Tilt.log 2>&1 &
REF=$RW/final/Arm_Sway/fr EVAL_ARGS="--face-range 0.5,6" bash $S $T $RT $W Arm_Sway 24 > $W.$T.Arm_Sway.log 2>&1 &
REF=$RW/final/Tail_Swish/fr EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" bash $S $T $RT $W Tail_Swish 24 > $W.$T.Tail_Swish.log 2>&1 &
wait
# chunk382 (g):AC5x 擬態蓋件閘(需四動畫曝光聯集,~80 秒)放在 wait 之後;寫到 eval/<tag>/All/ 讓 s4_gate_table 收得到(它只掃 <anim>/*.json)
LY=$(python -c "import json;print(json.load(open('tools/mesh_gen/s4_data/chunk60/rig_v44/cfg_$T.json'))['layers'])"); E=tools/mesh_gen/s4_data/chunk60/rig_v44/eval/$T/All; mkdir -p $E
python tools/mesh_gen/s4_exposure_census.py $LY assets/jiuwei_yanlian_char_crop.png $W/$T --json $E/ac5x.json > $W.$T.ac5x.log 2>&1; python -c "import json;r=json.load(open('$E/ac5x.json'));print('AC5x',r['AC5x'],r['worst'],r['worst_blob'],r['sum_mimic_exp'],r['sum_mimic_exp_w'])"
