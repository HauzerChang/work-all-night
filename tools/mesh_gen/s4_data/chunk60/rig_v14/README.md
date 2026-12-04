# rig_v14(chunk 351)— 袖(sleeve_left)外緣暗暈轉移 + AC12d 攜帶暗邊閘
- 問題:Arm_Sway f17/f19 袖口上方一條垂直暗條、f06 粉尾上緣黑帶。查因:**不是**後件補圖 —— sleeve_left 切件外緣夾帶原圖暗髮影/暗縫
  (α=255 近黑中性),袖擺動時被帶進亮毛區。AC5h(後件 zone)、AC5t 都量不到前件自身。
- 新閘 **AC12d** `tools/mesh_gen/s4_dark_carry.py`:前件為最上層 ∧ 近黑中性(Y<70、chroma<28)∧ setup 同位置亮(Y≥110),open3 後每幀 ≤40。
  校準:v13 sleeve 388(正);hand_left 21、sash_train 9(負)。不適用本身就暗的件(hair_main 336 是頭髮本色)。
- 修法 `tools/mesh_gen/s4_halo_transfer.py`(halo = 觸外緣的暗中性帶,band 10、Y<110):
  setup 時被上層(hair_main)蓋住者 → 只刪不抄(1597);可見者 → RGB 抄進 setup 下方最上層不透明件(tails_mass 1108、leg_left 54);
  下方是 hand_left 者 → **留在袖**(袖口內陰影,983 含 keep-mask);`--fringe 3` α<160 暗灰邊刪;
  `--keep-mask keep_swish_seam.png`(Tail_Swish 手/大腿間縫底墊,231 px)留。
- `layers_final` = `build.sh` 從 rig_v13/layers_final 重現(md5 一致)。rest_fg 不變(仍 rig_v10/rest_fg_fd2.png)。setup 改變 16 px(>8)。
- 目視:`eval/sleeve_halo_v13_vs_final.png`(上 v13、下 final;Arm_Sway setup/f06/f17/f19)。run.sh 尾端加 AC12d。
