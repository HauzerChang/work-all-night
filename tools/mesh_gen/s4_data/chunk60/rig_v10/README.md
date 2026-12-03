# rig_v10(chunk 347)— 獨立前件強制去重(吊牌/右手)+ AC10t + 袖區下緣權重漸變(y=520 直切線)
- `cfg_final.json`(= b5)= rig_v9 final +
  - `rest_fg` = `rest_fg_fd2.png`:rig_v9 rest 中吊牌(band 0)/右手(band 0)下方全部換成 rest 自身可見紋理(exemplar patch 9 + EM 3,win 30);α 與可見像素位元相同。
    重產:`python tools/mesh_gen/s4_force_dedup.py --layers tools/mesh_gen/s4_data/chunk60/rig_v8/layers --rest tools/mesh_gen/s4_data/chunk60/rig_v9/rest_fg_b2.png --front tag_pendant:0,hand_right:0 --patch 9 --em 3 --win 30 --out-rest <out>`
  - chain `rest_sleeve_r`:anchor `tails_r`(y=520 線)→ `arm_r`,s_scale 80(袖區下緣 80px 內權重漸變;rot/phase 照 arm_r 原參數,Arm_Sway 用 chain_rot −1.5)。
- 一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v10/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(其他動畫參數同 rig_v8;run.sh 尾端加跑 AC11h `s4_hcut_step.py`)
- AC10t:`bash tools/mesh_gen/s4_data/chunk60/rig_v10/ghost_t.sh <cfg.json> <rt> <work> <anim> <frames>`(正對照 rig_v9/cfg_final.json)
- 輪次:b1(強制去重 tag:0/hand:2)、b2(hand:0 + EM)、b3(袖區下緣 alpha 羽化 —— 棄:headless 透明 FBO α=a²+(1−a) 假帶)、
  b4(沿袖襬底逐列切 —— 棄:階梯邊、AC3s_c 2→11)、**b5 final**(下緣權重漸變 s_scale 80)、b5w(s_scale 140 對照,等效)。
- eval/:各輪 report、`ac10t/`、`hcut_*.json`、目視比較圖(tag_v9_vs_b1、hand_b1_vs_b2、hcut_*)。
