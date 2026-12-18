# chunk438 (i2g) 注入校準:v85 layers + v85 曝光 masks(紋理改動不影響幾何曝光),tier-1 vs self-ref
D=tools/mesh_gen/s4_data/chunk60/rig_v85; M=/tmp/q/v85/bc; I=tools/mesh_gen/s4_data/chunk60/audit_424/inject.py; O=/tmp/c438; mkdir -p $O
for X in ${XS:-18}; do python tools/mesh_gen/s4_orient_ghost.py $D/layers_final /tmp/q/v85/Idle --mask-dir $M --self-ref $X --json $O/base_s$X.json >/dev/null 2>&1; done
for P in ${PARTS:-tails_mass}; do for MO in "band --rot 90" "band --rot 45" "band --rot 30" "noise --sigma 3" "noise --sigma 6" "none"; do for S in 0 1 2; do
 t=$P.$(echo $MO|tr -d ' -').$S; python $I $D/layers_final $M $O/L_$t --part $P --mode $MO --seed $S >/dev/null
 for X in ${XS:-18}; do python tools/mesh_gen/s4_orient_ghost.py $O/L_$t /tmp/q/v85/Idle --mask-dir $M --parts $P --self-ref $X --json $O/$t.s$X.json 2>/dev/null | head -1 | python -c "import json,sys;r=json.load(sys.stdin);print('$t s$X AC5g',r['AC5g'],'self',r.get('self_pass'),end=' ')"
 python tools/mesh_gen/s4_data/chunk60/audit_438/blockrec2.py $O/base_s$X.json $O/$t.s$X.json $O/L_$t/inject_sel.png $P; done; rm -rf $O/L_$t/*.png.bak; done; done; done
