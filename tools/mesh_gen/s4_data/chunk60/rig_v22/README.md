# rig_v22(chunk 359)— 左臂整條歸 sleeve_left(肩/臂環/上臂袖原在 hair_main)
- 查因:AC11c 最大項 sleeve_left|tails_mass(Swish slip 83、x=173–183 縱縫)不是「袖右半漏切」而是 **hair_main 含整條左上臂**
  (裸肩 y190–235、紅臂環 y235–290、半透明上臂袖 y290–490;全綁頭/髮骨)。袖 x≈174 縱切,中間 1–3px 露出 tails_mass 上畫的袖紋 → 尾巴一擺縫裡的袖紋跟尾巴走。
- layers(`build.sh`,基底 rig_v21/layers_final):
  1. `s4_color_reassign.py --rule lab`(新):Lab L>150 或 b*>−12 = 臂;藍紫髮、**近黑中性(max<85、chroma<28,對齊 AC12d)**留 hair_main。肩段 ROI 只用暖色 b*>−5、上限 y=186(否則吃亮髮絲/頸)。
  2. `s4_gap_absorb.py`(新):袖 close9 新增且無上層蓋的夾縫 → 袖(原圖 RGB);tails_mass 該處以 x−14 平移自身毛紋重補(`--lower-shift`;Telea 糊 → AC5h Er 0.93 ❌);`--no-dark`。
  3. `s4_underlay.py --fill-all --solid 14 --feather 8`(新旗標):hair_main 被搬走處底墊 `hair_under2`(sleeve_left 之下、綁 hair_main)。
- cfg_final:sleeve_left `anchor2` 前置 **arm_l 點集(搬入像素 4px 格點,s70)** + **chest 點集(x≥256 肩頸交界,s30)**,原 hand_l 腕線最後。
  (未加時:搬入區距袖錨線 >120px → 全 sl_tip 布料權重,f00 肩就錯位 ~10px;s25 fold 2/shear 3.0,s45 shear 1.61,s70 ✅)
- 閘修正:`s4_rig_seam_carry.py` 底墊別名改 `_under\d*$`(否則 hair_under→hair_under2 互指,Swish 天然縫 20→72 誤留;v21 重算不變 21)。
- 結果(vs v21,四動畫):sleeve_left|tails_mass slip 11.8/83.0/11.8/36.5 → **0(該對消失)**;AC11c n_fail 13/13/15/14 → 13/13/15/13;
  AC9c(REF=v21)四動畫 ✅;AC3s_c 1/21/1/1 → 0/20/0/0;AC8 sleeve ✅(Arm 1.28→1.33);AC12d sleeve 0/0/0/2 → 0/0/0/1;AC9r 同;setup 對原圖誤差 69.088→69.084(改動 329 px 皆趨近原圖)。
- ⚠️ 已知未過:**AC13f** 14/18/16/17 → 19/**21**/19/**21**(門檻 20;--no-dark 留下的袖內 α=0 針孔,4 px;r9 補針孔 → AC12d 56 ❌、r10 預擴色無效)。
  **AC5h(Idle/Head_Tilt 名目 ❌)**:zone 內細線像素 7→7、9→11,但自校門檻 line_hi 0.0026→0.0020、0.0032→0.0019(負對照取樣的可見 tails 不再含那條袖紋縫)且 zone 縮小;v21 zone 套 v22 門檻同樣 ❌ → 屬閘校準漂移,需改絕對/固定門檻。
- 目視:`eval/cmp_v21_v22_swish_f13_arm_f19.png`(上:Swish f13 v21|v22 袖側縱縫消失;下:Arm f19 肩/臂環隨臂)、`eval/hair_main_shoulder_band_v21.png`、`eval/r3_arm_f06_f23.png`。
- 一鍵:`REF=<v21 final 同動畫 fr> EVAL_ARGS=... bash tools/mesh_gen/s4_data/chunk60/rig_v22/run.sh final <spine-webgl.js> <work> <anim> <N>`。
