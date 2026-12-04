# Codex bridge：本機 GPT 生圖橋接（架設、檢查、交任務、取圖）

檔案都在 `assets/bridge/`，交 skill 給別人時一起帶走；對方照「第一次架」做一次就能用。

## 這是什麼
- Claude 不直接打 OpenAI API（不用 key、不多一份帳單），改用**使用者電腦上已登入的 Codex** 生圖。
- bridge＝一個 PowerShell 常駐迴圈：每 15 秒看 `briefs\todo\` 有沒有任務單，有就呼叫 `codex exec`，
  Codex 用內建生圖工具出圖、存到任務單指定的 `out\...`，任務單再搬到 `done\`（產出檔不存在就搬到 `failed\`）。
- 走檔案約定，所以雲端 session（沒有本機 shell）只要能寫這個資料夾也能用；本機 Claude Code 也走同一套，佇列、平行、紀錄、失敗分流都現成。
- **生圖算在開著 bridge 那台電腦上登入的 Codex 帳號**（費用、額度、使用條款都屬於那個帳號）。每個人用自己的帳號，不共用登入、不共用 bridge 資料夾。

## 檔案
| 檔 | 用途 |
|---|---|
| `codex_bridge.ps1` | 本體。自動找 `codex.exe`、自動挑這個帳號能用的模型、平行執行、腳本更新後自動重啟 |
| `codex_bridge.cmd` | 雙擊啟動；視窗開著＝在跑。停止：關視窗，或在資料夾放一個 `STOP` 檔 |
| `install_autostart.cmd`／`.ps1` | 一次性：Windows 登入時自動啟動（最小化）。`install_autostart.cmd -Remove` 移除 |
| `bridge_config.json` | `parallel`（同時幾張，預設 3）、`interval`（秒）、`effort`、`model`（空＝自動挑）；每輪重讀，改了不用重啟 |
| `briefs/00_style.md` | bridge 每個任務都會叫 Codex 先讀；內附版只有通用規則 |
| `parts_style_template.md` | 拆件補圖的系列規範範本 → 填好存成 bridge 的 `briefs/<代號>_parts_style.md` |
| `bridge_ctl.py` | `find`／`install`／`status`／`start`／`wait`（只用標準函式庫） |

以下 `CTL` 代表 `python <skill>/assets/bridge/bridge_ctl.py`。

## 第一次架（新使用者）
**使用者本人做（Claude 不代做）：**
1. 安裝 Codex：桌面版，或 `npm i -g @openai/codex`（需要 Node）。
2. 登入：`codex login`，用自己的 ChatGPT 帳號；這個帳號的 Codex 要能用內建生圖。

**Claude 做：**
3. `CTL find`：已經有 bridge 就沿用；沒有就**問使用者要放哪**（建議 `~/Desktop/bridge`），再 `CTL install <資料夾>`。
4. `CTL status <資料夾>`：確認找得到 Codex、已登入。
5. 啟動：請使用者雙擊 `codex_bridge.cmd`（視窗保持開著）；或**先問過**再 `CTL start <資料夾>`（開一個新視窗）。
   第一次會挑模型（結果在 `logs/model_choice.txt`），約一到幾分鐘。
6. 想開機自動啟動：請使用者雙擊 `install_autostart.cmd`。
7. `status` 印出「可以交任務」才開始寫任務單。

## 每次開工
`CTL find` → `CTL status <資料夾>`。

| 代號 | 意思 | 處理 |
|---|---|---|
| `RUNNING` | 在跑 | 可以交任務 |
| `STARTING` | 正在挑模型 | 等一兩分鐘再查 |
| `NEVER_STARTED`／`STOPPED` | 沒在跑（視窗關了、有 STOP 檔） | 請使用者雙擊 `codex_bridge.cmd`，或問過後 `CTL start` |
| `ERROR` | 啟動失敗 | 看 `logs/model_choice.txt`、`logs/probe_*.txt`；常見是沒登入或帳號不支援，也可在 `bridge_config.json` 指定 `model` |
| `NOT_INSTALLED`／`OLD_VERSION` | 沒裝／舊版（任務資料夾叫 `queue`） | 換資料夾 `CTL install` |

## 交任務（一張圖一個 `.md`）
1. 素材：`bridge_prep.py ... <bridge資料夾> <record_dir> [task]` 會把 `*_input.png`（零件放洋紅底）、`*_mask.png`、`*_context.png` 寫進 `<bridge>/ref/`。
2. 系列規範：第一次做某個圖示，把 `parts_style_template.md` 填好，存成 `<bridge>/briefs/<代號>_parts_style.md`。
3. 任務單寫進 `<bridge>/briefs/todo/<代號>_<序號>_<部位>.md`（範例：`assets/m4_reference/bridge_briefs/m4_01_mouth.md`）：
   ```
   images: ref/<task>_input.png,ref/<task>_mask.png,ref/<task>_context.png

   # <圖示>：<要補的部位>
   先讀 `briefs/<代號>_parts_style.md`。
   ## 背景      ← 這是哪個零件、哪裡被拿掉、動畫時哪裡會露出
   ## 要做的事  ← 結構講清楚（支點、尖端、有沒有關節），隱藏區「平滑延續、低細節、不新增結構」
   ## 不可變動  ← 遮罩黑區、不要畫回被拿掉的零件、尺寸與背景色
   Save the result as `out/<task>_v1.png`
   ```
   - `images:` 一定要在第一行，路徑相對於 bridge 資料夾。
   - 最後一行 ``Save the result as `out/...` `` 決定成功與否（檔案不存在就進 `failed\`）。
   - `briefs/00_style.md` 若是別的專案的規範（共用 bridge 時常見），任務單要寫「`briefs/00_style.md` 是別的專案，不適用，請忽略」。
4. 送出前先跟使用者說要打幾張（每張算在他的帳號，約 1–2 分鐘一張）。
5. 等結果：`CTL wait <資料夾> <task>`（建議在背景跑）。成功就印出產出檔與 Codex 的回覆；失敗印出 `run.txt` 最後幾行，結束碼 2。
6. 貼回：`bridge_apply.py`（只取遮罩內、量 ECC 漂移、去洋紅溢色），細節見 `flat-decompose-playbook.md` §3。
7. 重做同一個任務：換檔名（`_v2`），不要蓋掉 `out/` 的舊圖，方便比較。

## 注意
- **同一個資料夾只能跑一個 bridge**（兩個會搶同一張任務單）。`CTL start` 會先檢查。
- bridge 會照做任何放進 `todo\` 的任務單（Codex 對 bridge 資料夾有寫入權限）：只在自己電腦跑，不要把資料夾設成網路共用或雲端同步給別人。
- 交 skill 給別人時，給 `assets/bridge/` 的乾淨檔就好；不要把自己的 bridge 資料夾整包給（`out/`、`ref/` 是專案素材，`logs/` 有電腦名稱與帳號可用的模型）。
- 雲端 session（claude.ai／Cowork）沒有本機 shell，`bridge_ctl.py` 不能跑：改讀 `logs/bridge_status.json`（有 BOM，用 utf-8-sig；`time` 在一分鐘內且 `state` 是 idle／running＝在跑），沒在跑就請使用者雙擊啟動。外掛 skill `codex-bridge` 是同一套的雲端版說明。

## 常見問題
| 症狀 | 處理 |
|---|---|
| status：找不到 codex.exe | 請使用者安裝 Codex；npm 版要確認 `codex` 在 PATH |
| 登入：Not logged in | 使用者本人 `codex login` |
| `ERROR`：no model accepted | 看 `logs/probe_*.txt`；沒登入或方案不支援；或在 `bridge_config.json` 填 `model` |
| 任務進 `failed\` 但 exit=0 | Codex 跑完卻沒存到指定路徑 → 看 `logs/<task>.last.txt`（常見：生圖工具不可用、路徑寫錯） |
| 任務一直在 `todo\` | bridge 沒開，或 `parallel` 滿了 |
| 跑了一兩張就停、`bridge_status.json` 的 `time` 不再更新 | 視窗標題是「選取 Codex bridge」＝視窗被點到進了主控台選取模式，輸出卡住整個迴圈停。請使用者在 bridge 視窗按 Esc。2026-12-04 起的版本啟動時會關掉選取模式，不會再發生 |
| 啟動後立刻結束 | 資料夾裡有 `STOP` 檔（`CTL start` 會幫忙刪） |
| 遮罩外被改到 | `bridge_apply.py` 會量 ECC 漂移，異常就停下回報（M4 四次任務遮罩外 0 像素變動，但不保證） |
| 雙擊 `install_autostart.cmd` 沒效果 | 2026-12-03 以前的版本少了引號、其實沒建立捷徑 → 用內附版（`CTL install <資料夾> --force`） |
