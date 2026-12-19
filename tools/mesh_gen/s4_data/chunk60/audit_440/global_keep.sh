# chunk440 r6:全件無害擾動,保留 og/oh(all-tiles)→ /tmp/c440k/g.<mode>.<seed>/(sel 為空)
D=tools/mesh_gen/s4_data/chunk60/rig_v85; M=/tmp/q85/v85/bc; A4=tools/mesh_gen/s4_data/chunk60/audit_440; O=${O:-/tmp/c440k}; mkdir -p $O
for MO in noise1 noise2 noise3 bright4 gamma95 blur05 blur07 jpeg90 jpeg80 sat5; do for S in 0 1 2; do
 [ $S != 0 ] && [ ${MO#noise} = $MO ] && continue
 W=$O/g.$MO.$S; mkdir -p $W; python $A4/global_neg.py $D/layers_final $W/L ${MO} --seed $S
 python tools/mesh_gen/s4_orient_ghost.py $W/L /tmp/q85/v85/Idle --mask-dir $M --parts tails_mass --self-ref 18 --json $W/og.json >/dev/null 2>&1
 python tools/mesh_gen/s4_orient_hist.py $W/L $M --all-tiles --json $W/oh_g0.json >/dev/null; rm -rf $W/L; done; done
