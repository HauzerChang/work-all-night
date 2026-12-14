# rig_v66(chunk411)— 異件孤島「改色不改 α」

綁定 / 曲線 / 時窗 = rig_v65;layers = v65 + 2 個異件孤島以 `s4_island_recolor.py` 改色(α 逐位元不變):
- leg_left 灰藍島 `[191,455,15,32]` 209px(chunk410 證實是動畫縫隙墊料,清 α 會破洞)
- hair_front_left 島 `[262,193,10,6]` 35px(AC5x 最大擬態塊)
- belt 島 `[257,339,5,23]`:曝光時底下件不墊 → 無樣本 → 自動 SKIP
目標色 = 四動畫曝光幀「底下件合成」Lab 樣本的 Weiszfeld 幾何中位(座標碼 tag 渲染定位,不需 mesh 反解)。
重現:`bash rig_v66/build.sh`(已驗證逐位元同)。

## 量化
| | v65 | **v66** |
|---|---|---|
| leg_left 島曝光 ΔE vs 底下合成(all / Arm / Swish) | 24.2 / 16.8 / 52.1 | **17.7 / 10.7 / 43.6** |
| hair_front_left 島曝光 ΔE(all / HT) | 32.3 / 43.0 | **20.9 / 33.3** |
| AC5x worst_blob / sum_mimic_exp | 33(hfl)/ 1011 | **27(tails)/ 981** |
| AC5s n_flag_abs | 31 | **30** |
| AC5t_r(I/HT/A/S) | .093/.077/.064/.045 | 同 |
| 動畫破洞 px·幀 / setup 合成差 | — | **0 / 0px** |
全閘 **374 共同項 0 回歸**(`gate_table_v65_v66.json`);AC1m/AC1m_r ✅;AC3d worst_inc 0。目視 `audit_411/cmp_*_island_recolor.png`(上 v65、中 v66、下 tag 定位)。

## 重現全閘
`rig_v65/all4.sh final <rt> /tmp/w65 /tmp/none`(事後 `git checkout -- rig_v65/eval`)→ `rig_v66/all4.sh final <rt> /tmp/w66 /tmp/w65`(本 chunk 實測兩版合計 ~35 分)→ `rig_v65/ac1m.sh … /tmp/w65/final <rt>` → `rig_v66/ac1m.sh rig_v66/cfg_final.json /tmp/w66/final <rt> /tmp/w65/final` → cp ac1m.json → `s4_gate_table.py rig_v65/eval/final rig_v66/eval/final`。
