#!/bin/bash
# chunk371(同 v33):四動畫全閘一鍵(REF=上一版 final 同動畫幀,需先跑 v22 到 $REFW)。bash all4.sh <tag> <spine-webgl.js> <work> <refwork>
T=$1; RT=$2; W=$3; RW=$4; S=tools/mesh_gen/s4_data/chunk60/exp371_underlay/run.sh
REF=$RW/final/Idle/fr bash $S $T $RT $W Idle 12 > $W.$T.Idle.log 2>&1 &
REF=$RW/final/Head_Tilt/fr EVAL_ARGS="--face-range 2,14" bash $S $T $RT $W Head_Tilt 24 > $W.$T.Head_Tilt.log 2>&1 &
REF=$RW/final/Arm_Sway/fr EVAL_ARGS="--face-range 0.5,6" bash $S $T $RT $W Arm_Sway 24 > $W.$T.Arm_Sway.log 2>&1 &
REF=$RW/final/Tail_Swish/fr EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" bash $S $T $RT $W Tail_Swish 24 > $W.$T.Tail_Swish.log 2>&1 &
wait
