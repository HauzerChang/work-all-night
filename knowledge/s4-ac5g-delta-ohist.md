# S4 — (i2i) AC5g 相對 REF delta + 方向直方圖距離(chunk 439)

## 問題
chunk438 self-ref 在 v85 子閘 0 餘裕 → 絕對 pass 不能當閘。STATE 候選:(a) delta 型(比 REF 新旗標數);(b) 多峰方向譜補 lowcoh 盲 + 30–45° 漏。

## 工具
- `tools/mesh_gen/s4_self_delta.py <ref_og> <new_og> [--oh REF_OH NEW_OH] [--k 1] [--tol 12]`:新 self 旗標 = 離 REF 任一 self 旗標 Chebyshev > 12px;`--oh` 另比直方圖旗標。top-level `AC5g_sd`(兩者新旗標皆 < k)、`sum_new`、`oh_new`。
- `tools/mesh_gen/s4_orient_hist.py <layers> <maskdir>`(預設 `--ref all --dex 30 --nb 12`,tails_mass):tile 直方圖 = |∇L| 加權倍角方向 12 桶(15°/桶),參照 = 本件全 α tile 直方圖高斯 σ24 平均(排除 d<30),距離 = 1 − Σmin(h,h_ref);null = V tile → thr p95(v85 .551)。**全部 233 曝光 H tile 都可判**(tier-1 149 + self 51)。

## 診斷(r2):為何小注入 tier-1 / self 都漏
1. 24px 帶旋轉塊常把 tile coh 壓到 <.35 → `lowcoh`,單主方向判據定義上看不見。
2. 塊與 12px tile 不對齊 → 部分覆蓋 tile 的 Δθ 被原紋理稀釋(注入後 d 0.7–8°)。
3. seed 3 落在 v85 本來就 self 旗標的 (156,360) 紗袖下 → delta 依定義吸收(REF 已旗標處不可再判)。

## 校準
**塊召回(n=8 塊 × 5 seeds,v85 layers + v85 bc 遮罩)**
| 注入 | tier-1 | self | oh(all,30,12) | 舊聯集 | **新聯集** | 塊外新旗標/run 舊→新 |
|---|---|---|---|---|---|---|
| 帶旋轉 90° | .63 | .24 | .44 | .80 | **.88** | 2.8→3.0 |
| 45° | .54 | .17 | .27 | .63 | **.71** | 3.0→3.2 |
| 30° | .46 | .12 | .29 | .51 | **.63** | 2.6→2.6 |
| 雜訊 σ3 / σ6(負) | .05/.12 | .05/.05 | 0/0 | .10/.17 | .10/.17 | 0/.4 = |
| 原樣(負) | 0 | 0 | 0 | 0 | 0 | 0 |
- 參數掃:all/18/12 新聯集 .85/.68/.61 但塊外 +1.2–1.8;all/18/18 較差;v/18/12 雜訊 +.05 → 選 **all/30/12**。dex 18 與 24 等價(排除同一組鄰 tile)。

**rig 級小注入(n=1–3 × 5 seeds;REF = 未注入 v85)**
- 負對照(雜訊 σ3/σ6、原樣)45 例:self delta k=1 **0** 紅、oh delta k=1 **0** 紅;(對照:tier-1 AC5g 自己 2/45 被雜訊翻紅 —— v85 0 餘裕)。
- tier-1 綠的正對照 17 例:self∪oh delta 救回 **2/17**(n1 30° s0 靠 oh;n2 90° s1 兩者都中)。k=2 救回 0。
- 歷史版(v85 遮罩)oh 旗標:v71 26 / v73 23 / v74 22 / v78 20 / v83 21 / v85 21 —— 與品質史同向。

## 決策
- **只報告,不進 all4**:乾淨(0/45 誤紅)但救回率低(.12),當閘幾乎不增加保護;當「看這裡」的提示有用。
- 新 rig 用法:`s4_orient_ghost --self-ref 18` + `s4_orient_hist` 新舊各跑一次 → `s4_self_delta REF NEW --oh REF_OH NEW_OH`;`AC5g_sd` 紅 → 目視 `self` / `oh_tiles` 座標,不是擋版。
- 剩下的盲:落在 REF 已旗標處的塊(delta 本質)、部分覆蓋稀釋。再往上要「逐像素」而非 tile 判據,或塊對齊多尺度 tile(T=12 + 偏移 6 的第二格網)—— 留候選。
