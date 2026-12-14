# rig_v68(chunk413)— ⚠️ 候選,未出版(final 仍 = rig_v67)

綁定 / 曲線 / 時窗 = rig_v67;layers = v67 + hair_main 底緣 3 個碎屑孤島(#4/#5/#6,25px,canvas (40–63,320–330))
以 `s4_island_reassign.py` 改歸屬到 tails_mass(tails 該處 α 全 255 → setup 合成逐位元同)。重現:`bash rig_v68/build.sh`(逐位元同)。

| | v67 | v68 |
|---|---|---|
| setup 合成差 | — | **0px** |
| AC5t_r(I/HT/A/S) | .093/.077/.064/.045 | 同 |
| AC1m / AC1b / AC1bo / AC1f | ✅ | ✅(同) |
| 碎屑懸浮在背景口袋上(px·幀,`s4_debris_hole_check` 足跡內) | 35/49/72/263 | 0 |
| **AC3p HT core_sum** | 138 ✅ | 148 ❌ |
| **AC3d worst_inc**(Arm / Swish 4× 密) | 0 / 0 | 58 ❌ / 28 ❌ |
| **AC14u hair_under Swish sum** / AC14d | 4319 ✅ | 4734 ❌ |

`gate_table_v67_v68.json`:**374 共同項 6 回歸**。原因:碎屑在動畫中正好「塞住」髮|尾背景口袋(原圖口袋是暗背景,暗碎屑≈原圖觀感);
移走後口袋 core 變大 + hair_under 外露增加。→ 不出版。下一步候選:改歸屬同時把島色複製進 hair_under 同位置(口袋仍由跟頭髮走的暗底墊塞住)。
