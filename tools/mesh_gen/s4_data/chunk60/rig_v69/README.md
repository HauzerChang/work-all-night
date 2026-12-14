# rig_v69(chunk415)— ✅ final(取代 rig_v68)

綁定 / 曲線 / 時窗 = rig_v68;layers = v68 + (i8) hair_main 孤島 #4(v68 標號,9px,canvas ~(235,379),髮梢斷出的暗細段)
以 `s4_island_reassign.py` 改歸屬到 skirt(skirt 該處 α==255 → setup 合成逐位元同)。重現:`bash rig_v69/build.sh`。

| | v68 | v69 |
|---|---|---|
| speck ΔE(`s4_speck_contrast.py`,I/HT/A/S) | 8.9/8.9/13.3/10.3 | 8.6/8.7/7.8/7.9 |
| floating / holes(足跡內) | 0 / 0 | 0 / 0 |
| AC-fp(4 動畫 + Arm/Swish 4× 密) | — | a_out 0、u_new_out 0 ✅ |
| AC5t_r | .093/.077/.064/.045 | 同 |
| AC5w sum | 297 | 298(worst 12 不變) |
| AC3d dense core | — | 同 REF(worst_inc 0) |

`gate_table_v68_v69.json`:**370 共同項 0 回歸**;5 項「improve」(Arm/Swish AC3d、Swish AC14u/AC14d)= v68 原本對 v67 REF 的已裁決 fail,REF 換成 v68 後自然轉綠,非真改善。AC1m / AC1m_r ✅。
未採:島 #2(5px @273,196 → choker)speck 3.9→3.9 中性,不動。

⚠️ 本版起 `s4_rig_build_v2.py` 找不到 curve_tools 會直接失敗(見 `knowledge/s4-env-curve-tools-drift.md`)。
