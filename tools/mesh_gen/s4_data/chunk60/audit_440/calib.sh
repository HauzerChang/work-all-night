# chunk440 (i2j) r1:格網偏移 --grids 校準(由 audit_439/calib3.sh 改,O 可設)
D=tools/mesh_gen/s4_data/chunk60/rig_v85; M=/tmp/q85/v85/bc; I=tools/mesh_gen/s4_data/chunk60/audit_424/inject.py; A=tools/mesh_gen/s4_data/chunk60/audit_439; O=${O:-/tmp/c440}; mkdir -p $O
OHA=${OHA:---ref all --dex 30 --nb 12}; HB=$O/ohb.json
python tools/mesh_gen/s4_orient_hist.py $D/layers_final $M $OHA --json $HB >/dev/null
for MO in "band --rot 90" "band --rot 45" "band --rot 30" "noise --sigma 3" "noise --sigma 6" "none"; do for S in ${SEEDS:-0 1 2 3 4}; do
 t=n8.$(echo $MO|tr -d ' -').$S
 python $I $D/layers_final $M $O/L --part tails_mass --mode $MO --n ${N:-8} --seed $S >/dev/null
 python tools/mesh_gen/s4_orient_ghost.py $O/L /tmp/q85/v85/Idle --mask-dir $M --parts tails_mass --self-ref 18 --json $O/og.json >/dev/null 2>&1
 python tools/mesh_gen/s4_orient_hist.py $O/L $M $OHA --json $O/oh.json >/dev/null
 echo "$t $(python $A/blockrec3.py /tmp/q85/base_s18.json $O/og.json $HB $O/oh.json $O/L/inject_sel.png)"
 rm -rf $O/L; done; done
