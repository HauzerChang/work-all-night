#!/bin/bash
# chunk433 rig_v81 layers:bash tools/mesh_gen/s4_data/chunk60/rig_v81/build.sh [out]
# = rig_v80/layers_final + setup 可見 ≥4px 封閉孔(audit_433/seam_judge.py + 目視 crop 裁定為切割殘孔)歸前件(合成色,setup 0px)。
#   sash_train 5 孔 41px(孔色≈本件 dF 0.7–4.8)、sleeve_left (140,393)(dF 4 vs dB 21.5)、
#   sleeve (184,452) r3 排除:全閘 AC1f ❌(原圖該處是被移除的白髮絲,歸 sleeve 後成為本件 self_edit ΔE 62;v80 時透出的是 manifest 外的 rest_* 層)、
#   hand_left (178,457)/(179,459):位於原圖白髮絲被移除的重設計區(orig 不適用),setup 看是本件淺色外輪廓上的暗點 → 殘孔。
#   sleeve_left 其餘孔(AC12v 帶 (100–159,344–365) 24px 參照環內 + ≤3px 散點)仍排除(chunk432 參照飢餓)。
D=tools/mesh_gen/s4_data/chunk60
SX="140,359;158,364;159,365;84,366;168,367;164,368;167,368;157,436;181,474;150,495;184,452"
python tools/mesh_gen/s4_pinhole_reown.py $D/rig_v80/layers_final ${1:-$D/rig_v81/layers_final} --parts sash_train,sleeve_left,hand_left --visible-only --max 40 --exclude "$SX"
# z=0 底墊件(hair_under/hair_under2/pocket_under)在 Spine 真實畫序是**最後面**(slot 0–3),但 s4_crack_reown_fix.order()(−z 排序)把它們畫在最前
#   → chunk432 誤把它們的孔當 setup 可見並填入前件合成色(9px)。v81 不收 hair_under2,並把這三件還原成 rig_v79 版本。
for f in 19_hair_under.png 20_hair_under2.png 21_pocket_under.png; do cp $D/rig_v79/layers_final/$f ${1:-$D/rig_v81/layers_final}/$f; done
