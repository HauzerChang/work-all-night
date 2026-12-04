# rig_v16(chunk 353)— 前髮 region 框裁直切轉 weighted mesh
- 起因:AC11c 普查剩餘可修切線 —— hair_front_left/hair_main x=232、hair_front_right/rest_head x=351、hair_front_right/rest_torso 下緣斜切 (330,206)-(352,188)。region 件無法用 anchor2 → 轉 mesh。
- 先做(負結果):`s4_claim_census.py` 漏切普查 —— hand_left 14、sleeve_left 24、tag_pendant 9、earrings 3 px(≤ hand_right 修後負對照 33)→ **無漏切**;fox_ears/hair_front_right 大塊為 GrabCut 吞同色髮(誤報,目視確認耳尖在輪廓內)。
- 修法(只改 cfg,layers/rest 沿用 rig_v15):chains 加兩條 **零骨鏈**(`bones: []` → 全權重 = slot 骨,只靠 anchor2 在切邊漸變):
  - hair_front_left:anchor hair_fl,anchor2 head 線 x=232(s50)。
  - hair_front_right:anchor hair_fr,anchor2 head 線 x=351 y84–186(s50)+ chest 斜線 (330,206)-(352,188)(s50,**strength 0.5**)。
- 輪次:r1 s20(slip 降但 AC8 shear 3.29 ❌)→ r2 下緣改斜線 → r3 s35/s50(s50 AC8 ✅,但右髮尖擺幅剩 18%)→ r4 chest strength 0.7/0.5 → **final = r4k5**。
- 一鍵:`EVAL_ARGS=... bash tools/mesh_gen/s4_data/chunk60/rig_v16/run.sh final <spine-webgl.js> <work> <anim> <N>`(參數同 rig_v15)。
- 目視:`eval/hair_front_v15_vs_final.png`(上 v15、下 final;Head_Tilt f07/f09/f19/f22)。
