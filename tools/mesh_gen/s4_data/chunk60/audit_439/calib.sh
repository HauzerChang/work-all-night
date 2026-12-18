# chunk439 (i2i) delta 校準:小注入(n=1–3 塊)下 tier-1 AC5g vs self delta(REF = 未注入 v85)。
# bash calib.sh > calib.txt ;需先 quick_ac5t + s4_ac5g_gate.sh 產 /tmp/q85/v85/{Idle,bc}、/tmp/q85/base_s18.json
D=tools/mesh_gen/s4_data/chunk60/rig_v85; M=/tmp/q85/v85/bc; I=tools/mesh_gen/s4_data/chunk60/audit_424/inject.py; O=/tmp/c439; mkdir -p $O
P=${PART:-tails_mass}
for N in ${NS:-1 2 3}; do for MO in "band --rot 90" "band --rot 45" "band --rot 30" "noise --sigma 3" "noise --sigma 6" "none"; do for S in ${SEEDS:-0 1 2 3 4}; do
 t=$P.n$N.$(echo $MO|tr -d ' -').$S
 python $I $D/layers_final $M $O/L_$t --part $P --mode $MO --n $N --seed $S >/dev/null
 python tools/mesh_gen/s4_orient_ghost.py $O/L_$t /tmp/q85/v85/Idle --mask-dir $M --parts $P --self-ref 18 --json $O/$t.json >/dev/null 2>&1
 python - $O/$t.json $O/L_$t/inject_sel.png $t <<'PY'
import json,sys; sys.path.insert(0,'tools/mesh_gen'); import s4_self_delta as sd
j,sel,t=sys.argv[1:]; ref=json.load(open('/tmp/q85/base_s18.json')); new=json.load(open(j))
r=new['parts']['tails_mass']; t1n=len({tuple(q[:2]) for q in r['flag_tiles']}-{tuple(q[:2]) for q in ref['parts']['tails_mass']['flag_tiles']})
row={'t':t,'AC5g':new['AC5g'],'t1_new':t1n}
for k in (1,2):
  for dm in (0,5,10):
    d=sd.delta(ref,new,12,k,dm); row[f'k{k}m{dm}']=d['AC5g_sd']; row[f'n_m{dm}']=d['sum_new']
print(json.dumps(row))
PY
 rm -rf $O/L_$t; done; done; done
