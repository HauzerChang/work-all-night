# rig_v70(chunk416)— ✅ final(取代 rig_v69)

綁定 / 曲線 / 時窗 = rig_v69;layers = v69 + (i9) 全件小島掃描(`s4_island_scan.py`)找到的 **hair_under3a/3b/3c 8 個懸浮小島(209px)清 α**
—— Tail_Swish 中浮在深藍背景上的淺紫碎屑(底墊件切圖殘渣)。setup 全被前件蓋(cov 1.0)→ setup 合成 0px。重現:`bash rig_v70/build.sh`。

| | v69 | v70 |
|---|---|---|
| speck ΔE(Swish,`s4_speck_contrast --src`)3c / 3b / 3a | 24.8 / 8.2 / 7.3 | 0.2 / 0.0 / 背景 |
| AC5t_r | .093/.077/.064/.045 | 同 |
| setup 合成 diff | — | 0px |
| AC-fp(多 src 聯集,4 動畫 + Swish 4× 密) | — | a_out 0、u_new_out 0 ✅(正對照 a_out 37613) |
| AC1m / AC1m_r | ✅ | ✅ |

`gate_table_v69_v70.json`:374 共同項,4 項 Tail_Swish 原始回歸(AC14u、AC14d×2、AC3g)→ `gate_adjudication_416.json` 全裁決為碎屑移除本身 / close 重分類 → **0 真回歸**。
未採:3b#1/#2(粉尾暗口袋內的碎片塞子,清掉口袋變大,`audit_416/cmp_v69_c1.png`)、3a#2/#3(setup 部分可見)。
