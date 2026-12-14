# S4 — 異件孤島 / 緣帶清 α = 負結果(chunk 410)

## 問題
chunk409 普查後剩的最大 foreign:leg_left 灰藍孤島(8 連通小塊 209px,`[191,455,15,32]`,曝光加權 5669、全 209px 在 Arm_Sway 露出)。
TELEA 補色只能從島自身取色 → 修不動。假設:島 = 切圖時把遮擋物/底材整塊歸錯件 → 直接清 α,讓底下件露出。

## 工具
- `tools/mesh_gen/s4_island_drop.py <layers> <census_mask_dir> <animdir> <out> [--rim N] [--dry]`
  候選 = 非最大 8 連通塊 <400px、setup 全被 draw-order 前件 α≥250 蓋、底下件 setup α≥250 全墊(under_cov ≥0.98),
  且 (foreign 比 ≥0.5 或 **under_like**:島對底下 setup 合成逐像素 ΔE 均值 dU < 0.8 × 島均色對本件 31px 窗大塊均色 dO)。
  `--rim N`:另清 foreign ∩ 距 α 外緣 ≤N px。
- `tools/mesh_gen/s4_island_drop_calib.py`:under_like 正/負對照(本件被蓋區挖 r4 圓島 + 2px 護城河;負 = 保留本件像素、正 = 底下合成錯位 4px)。
  負誤判 0–1.7%;正召回 tails_mass 0.98、boot_right 0.29、hair_main 0(紋理同材質:逐像素 ΔE 高但均色同 → 判不出)→ **保守偵測器**。
- `tools/mesh_gen/s4_hole_restore.py <ref_layers> <new_layers> <ref_q> <new_q> <out> [--grow g]`:
  **動畫破洞檢查** = 任一動畫任一幀合成 α 比 ref 低 >16(背景露出)px·幀;並把洞附近被改像素還原 ref。

## 結果(quick 四動畫,`audit_410/holes_all.json`)
| 輪 | 內容 | foreign | 新破洞 px·幀(Idle/HT/Arm/Swish) | 判定 |
|---|---|---|---|---|
| r1 | 只清 leg_left 島 209px | — | Arm 53 | 目視:Arm f15/f20 暗島消失(`cmp_leg_island_drop.png`),但有洞 |
| r2 | 判據版:leg_left 209 + belt 85 | 771→709 | 7/19/70/28 | setup 0px、AC5t_r 不變、AC5s flag 31→27;**有洞 ❌** |
| r3 | r2 + rim 2px(全件) | 580 | 462/1072/1050/825 | AC5t_r 0.093→0.105 ❌(tails 緣) |
| r4 | r2 + rim(tails 除外) | 606 | 342/819/854/640 | AC5t_r 0.093/0.076/0.063/0.044、AC5s 23;**洞爆 ❌** |
| r5 | r2 + 洞附近還原(grow1) | — | 61/112/327/96 | 島剩碎片,洞反增 ❌ |
| r6/r7 | 只 belt + 還原 | — | 5/10/17/12 → 6/12/14/8 | 殘 x=261 1px 部分 α 擾動(重建 atlas/bleed 次像素)、收益 12 foreign px → 不值得出版 |

## 結論
- **setup 底下件 α≥250 全墊 ≠ 動畫中有墊**:曝光隱藏區正是「上層擺開」的地方,底下件往往也在動。
  leg_left 灰藍島 = 腿與尾/紗之間的**動畫縫隙墊料**(暗色 ≈ 陰影,dU 14 已像底材),不是錯件碎片 → 保留。
- 「foreign」只表示「顏色不在本件調色盤」,**不等於有害**;α 類修補(清 α、剪緣)一律要用渲染幀 α 驗洞。
- 緣帶 foreign(1–2px)清 α 會讓 mesh/atlas 邊界變 → 大量次像素破洞;緣帶色問題只能改色不改 α。
- final 仍 = **rig_v65**。可重用:`s4_hole_restore.py` 的破洞統計可當任何改 α 修補的秒級前置閘(quick_ac5t 後跑,目標 0)。
