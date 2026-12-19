# chunk441 r3:全件 dump(REF = audit_441/ac5g_v85_dump.json)× boot_right 全件擾動 / 注入 → s4_ac5g_rel
D=tools/mesh_gen/s4_data/chunk60; R=$D/rig_v85; A=$D/audit_441; M=/tmp/q85/v85/bc; I=$D/audit_424/inject.py; O=${O:-/tmp/c441a}; mkdir -p $O
og(){ python tools/mesh_gen/s4_orient_ghost.py $1 /tmp/q85/v85/Idle --mask-dir $M --dump --json $O/$2.json >/dev/null 2>&1; }
rr(){ echo "$1 $(python tools/mesh_gen/s4_ac5g_rel.py $A/ac5g_v85_dump.json $O/$1.json | cut -c1-200)"; }
for P in boot_right tails_mass; do for MO in noise1 noise2 noise3 blur05 blur07 jpeg80 jpeg85 resize90 resize95 mixed bright4 gamma105 sat95; do for S in 0 1; do
 [ $S = 1 ] && [ ${MO#noise} = $MO ] && [ $MO != mixed ] && continue
 python $A/global_neg2.py $R/layers_final $O/L $MO --seed $S --part $P; og $O/L $P.g.$MO.$S; rr $P.g.$MO.$S; rm -rf $O/L; done; done; done
for MO in "band --rot 90" "band --rot 45" "noise --sigma 6" "none"; do for N in 1 2; do for S in 0 1 2; do
 t=boot_right.n$N.$(echo $MO|tr -d ' -').$S
 python $I $R/layers_final $M $O/L --part boot_right --mode $MO --n $N --B 16 --seed $S >/dev/null 2>&1 || { echo "$t inject-fail"; continue; }; og $O/L $t; rr $t; rm -rf $O/L; done; done; done
