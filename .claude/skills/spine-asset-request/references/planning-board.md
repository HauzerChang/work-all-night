# 動態規劃看板（三個人工關卡放在同一個畫面）

程式：`assets/annotate/`（和結構標記工具同一個伺服器）＋ `board.html`、`board.py`、`vendor/spine-webgl-3.8.js`。
網址：`http://localhost:8770/board?name=<看板名>`。純本機。

## 畫面
- **上方**：標題、待回覆數、Claude 更新時間、「Claude 說明」（看板訊息，`plan.message`）。
- **① 圖片／結構**（左）：嵌入結構標記工具。負責人員可直接畫線、送給 Claude；計畫項目的「在圖上看」會把該項的草圖疊上來（實線，Claude 圖層暫時隱藏），「清除標示」拿掉。
- **② 動態預覽**（中）：spine 3.8 播放；版本下拉（`plan.spine.versions`）；時間軸上有拍點（`beats`）、spine 事件（♪）、留言（紅點）；暫停／逐幀；速度、整格／放大／特寫、前後停頓、預乘 Alpha（預設照 `plan.spine.pma`）、格子框。
  **📌 釘留言**：暫停在某一幀、點畫面上的位置、寫一句話 → 存成 `{version, t, x, y, text}`（spine 世界座標）。
- **③ 計畫與批准**（右）：關卡（gate）→ 項目（item）。
  - `check`：批准／要改＋備註
  - `question`：選項卡（可標「建議」；選項可附草圖或 spine 版本，點「看動態」直接切版本）；選了就存
  - `info`：說明
  - 每個關卡有「批准此關卡／退回」＋備註；`focus` 指定的關卡預設展開，已批准的關卡預設收合
- 視窗寬度 < 1100px 時改成分頁（①②③）。

## Claude 端
```python
import sys; sys.path.insert(0, '<skill>/assets/annotate')
import board; board.set_root('<專案>')
board.write_plan('m4', plan)      # 頁面 3 秒內更新，跳「Claude 更新了看板」
board.status('m4')                # 每項狀態、選擇、備註、關卡狀態、釘留言(有 world_to_image 時換成原圖像素)
```
命令列：`python board.py status m4 --root <專案>`、`python board.py set m4 plan.json --root <專案>`。
plan 格式寫在 `board.py` 檔頭；M4 實例：`assets/m4_reference/make_board_m4.py`。
資料：`<專案>/annotate_data/_boards/<name>/plan.json`（Claude 寫）、`responses.json`（負責人員寫）、`log.jsonl`（每次動作一行）。

## 守則
- **Claude 不可替負責人員回答或批准**（含測試）；要測功能就另建測試看板，測完刪除。
- 每個問題都附建議選項與理由；能附 spine 版本或草圖就附（讓對方看了就能選，不用想像）。
- 一個關卡的問題一次放完；回覆後用 `board.status()` 讀，處理完再更新 plan（已處理的項目改 `status: approved` 或移到紀錄）。
- 版本對照：把候選做成不同 spine 版本放進 `versions`（例：倒牙張 14° vs 18°），選項連到版本。
  候選輸出到 `output/board/<版本>/`（交付單位、atlas 照交付設定），不要動 `output/<symbol>/`。
- **交付前開一個交付關卡，批准後才換 `output/`**；舊版搬 `_archive/`，看板 `versions` 改成「正式交付＋對照」。

## M4 實際用法（2026-12-03，看板 `m4`）
| 關卡 | 內容 | 負責人員回覆 |
|---|---|---|
| 1 結構確認 | 部件清單、倒牙結構（已用標記工具確認，留作紀錄）、偏好 | 已批准 |
| 2 動態審核（第 26 輪） | 問題卡「倒牙張開角度」：14°（版本 r26）／18°（版本 r27_18）；整體動作、接縫各一個 check | 選 18°，備註「蓄力時兩牙上移、收尾回位」 |
| 3 交付驗收 | 交付檔 check；問題卡「照美術拆法重做？」 | 選重做 |
| 4 動態審核（美術版） | 問題卡「上移幅度」：22px（版本 art）／40px（版本 art_up40）；AI 墊底 check | 選 22px |
| 5 交付驗收（美術版） | 交付檔 check（批准後才換 output） | 批准 → 換上交付 |
全程負責人員只回兩次「回覆好了」。產生器：`assets/m4_reference/make_board_m4.py`（1–3）、`make_board_m4_art.py`（4–5，讀回覆後把舊關卡標完成再加新關卡）。

## 和結構標記工具的接法
左欄 iframe 開 `/?img=<圖>&embed=1`；看板透過 `window.annotApi` 操作：`open(path)` 換圖、`setExtra(strokes, label)` 疊上計畫項目的草圖（實線，暫時隱藏 Claude 圖層）、`clearExtra()`、`imagePath`。
