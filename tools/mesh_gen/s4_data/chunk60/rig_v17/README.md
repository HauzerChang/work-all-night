# rig_v17(chunk 354)— rest_head 下緣轉零骨鏈 mesh + 右前髮右/左緣對齊下層權重場
- 起因:AC11c 普查 Head_Tilt 最大可修切線 **rest_head/rest_torso y=188**(11.5px,(352–371,188) 右側長髮直切),也是 v16 hair_fr/rest_head 4.4 的守恆下限。
- 修法(只改 cfg,layers/rest 沿用 rig_v15;rest_head 是 region,用 chain 機制就能轉 mesh,不必改 `split_with_head`):
  - **rest_head 零骨鏈**:anchor head,anchor2 chest 線 (330,188)-(380,188) s55(s40 AC8 1.63 ❌)。
  - **hair_front_right** 跟著對齊:加 chest 線 (348,188)-(380,188) s55(右緣 x=351 下段與 rest_head 同一 chest 場);原下緣斜線 chest strength 0.5→0.3(保擺幅);加 earrings 線 x=326 y150–182 s25 strength 0.85(左緣直切在耳墜層之上)。
- 輪次:r1 s40 → r2 s55(rest_head 對 0.03 ✅,但 hfr/rest_head 4.5 換方向錯位)→ r3 hfr 加同場 chest 線 → r4 斜線 0.3 → r5–r7 縮帶(擺幅↑但 slip↑)→ r8–r13 耳墜線 → **final = r14**。
- 一鍵:`EVAL_ARGS=... bash tools/mesh_gen/s4_data/chunk60/rig_v17/run.sh final <spine-webgl.js> <work> <anim> <N>`(參數同 rig_v15/16;run.sh 的 AC8 已加 rest_head/hair_front_*)。
- 目視:`eval/neck_hair_v16_vs_final.png`(上 v16、下 final;Head_Tilt f07/f09/f19/f22)。
