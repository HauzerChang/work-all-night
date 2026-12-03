#!/bin/bash
# rig_v7(chunk344)orphan claim 重現:bash tools/mesh_gen/s4_data/chunk60/rig_v7/claim.sh <round r1..r5> <out_layers_dir>
# r1 border0.7 / r2 border0.99 / r3 環須全為 setup 可見(舊版,現由 --vis_min 1.0 近似)/ r4 border0.99 vis_min0.25(tails)/ r5 = r4 + 其他 9 件(final = rig_v7/layers)
set -e; R=$1; O=$2; S=tools/mesh_gen/s4_data/chunk60/rig_v6/layers; C="python tools/mesh_gen/s4_orphan_claim.py"; X="--src assets/jiuwei_yanlian_char_crop.png"
case $R in
 r1) $C $S $O $X --border 0.7 --vis_min 0;; r2) $C $S $O $X --border 0.99 --vis_min 0;; r3) $C $S $O $X --border 0.99 --vis_min 1.0;;
 r4) $C $S $O $X --border 0.99 --vis_min 0.25;;
 r5) $C $S $O $X --border 0.99 --vis_min 0.25; mv $O/orphan_claim_report.json $O/orphan_claim_tails_mass.json; rm -f $O/orphan_claim_mask.npy
     for s in head fox_ears hair_main sleeve_left hand_left sash_train leg_left boot_left boot_right; do $C $O $O $X --border 0.99 --vis_min 0.25 --slot $s >/dev/null; mv $O/orphan_claim_report.json $O/orphan_claim_$s.json; rm -f $O/orphan_claim_mask.npy; done;;
esac
