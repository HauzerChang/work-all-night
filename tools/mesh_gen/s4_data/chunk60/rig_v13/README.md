# rig_v13(chunk 350)— 左手擺開曝光區重補 + AC5h 區域紋理閘
- 問題:Arm_Sway f19/f21 左手擺開後,tails_mass 在手下的隱藏區露出「手形淡粉肉色殘影 + 白色透底邊 + 淡 α 輪廓線」。
  AC5t(16px tile、全件比例)把它稀釋掉而 pass。
- 新閘 **AC5h** `tools/mesh_gen/s4_zone_gate.py`(zone = exposed ∩ 前件(外擴 12)∩ α):Er/line/fgn 以 60 個同形平移負對照定門檻(p5/p95/p95),
  hole = close5 α 凹陷 ≤5。校準:TELEA 30/30 fail Er、注入亮框暗碎 30/30 fail line、負對照 30/30 pass。
- `layers_final/18_tails_mass.png` = rig_v8 layers 的 tails_mass 經
  `s4_patch_fill.py ... --target_mask zone_hand_left_d2.png --em 0 --src_box 20,380,140,620 --win 120 --poisson --ring 2 --zone_alpha 8 --zone_alpha_k 5`
  (gate json 為空 `{"flag_tiles": []}`;exposure 由 rig_v12 final Arm_Sway 渲染算)。其他圖層 = rig_v8/layers 原樣。
- `cfg_final.json` = rig_v12 final,只換 `layers`。run.sh 尾端加 AC5h。
- 目視:`eval/hand_exposure_v12_vs_final.png`(上 v12、下 final;Arm_Sway f00/f19/f21 + Tail_Swish f07)。
