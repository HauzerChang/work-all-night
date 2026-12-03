# 預覽、渲染驗收、線上檢視器（兩條路線共用）

## 規定
- 預覽一律**不勾預乘 Alpha**（1070s 的 sp.Skeleton `premultipliedAlpha = false`）。勾了會在部件邊緣出現亮邊／方塊，不是素材問題。
- atlas 仍要做「預乘後縮圖再還原、透明區只留 2px 自身色、其餘 RGB 清 0」（`build_rig.prep_region`），避免任何一種設定下出現殘色。
- 單位＝盤面 1x px（M4：原圖 ×0.0891），原點＝格中心；`--unit 1.0` 是開發版（原圖單位，量測用）。

## 本機渲染驗收（每輪必跑，再給人看）
```
node scripts/render.js <spine資料夾> <frames輸出> 24 win 0.5        # PER_SLOT=1 另輸出每個 slot 單獨渲染（接縫閘要用）
python scripts/eval_rig.py <frames輸出> ../Symbol_M4.png               # report.json、sheet.png（縫＝洋紅）、GIF
python scripts/motion_metric.py <skeleton.json> win                    # 曲線：同方向中間 key 不煞車
```
- `render.js`：Playwright Chromium＋`harness.html`＋同資料夾 `spine-webgl-3.8.js`，逐幀透明底 PNG＋`measure.json`（骨骼世界座標）。至少 24 幀（6 幀時 eval 會出錯）。
- 閘門（`eval_rig.py`）：

| 閘 | 門檻 | 說明 |
|---|---|---|
| AC1 首尾＝靜態圖 | 色差 ≤6、IoU ≥0.97 | setup、第 0 幀、最後一幀對原圖，切狀態不跳 |
| AC3s 接縫 | 每幀 ≤60px、最大連通 <25 | 基準剪影**先套 body 當下變換**；只算貼身區（核心層／殼／頭外擴 6px）；只算「靜止時底下有身體」的位置 |
| AC4 看得見 | 盤面 1x：轉動件尖端 ≥5、爪尖 ≥4、撐起 ≥3 | 有 `X_claw` 骨就量爪骨；轉動件量 `fang_X_tip` |
| 不出格 | 格內 ±65px（盤面 1x） | |
| 高潮早 | 轉動件全開 ≤0.35s | |
| 尖端不交叉 | 兩尖最近距離 >0 | M4 最近 23.7px |
| 曲線 | 同方向中間 key 不煞車 | S4 的 stall_frac 不適用有刻意停頓的 win |

- 對照組（改評估器時要跑）：動畫全歸零＝0；頭位移 25px＋拿掉核心層＝必須擋下。
- **盲點**：腳根被拉離殼緣時，核心暗層／墊底會填在後面，畫面是暗色不是透明，AC3s 量不到（只反映在 `leg_separation_px`）→ 腳根附近要逐幀目視。
- 找瑕疵：`slotmap.py`（某幀某區最上層是哪個 slot）、`hole_probe.py`（縫的位置與周圍 slot）、`seamview.py`（指定幀接縫放大）、`sheet.py`（關鍵幀拼圖）、`zoom.py`／`gridcrop.py`（帶座標格的放大裁切，描多邊形用）。
- 交付版 vs 開發版：交付檔實際渲染和開發版平均差要很小（M4：1.10）。

## 給人看的預覽
- **動態規劃看板**（首選）：`/board?name=<看板>` 中欄就是 spine 播放器（版本切換、拍點、逐幀、釘留言、預乘開關預設照 `plan.spine.pma`），見 `planning-board.md`。
- `make_preview.py <spine資料夾> <out.html>`：單檔可播放預覽頁（內嵌 spine-webgl＋三檔），雙擊即開，可隨交付。
- `make_gifs.py`：盤面 1x／2x GIF（交付檔渲染，前後各停 0.5s）＋放大檢視 GIF＋關鍵幀 PNG。

## 線上檢視器（lula spine-viewer，Momodrop）
網址 `https://drop.synthra.net/p/spine-viewer/latest/`。站台走 Cloudflare Access，**使用者本人用公司 Google 帳號登入**（不能代填；約 24 小時過期）。
內建瀏覽器沒有上傳檔案工具，改用本機 CORS 伺服器餵檔：
1. `python scripts/cors_server.py 8766 <spine資料夾>`（只綁 127.0.0.1；可寫進 `.claude/launch.json`）。
2. 在檢視器頁面 JS 裡 fetch 三個檔 → 做成 `File`（設 `_relpath`）→ 呼叫頁面全域 `handleFiles(files)`；同路徑重載＝原地更新圖層。
3. 先確認 `$('pma')` 沒勾。
4. 定格擷取：`playing=false`、`active.state.tracks[0].trackTime=t`、`active.state.apply(active.skeleton)`，自己 `renderer.drawSkeleton` 到固定尺寸畫布再 `toDataURL`
   （面板寬度變動會改畫布大小）；`cors_server.py` 的 `POST /save/<名稱>.png` 收圖存檔。
5. 頁面全域還有 `layers`、`active`、`camX/camY/camZoom`、`$('speed')`、`fitView()`。
M4 在這裡抓到本機驗收沒抓到的：勾預乘時的亮邊、R1 分割錯造成的白尖角＋暗青方塊、嘴腔凸包直邊暗板。

## 接進遊戲（1070s／Cocos）
Win 節點放 sp.Skeleton，`premultipliedAlpha = false`，動畫名 `win`（程式先播 `win`，找不到 `win_loop` 就停在最後一幀＝靜態圖）。
動作不出格就可留在有遮罩的格子容器內。新版靜態圖交來要和第一幀對齊（改 `geo.py` 的 `OX, OY` 與 `--unit` 重建）。
