# chunk441 r2 hold-out:新種類全件擾動 + 新 seeds(5–9)注入 → /tmp/c441h
D=tools/mesh_gen/s4_data/chunk60; R=$D/rig_v85; M=/tmp/q85/v85/bc; I=$D/audit_424/inject.py; G=$D/audit_441/global_neg2.py; O=${O:-/tmp/c441h}; mkdir -p $O
og(){ python tools/mesh_gen/s4_orient_ghost.py $1 /tmp/q85/v85/Idle --mask-dir $M --parts tails_mass --dump --json $O/$2.json >/dev/null 2>&1; }
cp /tmp/c441/base.json $O/base.json
for MO in noise1 noise2 noise3 brightm4 gamma105 sat95 blur06 jpeg85 resize90 resize95 mixed; do for S in 3 4 5; do
 [ $S != 3 ] && [ ${MO#noise} = $MO ] && [ $MO != mixed ] && continue
 python $G $R/layers_final $O/L $MO --seed $S; og $O/L g.$MO.$S; rm -rf $O/L; done; done
for N in 1 2 3 5; do for MO in "band --rot 90" "band --rot 45" "band --rot 30" "noise --sigma 3" "noise --sigma 6" "none"; do for S in 5 6 7 8 9; do
 [ "$MO" = none ] && [ $S -gt 5 ] && continue
 t=n$N.$(echo $MO|tr -d ' -').$S
 python $I $R/layers_final $M $O/L --part tails_mass --mode $MO --n $N --seed $S >/dev/null; og $O/L $t; rm -rf $O/L; done; done; done
echo done
