#!/bin/bash
# chunk417(由 audit_416 改 REF=b70):quick + 口袋/底墊外漏目標量測。bash pq.sh <layers> <tag> [anims]  (Q 預設 /tmp/q417;b70 需先跑同腳本當 REF)
L=$1; T=$2; Q=${Q:-/tmp/q417}; export Q RIGD=${RIGD:-tools/mesh_gen/s4_data/chunk60/rig_v70}
bash $RIGD/quick_ac5t.sh $L $T "${3:-Idle Head_Tilt Arm_Sway Tail_Swish}"
for A in ${3:-Idle Head_Tilt Arm_Sway Tail_Swish}; do W=$Q/$T/$A
  ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$W/spine/jiuwei.json'))['slots']))")
  python tools/mesh_gen/s4_seam_pocket.py $W/fr --json $W/fr/ac3p.json >/dev/null
  R=$Q/b70/$A/fr; [ "$T" = b70 ] && R=
  python tools/mesh_gen/s4_underlay_leak.py $W/fr --part hair_under --order $ORD --interior-ok ${R:+--ref $R} --json $W/fr/ac14u.json >/dev/null
  python -c "import json;p=json.load(open('$W/fr/ac3p.json'));u=json.load(open('$W/fr/ac14u.json'));print('$T $A AC3p core_sum',p.get('core_sum'),'AC3p',p.get('AC3p'),'| AC14u sum',u['sum'],'ref',u.get('ref_sum'),'ok',u.get('AC14u'))"
done
