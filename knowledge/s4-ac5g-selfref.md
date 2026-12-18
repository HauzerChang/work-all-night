# S4 — (i2g) AC5g 塊召回:非 V 方向參照 self-ref(chunk 438)

## 問題
AC5g(方向場異常閘)只能判「離本件 V 近、V 期望場單向」的曝光 H tile。v85 tails_mass 曝光 H 233 tile:ok 149、**noref 30、lowR 35**、lowcoh 19。
noref/lowR 有主方向但沒有可信參照 → 注入塊落在那裡就漏(chunk424 塊召回 90° ~0.6)。

## 試過
| 案 | 結果 |
|---|---|
| shape prior:α 距離場梯度方向(毛流沿剪影) | V null p50 33° / **p95 86.6°**(tails 九尾團塊,剪影不決定毛流)→ 無用;boot 35.8° 但 boot 盲 tile 只有 4 |
| **self-ref dex 18**:本件全 α(V∪H)tile 場 σ24、排除 d<18 | V null p95 33°(≈ tier-1);盲 65 → 可判 51;v85 旗標 5(lim 5.1,**0 餘裕**) |
| self-ref dex 30 / 36 / 48 | thr 38–50,v85 旗標 9–12 → 過鬆/假陽 |
| self-ref + 一次重加權(截斷 30/45/60°) | 盲 tile 全可判(65)但 v85 旗標 11–12 —— lowR 區**本來就多向**,截斷只挑一個主模態 → 負結果 |

## 校準(v85 layers + v85 曝光 masks;紋理改動不影響幾何曝光,只影響 baked 歸因;3 seed 平均)
| 注入(tails_mass,24px 塊) | tier-1 | self | **聯集** |
|---|---|---|---|
| band 旋轉 90° | 0.68 | 0.32 | **0.88** |
| 45° | 0.60 | 0.23 | **0.72** |
| 30° | 0.52 | 0.20 | **0.60** |
| 雜訊 σ3 / σ6(負) | 0.04 | 0.08 | 0.11 |
| 原樣(負) | 0 | 0 | 0 |
- 聯集在正對照每案多 ~1.7–2 個塊外新旗標(注入塊污染鄰 tile 的 self 參照),負對照 0。
- boot_right:v85 曝光 masks 下沒有 cov≥0.8 的 24px 注入位置(n/a);盲 tile 只 4 個,self 無增益。
- **歷史版**(v85 masks):self 旗標 v71 9 / v73 7 / v74 5 / v78 6 / v83 5 / v85 5 —— 與 tier-1 品質史同向(真訊號)。

## 決策
- `s4_orient_ghost.py --self-ref 18` **只報告**(`parts.*.self`、top-level `self_pass/self_sum_flag/self_judged`;刻意不用 `AC` 前綴,`s4_gate_table` 不會收)。
  預設 0 → 輸出與舊版 bit-exact(v85 已驗)。
- **不進 all4**:v85 在 self 子閘 0 餘裕(5/51 vs lim .102),雜訊注入 4/6 就翻紅;v78 6 也會紅。當閘用會是「任何擾動都紅」。
- 用法:新 rig 想看盲區時跑 `--self-ref 18`,**比 REF 版 self 旗標數**(增加 ≥2 → 目視),不看絕對 pass。
- v85 的 5 個 self 旗標:3 個連塊在紗袖下毛流轉向處(目視像天然多向)、2 個在髮/袖下深處 → ambiguous,不動 rig。
- `--self-robust`(重加權)留作研究,預設 0。

## 下一步候選
- 塊召回剩下的盲:lowcoh(定義上看不到旋轉)+ 0.2–0.4 的 30–45° 漏 —— 再往上需要不同判據(例:HF 能量方向譜而非單一主方向)。
- 若要讓 self 能當閘:需要「相對 REF」語義(新旗標數),而 gate_table 只收 bool;可另寫 delta 型檢查。
