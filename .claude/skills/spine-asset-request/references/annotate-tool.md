# 結構標記工具（PNG 上畫彩色線，人和 AI 用圖溝通）

程式：`assets/annotate/`（`server.py`、`index.html`、`sketch.py`）。純本機，圖不外傳，只綁 127.0.0.1。

## 啟動
```
python assets/annotate/server.py 8770 --root <專案資料夾>
```
（或環境變數 `ANNOTATE_ROOT`；不給就用目前工作目錄。）在 Claude 桌面版就把它寫進專案 `.claude/launch.json`，用瀏覽器面板 `preview_start` 開 http://localhost:8770。
資料存在 `<專案>/annotate_data/<key>/`；key ＝ 圖片相對路徑把 `/` 換成 `__`、去副檔名（`Symbol_M4.png` → `Symbol_M4`）。

## 介面功能（給負責人員）
- 上方：選圖下拉（列出專案內所有 PNG/JPG/WebP；外部圖片直接拖進畫面會轉 PNG 存進 `annotate_data/upload_*`）、符合視窗、縮放比例、底色（棋盤/灰/白/黑）、復原、重做、清空、☰ 面板、**送給 Claude**。
- 工具列：自由線 B、折線 L（逐點點擊，雙擊或 Enter 完成）、箭頭 A、區塊 P（逐點圈、半透明填色）、框 R、圈 O、文字 T、擦除 E（點一下刪整筆）、移動 H；8 色（數字鍵 1–8）、粗細、填色透明度。
- 畫面：滾輪縮放、右鍵或空白鍵拖曳平移、F 符合視窗；左下即時顯示**原圖像素座標**。
- 面板（☰ 開，✕ 收合或 Esc）：每個顏色寫「代表什麼」、整體說明、Claude 草圖（虛線，可調透明度、開關、「複製到我的圖層」直接改）、我的圖層開關、送出紀錄（點一下載回）、圖片透明度、操作說明。
- 換圖、重新整理不會丟：每張圖的標記與顏色意義存在瀏覽器 localStorage。
- 網址參數：`?img=<相對路徑>` 直接開某張圖；`&embed=1` 精簡介面（嵌進動態規劃看板用，看板經 `window.annotApi` 疊草圖，見 planning-board.md）。

## 送出後的檔案（給 Claude 讀）
`latest_user.json`（也有 `<時間>_user.json` 歷史）：
```json
{"image": "Symbol_M4.png", "width": 1108, "height": 1111, "time": "...",
 "note": "黃色折線 是倒牙的尖端邊界\n綠色圓圈是轉動支點",
 "legend": {"#ffe14d": {"name": "黃", "meaning": "倒牙尖端"}},
 "strokes": [{"type": "line|pen|arrow|poly|rect|ellipse|text", "color": "#ffe14d", "width": 2,
              "points": [[330, 764.8], [367, 715.2], [357.6, 773.6]], "fillA": 0.25, "text": ""}]}
```
座標一律是原圖像素。另有 `latest_user_overlay.png`（只有標記、透明底）與 `latest_user_composite.png`（疊在圖上）。
讀法：`from sketch import read_user; read_user('Symbol_M4.png')`。

## Claude 畫草圖
```python
import sys; sys.path.insert(0, '<skill>/assets/annotate')
import sketch; sketch.set_root('<專案資料夾>')
sketch.write_sketch('Symbol_M4.png', strokes, message='給負責人員的說明', crop=[x0, y0, x1, y1])
```
- 寫入 `claude_latest.json`，頁面每 3 秒輪詢，**以虛線疊在「Claude 圖層」**，說明顯示在面板；同時輸出 `claude_latest.png`（可裁切）傳到對話。
- strokes 格式同上，可加 `label`（畫在第一點旁）。
- 常用畫法：部件外框＝`poly` 低填色；支點＝小 `ellipse`；動作方向＝`arrow`；兩種理解＝兩組不同顏色（例：青＝張開、紫＝咬合）。

## 用法守則
- 結構、形狀、位置、轉動方式說不清楚時，**先畫在圖上**再問，不要用文字描述讓對方想像。
- 一次把所有疑問放進同一張圖（見 collaboration.md 的結構確認單），不要一題一題問。
- 讀到使用者標記後，**先把我的理解畫回去**（例：依支點畫出張開/咬合兩個狀態），對方點頭再動手。
- 標記轉成切件：使用者的折線／區塊直接變成 `seeds.json` 的 `force` 多邊形（`tag` 寫來源，例 `user12/03`）；支點圈中心寫進 `geo.py` 的 `PIVOT`。
- M4 實例：倒牙結構文字溝通 5 次仍改錯，改用本工具後一次標對（黃折線＝倒牙尖端邊界、綠圈＝轉動支點）。
