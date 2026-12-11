# S4:「同帶參照 → 靜默略過」盲區稽核(chunk392,AC5p)

## 通則(第 5 次同型 miscalibration)
凡是「只拿與查詢同色/同 L 帶的參照像素」且「參照不足就 `return None` 略過」的閘,都會在**擾動越強時越看不到**(召回非單調)。
chunk391 AC5v(暗件紗罩 L 出帶)是第 4 次;chunk392 AC5p 是第 5 次。稽核法:**掃擾動強度,看召回是否單調 + 數真資料 skip/noref 比例**。
→ 每個新閘都要回報 `noref/skip` 計數(本次 AC5p 加 `noref_tiles` / `sum_noref_tiles`)。

## AC5p 的盲區
- 合成平塊(tails_mass,36×36 純色 + δ ΔLab):舊召回 δ16 0.92、δ30 0.33、δ60 0;AC5w 從 δ20 才接手 → 聯集 δ20 0.83。
- **真資料更嚴重**:v52 tails_mass 87/322 曝光 tile noref —— 原因不是色偏(dmin 中位 3),而是 ring 內同色 V <60 個(袖下深處、尾間暗縫)。

## 退路比較
- `all`(ring 全 V 不限色):召回 1.0,但天然 FP 至 0.37 → 暗縫天然平滑被亮毛能量參照判平。**負結果**。
- **`knn`(ring 內色距最近 60 個 V)**:召回全 1.0(δ60 0.92),天然 FP ≤0.037。k 仍由同色天然分布定 → 舊結果不變。
- knn 在 v52 揭露真平塊 795px(袖下右緣灰紫漸層)→ rig_v53 修。

## 修補教訓(s4_hf_inject)
- 大塊整體搜尋位移要求「整塊落在 V 內」→ 大塊(1477px)/V 稀疏處 `src null`。加 `--split 24` 切格 + `--radius 260`。
- split 16 vs 24 都過;選 24(格少 → 接縫少;AC5b/AC5o 0 回歸)。

## 工具
`tools/mesh_gen/s4_ref_skip_audit.py`(色偏掃描,AC5p×AC5w 聯集、skip 率)、`s4_flat_patch.py --fallback none|all|knn`(+`nat_fb_flag` 天然 FP)、`s4_hf_inject.py --split`。
