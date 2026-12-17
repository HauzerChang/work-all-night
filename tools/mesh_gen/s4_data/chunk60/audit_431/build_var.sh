#!/bin/bash
# chunk429 rig_v78 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v78/build.sh [out] [work]
# = rig_v77/layers_final(chunk428 V/H 細縫線稿重歸屬)+ (i2d3):
#   (1) s4_pinhole_reown skirt:3px 封閉針孔 (250,372) 歸 skirt(畫到 skirt 為止的合成色)—— 它是 tails 在 skirt 下 (241–260,337–375) 唯一 V,
#       讓 AC5w ring 參照縮到 3 個暗線稿像素 → AC5w_p40 438;歸屬後 25(v76 34)。
#   (2) quick 四動畫渲染取曝光(RIGD=rig_v76 綁定同)→ s4_flat_patch --fallback knn 平塊遮罩
#   (3) tails_mass 平塊(限 x170–240,y250–306;深 H 距 V 90–128px,knn 參照 E≈14)s4_hf_inject --split 16 --ow 20 --gain 1.6 → AC5p_knn 615→439(= v76)
#   (4) skirt 平塊(chunk428 後 tile 9→10 觸發 rate 規則)s4_hf_inject --split 12 → 0 flat tile
#   (3)(4) 皆 s4_hidden_merge --opaque 250(只收 setup 被蓋 H)→ setup 合成 0px。
#   棄:s4_mimic_fill TELEA(p40 316)、s4_weird_recolor 固定環/gate 環色域投影(r4 過閘但把塊拉向 3 個暗像素 = 變暗,目視否決)。
# chunk431 (i7) 變體:HFA/SKA env 覆寫 hf_inject 參數;W 內已有 L1+quick 曝光則重用
set -e; D=tools/mesh_gen/s4_data/chunk60; O=$1; W=$2; HFA=${HFA:---split 16 --ow 20 --gain 1.6}; SKA=${SKA:---split 12}; export NODE_PATH=$(npm root -g)
T=$W/t; mkdir -p $T; L1=$T/L1
if [ ! -f $W/q/Arm_Sway/spine/jiuwei.json ]; then
python tools/mesh_gen/s4_pinhole_reown.py $D/rig_v77/layers_final $L1 --parts skirt
Q=$W RIGD=$D/rig_v76 bash $D/rig_v76/quick_ac5t.sh $L1 q >/dev/null
fi
Wq=$W/q; C=$Wq/expc_ac5w
ORD=$(python -c "import json;print(','.join(s['name'] for s in json.load(open('$Wq/Arm_Sway/spine/jiuwei.json'))['slots']))")
MG="--opaque 250 --setup-slots $Wq/Arm_Sway/fr/slots --order $ORD"
python - <<PY
import sys,argparse,json,tempfile,numpy as np; sys.path.insert(0,'tools/mesh_gen'); import s4_weird_fill as wf
m=json.load(open('$L1/manifest.json')); A=argparse.Namespace(layers='$L1',work='$Wq',anims=['Idle','Head_Tilt','Arm_Sway','Tail_Swish'],exp_cache='$C')
for s in ['tails_mass','skirt']:
    _,_,hid,_,cnt=wf.slot_data(A,next(p for p in m['parts'] if p['id']==s),None,tempfile.mkdtemp()); np.savez_compressed('$T/hid_%s.npz'%s,hidden=hid,exposed=cnt>0)
PY
python tools/mesh_gen/s4_flat_patch.py $L1 $Wq --exp-cache $C --slots tails_mass --fallback knn --mask-dir $T/m0 >/dev/null
python -c "
import cv2,numpy as np
m=cv2.imread('$T/m0/tails_mass.png',0); r=np.zeros_like(m); r[250:306,170:240]=1; cv2.imwrite('$T/m0_blob.png',m*r)"
python tools/mesh_gen/s4_hf_inject.py $L1 tails_mass $T/m0_blob.png $T/tails.png --exp-cache $C $HFA >/dev/null
rm -rf $T/L2 $O; python tools/mesh_gen/s4_hidden_merge.py $L1 $T/hid_tails_mass.npz $T/tails.png $T/L2 --slot tails_mass $MG
python tools/mesh_gen/s4_flat_patch.py $T/L2 $Wq --exp-cache $C --slots skirt --fallback knn --mask-dir $T/ms >/dev/null
python tools/mesh_gen/s4_hf_inject.py $T/L2 skirt $T/ms/skirt.png $T/skirt.png --exp-cache $C $SKA >/dev/null
python tools/mesh_gen/s4_hidden_merge.py $T/L2 $T/hid_skirt.npz $T/skirt.png $O --slot skirt $MG
#   (5) chunk429 r8:全閘 AC12g 5px>4(hfr crack_reown 留 head/hfr 碎塊 @(322–324,183–184))→ 該 4 位置 head/hfr 還原 v76 值(setup 不變)
python $D/rig_v78/revert_px.py $O
