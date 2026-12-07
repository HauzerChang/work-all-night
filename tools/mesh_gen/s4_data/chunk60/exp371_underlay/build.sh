#!/bin/bash
# chunk371 實驗(未採用)r4 layers:bash tools/mesh_gen/s4_data/chunk60/exp371_underlay/build.sh [out=exp371_underlay/layers_final] [setup_slots=<v31 final Arm_Sway fr/slots>] [work=/tmp/s4_v34_build]
# = rig_v33/build.sh → hair_under feather 加實 → 兩輪「接縫足跡外擴」(每輪:build+PER_SLOT 渲染 4 動畫 + s4_rig_eval 產 seam_masks → s4_underlay_grow)。
set -e; export NODE_PATH=${NODE_PATH:-$(npm root -g)}
D=tools/mesh_gen/s4_data/chunk60; O=${1:-$D/exp371_underlay/layers_final}; SS=${2:-/tmp/w31/final/Arm_Sway/fr/slots}; WB=${3:-/tmp/s4_v34_build}
RT=${RT:-/tmp/spine-webgl.js}; mkdir -p $WB
bash $D/rig_v33/build.sh $WB/L0 $SS
python tools/mesh_gen/s4_underlay_solidify.py --layers $WB/L0 --out $WB/L1 --part hair_under --cover tails_mass --feather-old 10 --solid 5 --feather 10 --report $WB/solidify.json
mk_cfg(){ python -c "import json;c=json.load(open('$D/exp371_underlay/cfg_final.json'));c['layers']='$1';json.dump(c,open('$2','w'),ensure_ascii=False,indent=1)"; }
for i in 1 2; do
  L=$WB/L$i; Q=$WB/q$i; mk_cfg $L $WB/cfg$i.json
  python tools/mesh_gen/s4_rig_build_v2.py --cfg $WB/cfg$i.json --out $Q/spine >/dev/null
  for a in "Idle 12" "Head_Tilt 24" "Arm_Sway 24" "Tail_Swish 24"; do set -- $a
    ( PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js $Q/spine $Q/$1/fr $RT $2 $1 >/dev/null && python tools/mesh_gen/s4_rig_eval.py $Q/$1/fr --setup-gap-ref 3634 >/dev/null ) &
  done; wait
  ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$Q/spine/jiuwei.json'))['slots']))")
  python tools/mesh_gen/s4_underlay_grow.py --layers $L --out $WB/L$((i+1)) --part hair_under --setup-slots $Q/Idle/fr/slots --order $ORD \
     --seams $Q/Idle/fr,$Q/Head_Tilt/fr,$Q/Arm_Sway/fr,$Q/Tail_Swish/fr --roi 10,260,90,360 --no-pink --report $WB/grow$i.json
done
rm -rf $O; cp -r $WB/L3 $O; cp $WB/solidify.json $WB/grow1.json $WB/grow2.json $O/
