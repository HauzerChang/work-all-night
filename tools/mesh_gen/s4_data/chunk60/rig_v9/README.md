# rig_v9(chunk 346)— 第四支動畫 Arm_Sway + AC10 幽靈複本閘 + rest 去重
- `cfg_final.json`(= a5)= rig_v8 final + extra anim `Arm_Sway`(arm_l 6°/hand_l 8°/sleeve 鏈 [4,5.5];**右臂只 Idle 幅 1.5°/2°**:右袖未切件,chunk288 使用者裁示放棄)
  + `rest_fg` = `rest_fg_b2.png`(rest 底墊中「前件原圖複本」深 >2px 且與 rest 自身可見色異質(ΔE>25)者 TELEA 去重 7622 px;setup 位元相同)。
- 重產 rest:`python tools/mesh_gen/s4_ghost_mark.py --layers tools/mesh_gen/s4_data/chunk60/rig_v8/layers --rest tools/mesh_gen/s4_data/chunk60/rig_v8/rest_fg.png --foreign 25 --band 2 --dedup __rest__ --dedup-out-rest <out>`
- 一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v9/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle/Swish/Head_Tilt 同 rig_v8 參數)
- AC10:`GHOST_ARGS="--foreign 25 --band 2" bash tools/mesh_gen/s4_data/chunk60/rig_v9/ghost.sh final <rt> <work> <anim> <frames>`
- 輪次:a1(右臂 5°:手/吊牌重影、y=520 水平切)、a2(右臂降幅)、a3(去重 band 6:指甲仍雙)、a4(band 2:指甲雙消失)、a5 final(袖鏈降幅 AC8 ✅)、a6(更小幅對照)。
  cfg_a3 的 band6 rest 已刪(只留紀錄)。eval/:各輪 report、ghost_v8/v9 比較、目視裁切圖。
