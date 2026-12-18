# chunk439 r5:小注入(n=1–3)rig 級:tier-1 AC5g vs self delta vs oh delta(新旗標 ≥k);REF = 未注入 v85
D=tools/mesh_gen/s4_data/chunk60/rig_v85; M=/tmp/q85/v85/bc; I=tools/mesh_gen/s4_data/chunk60/audit_424/inject.py; A=tools/mesh_gen/s4_data/chunk60/audit_439; O=/tmp/c439c; mkdir -p $O
OHA="--ref all --dex 30 --nb 12"; HB=$O/ohb.json; python $A/ohist_probe.py $D/layers_final $M $OHA --json $HB >/dev/null
for N in 1 2 3; do for MO in "band --rot 90" "band --rot 45" "band --rot 30" "noise --sigma 3" "noise --sigma 6" "none"; do for S in ${SEEDS:-0 1 2 3 4}; do
 t=n$N.$(echo $MO|tr -d ' -').$S
 python $I $D/layers_final $M $O/L --part tails_mass --mode $MO --n $N --seed $S >/dev/null
 python tools/mesh_gen/s4_orient_ghost.py $O/L /tmp/q85/v85/Idle --mask-dir $M --parts tails_mass --self-ref 18 --json $O/og.json >/dev/null 2>&1
 python $A/ohist_probe.py $O/L $M $OHA --json $O/oh.json >/dev/null
 python - $O/og.json $HB $O/oh.json $t <<'PY'
import json,sys; sys.path.insert(0,'tools/mesh_gen'); import s4_self_delta as sd
og,hb,hi,t=sys.argv[1:]; ref=json.load(open('/tmp/q85/base_s18.json')); new=json.load(open(og))
d=sd.delta(ref,new,12,1,0)
B=[(q[0],q[1]) for q in json.load(open(hb))['flag_tiles']]; N=[(q[0],q[1]) for q in json.load(open(hi))['flag_tiles']]
ohn=[n for n in N if not any(max(abs(n[0]-b[0]),abs(n[1]-b[1]))<=12 for b in B)]
print(json.dumps({'t':t,'AC5g':new['AC5g'],'self_new':d['sum_new'],'oh_new':len(ohn)}))
PY
 rm -rf $O/L; done; done; done
