# 新使用者上手（第一次用，或要教同事時看這份）

這個 skill 幫你把一張 symbol／角色圖做成 Spine 3.8 動畫：判斷素材夠不夠 → 拆件（有美術分層 PSD 就直接用）→ 補被遮住的地方（CPU 或 GPT）→ 綁骨、做動作 → 自動驗收 → 交付 spine 三檔＋分層 PSD。
人只在三個關卡介入（結構確認、動態審核、交付驗收），都在本機網頁「動態規劃看板」上點選完成。

## 1. 拿到 skill（三選一）
| 方式 | 做法 | 在 Claude Code 裡的名稱 |
|---|---|---|
| claude.ai 分享 | 擁有者在 claude.ai 的 skill 設定按分享（同組織內；有沒有分享按鈕看方案） | `anthropic-skills:spine-asset-request` |
| GitHub | `HauzerChang/work-all-night` 分支 `claude/spine-s4-inpainting` 的 `.claude/skills/spine-asset-request/` 複製到 `~/.claude/skills/` | `spine-asset-request` |
| zip | 擁有者打包整個 skill 資料夾（最外層是 `spine-asset-request/SKILL.md`），在 claude.ai「Customize → Skills」上傳 | `anthropic-skills:spine-asset-request` |

兩種名稱同時存在時內容可能不同步：留一份當主要版本就好。

### 不能安裝時（共用帳號、沒有權限）
skill 只是一個資料夾（說明文件＋腳本）；「安裝」只多了「Claude 自動知道它、遇到相關需求自己載入」。不安裝也能用，能力一樣。
**前提：要用他電腦上的 Claude Code**。在 claude.ai 網頁對話上傳 zip，AI 只讀得懂流程與知識；標記工具、看板、渲染驗收、bridge 都是本機程式，網頁對話跑不了。

| 做法 | 怎麼做 | 會不會自動觸發 |
|---|---|---|
| ① 放進專案的 skill 資料夾（建議） | zip 解壓成 `<專案>/.claude/skills/spine-asset-request/SKILL.md` | 會：Claude Code 當成這個專案的 skill 載入，通常不需要帳號權限 |
| ② 放任何地方＋專案 `CLAUDE.md` 指過去 | 解壓到例如 `<專案>/tools/spine-asset-request/`，在 `<專案>/CLAUDE.md` 加一行：「做 spine 動畫、切圖補圖時，先讀 `tools/spine-asset-request/SKILL.md`，照它的流程和工具做。」 | 每次開新對話都會讀到 CLAUDE.md；① 被公司設定擋掉時用這個 |
| ③ 每次開場直接講 | 「先讀 `<路徑>/spine-asset-request/SKILL.md`，照這個 skill 幫我做 Symbol_X 的 win 動畫。」 | 不會，每個新對話都要講 |

- 文件裡的 `<skill>` 就是解壓後的 `spine-asset-request/` 資料夾；腳本都用自己的位置找相鄰檔案，放哪裡都能跑（2026-12-04 實測：解壓到任意資料夾，環境檢查、標記工具、看板、`bridge_ctl.py` 都正常）。
- 出新版要重新解壓覆蓋。專案是 git repo 的話，①、② 會把 skill 一起放進版本控制（要不要提交自己決定）。
- 共用帳號：claude.ai 上的對話紀錄共用的人都看得到，不要貼機密。
- GPT 生圖走的是那台電腦上登入的 **Codex 帳號**，跟 Claude 帳號無關，費用算在那個 Codex 帳號；只用 CPU 補圖就不需要 Codex。

## 2. 環境（第一次）
**要在 Windows 的 Claude Code 跑**（桌面版 Code 分頁或終端機）。claude.ai 的 Chat／Cowork 只能讀文件，跑不了本機工具。

先跑一次檢查（只看不裝）：
```
python <skill>/assets/check_env.py <專案資料夾>
```
| 項目 | 用途 | 沒有會怎樣 |
|---|---|---|
| Python 3.8+ | 結構標記工具、動態規劃看板、`bridge_ctl.py`（只用標準函式庫） | 什麼都不能跑 |
| `opencv-python-headless numpy scipy pillow psd-tools` | 拆件、綁骨、驗收腳本 | 不能做；建議裝在專案 `.venv` |
| Node＋Playwright（＋`npx playwright install chromium`） | 渲染驗收（`render.js`） | 不能自動驗收，只能目視 |
| `ag-psd`（把 `assets/m4_reference/psd/` 複製到專案 `scripts/psd/` 再 `npm ci`） | 輸出分層 PSD | 只是少交付一個 PSD |
| spine-ai-editor skill | 檢查動作曲線（`motion_metric.py`） | 跳過「曲線不煞車」一項 |
| Codex（本人安裝、`codex login`） | GPT 補圖（bridge，見 `bridge-setup.md`） | 只能用 CPU 補圖 |
| 公司帳號 | 線上 spine 檢視器（見 `preview-and-viewer.md`） | 改用看板或預覽頁看 |

Python／Node 套件可以請 Claude 代裝；**Codex 的安裝與登入、網站登入要本人做**。

## 3. 開始一個圖示
1. 開一個專案資料夾，放 symbol 原圖（PNG）；有美術拆好的分層 PSD 也一起放（品質最好也最快）。
2. 用 Claude Code 開這個資料夾，直接講需求：
   - 「幫 Symbol_X 做 win 動畫的 spine，0.8 秒」
   - 「我有美術拆好的 PSD，幫我綁骨做 spine」
   - 「這隻角色想做眨眼和點頭，看素材夠不夠」
3. Claude 先**一次問完**：有沒有分層 PSD、動畫名稱／長度／節奏、能不能出格、盤面縮放、預覽勾不勾預乘 Alpha、補圖用 CPU 還是 GPT、交付哪些檔。
4. **關卡 1 結構確認**：Claude 開看板（`http://localhost:8770/board?name=<看板>`），左邊圖上已有 Claude 畫的部件草稿和問題卡。
   你在錯的地方直接畫正確的（線、區塊、圈），每個顏色寫代表什麼，按「送給 Claude」，再回對話說「回覆好了」。
5. Claude 做、自己驗收，把候選版本放上看板。**關卡 2 動態審核**：中間看動態、切版本，右邊選選項、批准或要改；哪一幀哪裡不對就用「📌 釘留言」點在畫面上。
6. **關卡 3 交付驗收**：批准後 Claude 才把檔案換進 `output/`，舊版封存。

人要做的就是這三關，每關看完回一句「回覆好了」。M4 實例：5 個關卡、回覆 2 次就交付。

## 4. 工具一覽
| 工具 | 給誰用 | 做什麼 | 怎麼開 |
|---|---|---|---|
| 結構標記工具 | 負責人員＋Claude | PNG 上用 8 色畫線／區塊／箭頭／文字標部件、支點、動作；Claude 的草圖以虛線疊上來 | `http://localhost:8770`（`annotate-tool.md`） |
| 動態規劃看板 | 負責人員 | 圖片／spine 預覽／計畫清單同一頁；選版本、批准、釘留言 | `http://localhost:8770/board?name=<看板>`（`planning-board.md`） |
| Codex bridge | Claude 交任務；使用者開視窗 | 用自己已登入的 Codex 補畫隱藏區 | 雙擊 `codex_bridge.cmd`；`bridge_ctl.py`（`bridge-setup.md`） |
| 預覽頁／GIF | 任何人 | 單檔可播放預覽頁（雙擊開）、盤面 1x／2x GIF | 隨交付產生（`make_preview.py`、`make_gifs.py`） |
| 線上 spine 檢視器 | 有公司帳號的人 | 逐幀看接縫 | `preview-and-viewer.md` |
| 處理腳本 | Claude | 美術 PSD 綁骨、平圖拆件、補圖貼回、渲染驗收、分層 PSD、交叉驗證、找瑕疵 | `assets/m4_reference/README.md` |
| 環境檢查 | 第一次用的人 | 列出缺什麼、怎麼補 | `assets/check_env.py` |

## 5. 先講清楚的限制
- 參考腳本照 M4（機關蛛）的骨架、圖層對應、座標寫的；換圖示 Claude 會照 `assets/m4_reference/README.md` 改常數，**第一次做新形體會比較慢**。
- 標記工具和看板只綁本機（127.0.0.1）：同事連不到你的看板，要在自己電腦開；圖不會外傳。
- 生圖算在開著 bridge 那台電腦登入的 Codex 帳號；每人用自己的 bridge 資料夾，不共用。
- 原圖不存在的視角（轉身、背面）做不出來，要美術補圖或改動作設計。
- 「預覽不勾預乘 Alpha」是 1070s 的規定；別的專案第一天先問。

## 6. 常見問題
| 狀況 | 處理 |
|---|---|
| 8770 已被占用 | 標記工具可能已經開著（直接開網址）；要另開就換埠：`server.py 8771 --root <專案>` |
| 看板上看不到 Claude 剛更新的內容 | 頁面每 3 秒自動更新；還是沒有就重新整理 |
| 送出標記後 Claude 沒動作 | 網頁不會通知 Claude，回對話說「回覆好了」 |
| 渲染說找不到 Playwright／瀏覽器 | 專案裡 `npm i -D playwright && npx playwright install chromium`，或設 `PLAYWRIGHT_PATH` |
| bridge 任務一直不動 | `bridge_ctl.py status <資料夾>`；常見是視窗沒開、Codex 沒登入（`bridge-setup.md` 常見問題） |
| 在 claude.ai Chat／Cowork 裡叫不動工具 | 那裡沒有本機 shell；改用 Claude Code |
| 共用帳號、沒權限安裝 skill | 不用安裝：照第 1 節「不能安裝時」解壓到專案裡用 |

## 給 Claude：新使用者第一次開工時
1. 跑 `check_env.py <專案>`，把缺的列給對方；Python／Node 套件問過後可代裝，Codex 與登入請本人做。
2. 在桌面版就把標記工具寫進專案 `.claude/launch.json`，用瀏覽器面板 `preview_start` 開：
   ```json
   {"name": "annotate", "runtimeExecutable": "<python>",
    "runtimeArgs": ["<skill>/assets/annotate/server.py", "8770", "--root", "<專案>"], "port": 8770}
   ```
3. 照 SKILL.md 第 0 步一次問完偏好，再開看板關卡 1；**不替對方在看板上作答或批准**。
4. 對方不熟流程時，在看板 `message` 寫一句「這一關要你做什麼、做完回對話說『回覆好了』」。
