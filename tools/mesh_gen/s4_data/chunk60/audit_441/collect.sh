# chunk441 (i2k):tier-1 AC5g 相對 REF 校準資料收集 —— 每案 tails_mass 的 orient_ghost --dump(all_tiles Δθ)
#  負:全件無害擾動 16 例(audit_440/global_neg.py)、n1–3 雜訊/原樣 30 例;正:n1–3/n8 band 90/45/30 × 5 seeds;歷史 v71/v73(v85 bc 遮罩,幾何同)
D=tools/mesh_gen/s4_data/chunk60; R=$D/rig_v85; M=/tmp/q85/v85/bc; I=$D/audit_424/inject.py; G=$D/audit_440/global_neg.py; O=${O:-/tmp/c441}; mkdir -p $O
og(){ python tools/mesh_gen/s4_orient_ghost.py $1 /tmp/q85/v85/Idle --mask-dir $M --parts tails_mass --dump --json $O/$2.json >/dev/null 2>&1; }
og $R/layers_final base
og $D/rig_v71/layers_final v71; og $D/rig_v73/layers_final v73; og $D/rig_v74/layers_final v74
for MO in noise1 noise2 noise3 bright4 gamma95 blur05 blur07 jpeg90 jpeg80 sat5; do for S in 0 1 2; do
 [ $S != 0 ] && [ ${MO#noise} = $MO ] && continue
 python $G $R/layers_final $O/L $MO --seed $S; og $O/L g.$MO.$S; rm -rf $O/L; done; done
for N in 1 2 3 8; do for MO in "band --rot 90" "band --rot 45" "band --rot 30" "noise --sigma 3" "noise --sigma 6" "none"; do for S in 0 1 2 3 4; do
 [ $N = 8 ] && [ "${MO#band}" = "$MO" ] && [ $S -gt 1 ] && continue
 t=n$N.$(echo $MO|tr -d ' -').$S
 python $I $R/layers_final $M $O/L --part tails_mass --mode $MO --n $N --seed $S >/dev/null; og $O/L $t; rm -rf $O/L; done; done; done
echo done
