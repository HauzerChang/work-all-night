# S4 — AC5r 小件合池(AC5r_small,chunk 426 (i2h))

## 問題
AC5r(`s4_ridge_ghost`,貼蓋件輪廓 Γ 細線閘)每件需 n_test ≥5 個 24px 測試 tile,v75 只有 boot_right / tails_mass 可判。
加 T=12/16 **不夠**:小件 Γ 本身只有 59–172 px,且 H 帶在四動畫幾乎不曝光(okH t∈[0,7) ≥70% 砍到 0–3 tile)。

## 曝光覆蓋(先量再做)
Γ 旁 H 帶 t∈[0,2] 的曝光像素(v75):tails 75.1%、boot_right 8.6%,其餘 10 小件合計 **16.3%**
(choker 3.2、hand_left 2.4、leg_right 2.2、hair_front_right 2.0、hair_main 1.8、skirt 1.3、hfl/sleeve 1.1、earrings 1.0、fox_ears 0.2)。
→ 小件風險面積小但非 0,值得一個低成本合池判定。

## 方法
- 小件(主判 n_test<5)用 **T=12、minpx 3、曝光窗 t∈[0,3) ≥67%** 重算;各件仍用自己的 V 平移 null。
- 合池:rate = Σflag/Σtile ≤ max(.10, 3×tile 加權 null 率, 1.01/n) ∧ **單件旗標 ≤1 tile** ∧ 單件群 ≤2。
- v75:7 件 22 tile 可判(hair_main / earrings / fox_ears 仍 0 tile = 曝光窗內無 Γ)。

## 校準(v75,合池)
| null 百分位 | on+4 | on−4 | on±8 | edge(原圖蓋件輪廓烤入 t0–.5) | off4±(位置負) | vcopy 4 案 | noise 9 案 |
|---|---|---|---|---|---|---|---|
| p99 | 0 ✅漏 | 1 ✅漏 | 4/8 ❌抓 | — | 0 | ✅ | 0 |
| **p97(採用)** | 1 漏 | 4 ❌抓 | 6/9 ❌抓 | **7/22 ❌抓** | 0 | ✅(0 誤報) | 0 |
| p95 | 1 | 6 | 11/10 | — | 0 | **2 案誤報** | 1 flag |
- p97 = 敏感度/特異度膝點;p95 開始 vcopy 誤報。
- 偵測下限 ≈ ΔL* 4–8(暗件);**髮件 thr .28–.35、skirt .49**:天然髮絲/褶紋對比本身就這麼高 → 同等對比的幽靈線也被紋理遮蔽(感知上也較不顯眼),不硬拉。
- 真渲染 v71–v75 小件合池 **0/22 旗標**(無誤報);大件結果逐位元不變(v71 ❌、v72–v75 ✅)。
- 限制:小件**沒有真實正例**(只合成 on± 與 edge);boot_right 的 edge 案 0 = v75 已被 seam_line_fix 抹平、原圖 boot_left 輪廓在暗皮革上對比低。

## 接法
`s4_ac5r_gate.sh` 預設 `--pool-small --pool-pct ${AC5R_POOL_PCT:-97}` → json 頂層新增 `AC5r_small`(gate_table 自動收)。+~1.5 秒。
