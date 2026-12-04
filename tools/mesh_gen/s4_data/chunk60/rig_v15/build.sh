#!/bin/bash
# chunk352 rig_v15 重現:bash tools/mesh_gen/s4_data/chunk60/rig_v15/build.sh <spine-webgl.js> <work>
# rig_v14 layers + rig_v10 rest → (1) GrabCut 認領右手漏切指尖 → (2) render Arm_Sway 取 rest_tails_r 曝光圖 → zone(hand_right 外擴 12)
# → (3) patch_fill(EM3+Poisson、ring 2、zone_alpha)併回 rest → (4) render → 指縫(內部暗塊)轉 rest → (5) rest α 細縫補實。最後比 md5。
set -e; RT=$1; T=$2; D=tools/mesh_gen/s4_data/chunk60; V=$D/rig_v15; mkdir -p $T; P=tools/mesh_gen
python $P/s4_grabcut_claim.py --layers $D/rig_v14/layers_final --out $T/La --front hand_right --src assets/jiuwei_yanlian_char_crop.png --mask-png $T/claim.png
rr() { python -c "import json;c=json.load(open('$D/rig_v14/cfg_final.json'));c['layers']='$1';c['rest_fg']='$2';json.dump(c,open('$3','w'))"; python $P/s4_rig_build_v2.py --cfg $3 --out $4/spine >/dev/null; PER_SLOT=1 node $P/s4_rig_render.js $4/spine $4/fr $RT 24 Arm_Sway >/dev/null; }
rr $T/La $D/rig_v10/rest_fg_fd2.png $T/cfg_a.json $T/a
ALL=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$T/a/spine/jiuwei.json'))['slots']))")
node $P/s4_rig_vertex_dump.js $T/a/spine $T/a/verts_all.json $RT $ALL 24 Arm_Sway >/dev/null
python $P/s4_exposed_hidden.py $T/La $T/a/spine $T/a/verts_all.json $T/a/fr --slot rest_tails_r --setup-slots $T/a/fr/slots --out $T/exp.npz
python $P/s4_rest_part.py $T/La $D/rig_v10/rest_fg_fd2.png $T/a/fr/slots/setup_rest_tails_r.png $T/Lr
python $P/s4_zone_gate.py $T/Lr $T/exp.npz --slot rest_tails_r --front hand_right --dilate 12 --mask-out $T/zone.png >/dev/null
echo '{"flag_tiles": []}' > $T/empty.json
(cd $T && python $OLDPWD/$P/s4_patch_fill.py Lr exp.npz empty.json rtr.png --slot rest_tails_r --target_mask zone.png --src_box 392,515,458,650 --em 3 --win 80 --poisson --ring 2 --zone_alpha 8 --zone_alpha_k 5)
python $P/s4_rest_merge.py $D/rig_v10/rest_fg_fd2.png $T/Lr/99_rest_tails_r.png $T/rtr.png $T/rest_p.png
rr $T/La $T/rest_p.png $T/cfg_c.json $T/c
python $P/s4_halo_transfer.py --layers $T/La --rest $T/rest_p.png --setup-slots $T/c/fr/slots --out-layers $T/Lb --out-rest $T/rest_h.png --front hand_right --order $ALL --interior 15 --ymax 85 --roi 410,525,430,553
python $P/s4_rest_slit_fill.py --rest $T/rest_h.png --out $T/rest_fg_v15.png --front-mask $T/c/fr/slots/setup_hand_right.png
md5sum $T/rest_fg_v15.png $V/rest_fg_v15.png $T/Lb/09_hand_right.png $V/layers_final/09_hand_right.png | awk '{print $1}' | uniq -c
