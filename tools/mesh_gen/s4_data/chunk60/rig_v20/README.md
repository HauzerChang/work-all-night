# rig_v20(chunk 357)— 框裁誤歸屬像素依色改歸(AC11c 連續邊大項)
- 起因:v19 AC11c 剩餘大項 `hair_main|tails_mass`(Tail_Swish slip 112)、`sash_train|tails_mass`(14)。目視 = **SAM split box 把鄰件一角框進本件**:
  hair_main 含粉色尾尖一角(y=328 橫切;尾巴擺走時尾尖一塊留在頭髮上)、hair_main 含左袖右半(x=174 縱切)、sash 布角在 x=129 左側歸 tails_mass。
- 新工具 `tools/mesh_gen/s4_color_reassign.py`:ROI 內 from 件像素依原圖色分類(pink / sat / grabcut / ref / gap)、只取與 to 件連通者,搬到 to 件(原圖 RGB、α=255);
  `--inpaint N`:from 件被搬走處用 from 自身剩餘像素 Telea 補(含 1px 反鋸齒環),**下層件被搬走時必開**,否則擺開成洞。
- layers_final = `build.sh`(基底 rig_v18/layers_final):r1 尾尖 645px、r2 袖右半 437px(GrabCut far40,限袖口上方;far60 / 無 y 限制會吞大腿皮膚)、r5 布角 757px + inpaint。
- cfg_final = rig_v19 cfg_final 換 layers(錨、alpha_bleed 不變)。
- 一鍵:`EVAL_ARGS=... bash tools/mesh_gen/s4_data/chunk60/rig_v20/run.sh final <spine-webgl.js> <work> <anim> <N>`(同 v19 run.sh)。
- 目視:`eval/tip_sash_v19_vs_v20r3.png`(r3 布角左側有洞 → r5 修)、`eval/tip_idle_f06_v19_v20_setup.png`、`eval/arm_sway_f19_v19_vs_r2.png`。
