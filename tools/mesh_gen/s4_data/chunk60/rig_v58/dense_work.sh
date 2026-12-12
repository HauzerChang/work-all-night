#!/bin/bash
# chunk402 (g):建「密幀 work 目錄」供 s4_tail_extend.py --frames / s4_underlay_trim.py 使用(反推需求幀取自密取樣,不只 24 幀)。
# bash dense_work.sh <src_work(all4 W/final,含 <anim>/spine)> <out_dw> <spine-webgl.js> [anims="Tail_Swish:96 Idle:48 Head_Tilt:96 Arm_Sway:96"]
# 產出 <out_dw>/<anim>/{spine→symlink, fr(PER_SLOT 密渲染), verts_all.json(密幀)};setup-anim 用 Idle(其 fr/f00 = t0 與常規同)。
set -e; S=$1; O=$2; RT=$3; ANIMS=${4:-"Tail_Swish:96 Idle:48 Head_Tilt:96 Arm_Sway:96"}
for an in $ANIMS; do A=${an%%:*}; N=${an##*:}; d=$O/$A; mkdir -p $d; rm -rf $d/spine $d/fr
  ln -s $(readlink -f $S/$A/spine) $d/spine
  PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $d/spine $d/fr $RT $N $A >/dev/null
  ALL=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$d/spine/jiuwei.json'))['slots']))")
  node tools/mesh_gen/s4_rig_vertex_dump.js $d/spine $d/verts_all.json $RT $ALL $N $A >/dev/null
  echo "$A $N 幀 → $d"
done
