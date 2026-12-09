# S4:閘表盲點 —— stdout-only 布林閘會讓回歸靜默(chunk382)

## 事件
- chunk379 起用 `s4_gate_table.py` 比「布林閘全表」防回歸,它只收 eval json 裡 `AC*` 的 bool。
- run.sh 的 AC12g / AC12g_r 是 `s4_foreign_island.py --dry` 印 moved_px 後,由管線 python 組出 `{"AC12g": moved_px<=4}` **印到 stdout**;report json 只有 moved_px。
- 結果:v41(`s4_wrong_top_fix` 多層清除)產生 38 個異件碎塊(149px),AC12g 從 v41 到 v43 一直 ❌,三個 chunk 都報「閘全表 0 回歸」。這是第二次「未記錄回歸」(第一次 chunk378 AC12d)。

## 規則
1. **每個閘的布林必須寫進 json**(工具加 `--gate-key`/輸出 `AC*` 欄),不要只在 stdout 組。
2. 新版後除了閘表,**用 log 掃 stdout 的 `AC* true/false` key 集合 ⊆ 閘表 key 集合**(chunk382 腳本:grep log → 比 `gates()` leaf key)。
3. 清除型修補(wrong_top_fix、hidden 清除)會把件切碎 → 修完要跑 AC12g(碎塊)不動點。

## 修法要點
- `s4_foreign_island` 單 pass 內互搬衝突(上件碎塊清掉後另一件碎塊又合成到同像素)→ pass 間重建 + 重渲 setup slots,至 0(149→10→2→0)。
- setup 會變(碎塊在 v43 是 α≈196 半透明渲染 → 255),判讀用 RGB vs 原圖 ΔE(23.9→16.1),非逐位元同。
- 綠底 α 合成會把渲染 α 假象顯成綠細線(chunk379),目視比較用 RGB(α>0 視為不透明)。
