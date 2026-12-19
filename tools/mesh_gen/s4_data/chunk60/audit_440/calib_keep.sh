# chunk440 r4:同 calib.sh 但保留每案 og/oh(g0 與 g06 sq80)+ sel → /tmp/c440k/<tag>/,供 rescore.py 離線掃 delta 規則
D=tools/mesh_gen/s4_data/chunk60/rig_v85; M=/tmp/q85/v85/bc; I=tools/mesh_gen/s4_data/chunk60/audit_424/inject.py; O=${O:-/tmp/c440k}; mkdir -p $O
python tools/mesh_gen/s4_orient_hist.py $D/layers_final $M --all-tiles --json $O/ohb_g0.json >/dev/null
python tools/mesh_gen/s4_orient_hist.py $D/layers_final $M --grids 0,6 --support-q 80 --json $O/ohb_g06.json >/dev/null
for N in ${NS:-8}; do for MO in "band --rot 90" "band --rot 45" "band --rot 30" "noise --sigma 3" "noise --sigma 6" "none"; do for S in ${SEEDS:-0 1 2 3 4}; do
 t=n$N.$(echo $MO|tr -d ' -').$S; W=$O/$t; mkdir -p $W
 python $I $D/layers_final $M $W/L --part tails_mass --mode $MO --n $N --seed $S >/dev/null
 python tools/mesh_gen/s4_orient_ghost.py $W/L /tmp/q85/v85/Idle --mask-dir $M --parts tails_mass --self-ref 18 --json $W/og.json >/dev/null 2>&1
 python tools/mesh_gen/s4_orient_hist.py $W/L $M --all-tiles --json $W/oh_g0.json >/dev/null
 python tools/mesh_gen/s4_orient_hist.py $W/L $M --grids 0,6 --support-q 80 --json $W/oh_g06.json >/dev/null
 cp $W/L/inject_sel.png $W/sel.png; rm -rf $W/L; done; done; done
