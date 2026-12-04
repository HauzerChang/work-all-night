---
name: spine-asset-request
description: 根據 spine 動畫需求判斷現有素材夠不夠，不夠就做切圖（有美術分層 PSD 直接綁骨；沒有就平圖拆件）與補圖（CPU 底版 → bridge／gpt 生圖），上骨、驗收並交付 spine 三檔＋分層 PSD。內附 Codex bridge（用本機已登入的 Codex 生圖，新使用者照說明自己架）。內含「結構標記工具」（人和 AI 在 PNG 上用彩色線互相標記部件、支點、動作）與「動態規劃看板」（圖片、spine 預覽、計畫清單在同一頁，負責人員批准、選版本、在動態上釘留言）。使用時機：「我想讓角色做XX動作」「素材不夠」「幫我補這塊缺口」「拆圖」「切圖補圖」「做 symbol 的 spine」「美術 PSD 綁骨」「標記結構」「結構標記工具」「用圖確認結構」「規劃看板」「動態規劃」「給負責人員確認」「拿美術的 PSD 驗證」「架 bridge」「bridge 有沒有在跑」「用 GPT／Codex 補圖」「這個 skill 怎麼開始用」「教同事用」「環境檢查」時觸發。
---

# Spine 資產需求驅動切圖／補圖（v3.3，2026-12-04）

> v1/v2：S4 研究排程（GitHub `HauzerChang/work-all-night` 分支 `claude/spine-s4-inpainting`，工具 `tools/mesh_gen/`，知識 `knowledge/s4-*.md`）。
> v3：1070s **Symbol_M4（機關蛛）** 全程實戰——平圖拆件 26 輪 → 美術 PSD 交叉驗證 → 照美術 PSD 重建 6 輪交付；
> 結構標記工具、動態規劃看板（5 個關卡，負責人員共回覆 2 次就批准交付）。v3.1 把以上整理成一條決策流程＋地雷總表。
> v3.2：bridge 內附在 `assets/bridge/`（含 `bridge_ctl.py` 安裝／檢查／等結果），交給別人也能用自己的 Codex 帳號架起來；拿掉寫死的本機路徑。
> v3.3：新使用者上手（`references/getting-started.md`：拿到 skill、環境、怎麼開始、工具一覽、常見問題、沒權限時免安裝用法）＋環境檢查 `assets/check_env.py`。

## 新使用者（第一次在這台電腦用）
1. `python <skill>/assets/check_env.py <專案資料夾>`：列出缺什麼、怎麼補（只看不裝）。
2. 讀 `references/getting-started.md`：開始方式、人要做的三個關卡、工具一覽、限制。
3. 照下方第 0 步開工。要教同事怎麼開始，也是給他 getting-started.md。
4. 沒權限安裝 skill（共用帳號）：不用安裝，zip 解壓到 `<專案>/.claude/skills/` 或用專案 `CLAUDE.md` 指過去即可（getting-started.md「不能安裝時」）；但一定要在 Claude Code 裡用。

## 先讀哪份

| 情況 | 讀 |
|---|---|
| 第一次用、教別人怎麼開始、環境缺東西、沒權限安裝 skill | `references/getting-started.md`＋`assets/check_env.py` |
| 開工、要跟負責人員確認結構／偏好／審核方式 | `references/collaboration.md`（關卡設計、人力預算、M4 實際來回） |
| 要畫圖給人看、或讀人畫的標記 | `references/annotate-tool.md` |
| 要負責人員審結構／動作／交付、選版本 | `references/planning-board.md` |
| **有美術分層 PSD**（首選路線） | `references/artist-psd-rebuild.md`＋`assets/m4_reference/`（`art_layers.py`、`build_rig_art.py`） |
| 只有平圖，要自己拆 | `references/flat-decompose-playbook.md`＋`assets/m4_reference/` |
| 要生圖：第一次架 bridge、確認有沒有在跑、交任務、取圖 | `references/bridge-setup.md`＋`assets/bridge/`（`bridge_ctl.py`） |
| 決定部件怎麼拆、補圖補多少（兩條路線都要） | `references/artist-xval-lessons.md`（美術 house style 與 8 條規則） |
| 預覽、渲染驗收、線上檢視器 | `references/preview-and-viewer.md` |
| 換一個圖示要改哪些常數 | `assets/m4_reference/README.md` |
| S4 研究工具（`tools/mesh_gen/`）、S4 排程紀錄規則 | `references/s4-v2-workflow.md`（v2 原文）＋文末摘要 |

## 決策流程

```
需求＋偏好(第一天收齊) → 關卡1 結構確認 → 選路線 ─┬─ A 美術分層 PSD → 匯出圖層、算關節、綁骨、AI 只墊美術沒畫的縫
                                                  ├─ B 只有平圖 → 切件 → CPU 補墊 → 量露出 → bridge 生圖 → 上骨
                                                  └─ C 平圖但結構複雜 → 先問「能不能請美術拆」（M4：B 走 26 輪、A 只要 6 輪）
            → 自動驗收（不讓人當檢查器）→ 關卡2 動態審核（候選做成版本對照）→ 關卡3 交付驗收 → 批准才換 output、舊版封存
```

### 第 0 步：需求與偏好（一次問完）
（這台電腦第一次用：先跑 `assets/check_env.py <專案>`，缺的列給對方。）
動畫名稱與長度、節奏拍點、能不能出格、盤面縮放（M4：原圖 ×0.0891＝盤面 1x px）、預覽勾不勾預乘 Alpha（1070s：**不勾**）、
補圖用 CPU 還是生圖（要生圖就先 `bridge_ctl.py status` 看 bridge 架好沒、Codex 登入了沒）、交付格式（spine 三檔／分層 PSD／GIF／壓縮檔）、回覆語言。有沒有美術分層 PSD？**這題決定路線，最先問。**

### 第 1 步：結構確認（關卡 1，結構沒確認前不切、不生圖）
1. 列部件草稿：照 `artist-xval-lessons.md` 的 house style（身體核心暗層、眼睛獨立、腳分大腿／小腿／爪、轉動件有安裝臂、外框暗線歸前件）。
2. 在**動態規劃看板**開關卡 1，左欄嵌**結構標記工具**：部件區塊、支點圈、動作箭頭、z 順序、問題卡（附建議答案與草圖）。
3. 讀 `annotate_data/<圖>/latest_user.json`，把理解畫回去一次；對方點頭才開工。
   M4 教訓：倒牙結構用文字＋A/B 選項來回 5 次還改錯；改用標記工具後一次標對（黃線＝倒牙尖、綠圈＝支點）。

### 第 2 步：缺口分類
| 類型 | 判斷 | 做法 |
|---|---|---|
| A. 部件存在但沒拆開 | 有分層 PSD → 用圖層；平圖 → 拆件 | 路線 A／B |
| B. 被遮住處要補，只求動態不穿幫（1b） | 動畫會露出但不需表演 | CPU 底版；美術版只墊暗色 |
| C. 露出後要精確內容（1a） | 眨眼、看得見的結構 | 生圖（bridge） |
| D. 原圖沒有的視角 | 轉身、背面 | 回報需要美術或規避，不硬做 |

### 第 3 步：做（依路線）
- **路線 A**（`artist-psd-rebuild.md`）：`art_layers.py` 匯出＋關節 → `make_fx.py` → `build_rig_art.py` → 驗收 → `psd_spec_art.py`。
- **路線 B**（`flat-decompose-playbook.md`）：`segment.py`（種子＋`force`）→ `audit_seg.py`／`audit_all.py` → `make_layers.py` → `fill_reveal.py` → `bridge_prep.py` → 任務單進 bridge → `bridge_ctl.py wait` → `bridge_apply.py` → `build_rig.py`。
- 動作參數（`build_rig.py` 的 `PARAMS`）兩條路線共用；路線 A 只覆寫差異（M4：倒牙 18°、`fang_up`）。

### 第 4 步：驗收（每輪自己跑完才給人看）
`render.js`（PER_SLOT=1）→ `eval_rig.py`：AC1 首尾＝靜態圖（色差 ≤6、IoU ≥0.97）、AC3s 接縫（≤60px／連通 <25）、AC4 盤面看得見、
不出格、高潮時間、轉動件尖端不交叉、曲線不煞車。再逐幀目視接縫（盲點：腳根被拉開時墊底是暗色，AC3s 量不到）。細節見 `preview-and-viewer.md`。

### 第 5 步：審核與交付（關卡 2、3）
- 候選做成不同 spine 版本放進看板 `versions`，問題卡的選項連到版本（M4：倒牙 14°/18°、上移 22/40px）。
- 交付：spine 三檔（json／atlas／png）＋單檔預覽頁＋分層 PSD（psd-tools 重開核對）＋壓縮檔＋報告（開頭放目前交付摘要與重跑指令）。
- **看板關卡批准後才換 `output/`**；舊版搬到 `_archive/deliver_<版>/`。

### 第 6 步：有美術正確答案時
`xval.py` 比對歸屬與補圖範圍／內容，新發現補進 `artist-xval-lessons.md`；接著評估直接改走路線 A。

## 守則（一定要遵守）
- 預覽一律**不勾預乘 Alpha**（1070s `premultipliedAlpha=false`）；atlas 仍要做預乘縮圖、透明區只留 2px 自身色。
- **不可替負責人員在看板上作答或批准**（含測試）；測功能另建測試看板，測完刪除。
- 結構、形狀、支點、方向說不清時**先畫圖再問**，問題一次放進同一張確認單。
- 外部站台登入（drop.synthra.net 的 Cloudflare／Google）由使用者本人做，不代填。
- 生圖素材上傳、分享頁面、推到 GitHub S4 分支之前先問。
- bridge：資料夾不寫死（`bridge_ctl.py find` 找，找不到就問使用者放哪）；Codex 安裝與登入由使用者本人做；啟動 bridge、送出一批生圖之前先問（算在使用者的帳號）；同一個資料夾只跑一個 bridge。
- Python 環境建在專案內（例 `m4/.venv`），不要放暫存區（會被清）；中文檔名用 `cv2.imencode(...).tofile()`，或改用 ASCII。

## 地雷總表（踩過的，依階段）

| 階段 | 症狀 | 根因 → 解法 | 詳見 |
|---|---|---|---|
| 結構 | 倒牙改錯方向，來回 5 次 | 用文字猜結構 → 標記工具標尖端與支點 | collaboration |
| 切件 | 同一圓柱被切成兩層、殼緣跟著頭走 | watershed 沿高光切 → `seeds.json` 的 `force` 多邊形 | playbook §1 |
| 切件 | 暗色嘴腔、腳根陰影分給盔甲件 | 沒有核心暗層 → 開工就列 `Inner_Body` | xval |
| 補墊 | 鬼腳、浮空碎片、橫條紋 | 補墊範圍太大 → 沿骨架線圓柱、只留相連部分 | playbook §2 |
| 補墊 | 張開時露出直邊暗板 | 嘴腔用凸包 → 只貼實際像素、往外漸淡 | playbook §2 |
| 生圖 | 亮綠斑、紫邊 | Poisson 吃到洋紅 → Neumann 跳過＋去洋紅溢色 | playbook §3 |
| 生圖 | 隱藏區多出花樣 | GPT 自己加結構 → 任務單寫「平滑延續、低細節、不新增結構」 | xval |
| 生圖 | 任務一直不動、或進 `failed\` | bridge 沒開／有 STOP 檔／沒存到指定路徑／`00_style.md` 是別的專案 → `bridge_ctl.py status`、`wait` 印出的 log | bridge-setup |
| 上骨 | 殼緣被腿拉開 | IK 轉整條大腿 → 貼殼緣的腳改 FK | playbook §4 |
| 上骨（A） | 眼睛縮一半 | 眼睛和眼光共用縮放骨 → 眼睛另開不縮放骨 | rebuild |
| 上骨（A） | 轉動時刃側露暗塊 | 安裝臂沒跟著轉 → 臂掛刃骨，整體位移用父層 mount 骨 | rebuild |
| 上骨（A） | 大腿張開時根部露背景 | 美術沒畫 → 腳根墊核心暗色，限原剪影內 | rebuild |
| 上骨（A） | 上移後留暗色殘影 | 墊底蓋到移動件舊位置 → 墊底只放支點以上 | rebuild |
| 驗收 | 整隻撐起就滿畫面「縫」 | 基準剪影沒跟 body 變換 → 先套 body 變換再比 | preview |
| 預覽 | 邊緣亮邊方塊 | 勾了預乘或 atlas 透明區殘色 → 不勾＋`prep_region` | preview |
| 動作 | 支點移到中段後尖端位移不夠 | 擺動半徑減半 → 角度加大（14°→18°）或加整體位移 | rebuild |

## 無法自動處理（誠實回報）
- 原圖不存在的視角；平圖裡同色重疊、AI 和 CPU 都分不開的部件（請負責人員在標記工具上畫邊界，或請美術拆）。
- 生圖有漂移：M4 四次任務遮罩外 0 像素變動，但不保證；`bridge_apply.py` 會量 ECC 漂移，異常就停下回報。

---

## v2 流程（S4，研究工具）摘要

完整原文（第 0～5 步、生成式補圖費用與授權警告、bridge 同步、紀錄規則）在 `references/s4-v2-workflow.md`；
chunk 340 之後的 rig_v3–v8 新閘門見 S4 分支 `knowledge/s4-rig-v3-cloth.md`～`s4-rig-v8-headtilt-ac6v2.md`。
工具在 S4 repo `tools/mesh_gen/`：
- 切圖：`psd_slice.py`（重組無損閘必須 PASS）、`atlas_crop.py`（注意 derotate）
- 補圖 CPU：`inpaint_eval.py` 的 `score_candidates`／`select_best`（1b 閘）、`psd_inplace_patch.py`
- 補圖生成式：`s4_openai_client.py`（需 `OPENAI_API_KEY`）、`s4_ai_viewer.html`；1a 逐像素分數對生成結果不公平，優先用 1b 或目視
- 動態實證：`s4_rig_build_v2.py`、`s4_rig_render.js`、`s4_rig_eval.py`（AC1 setup 保真、AC2 loop 閉合、AC3s 接縫、AC4 有在動、stall_frac、AC5 隱藏區階梯）、`s4_seam_harmonize.py`（自寫 Poisson；cv2.seamlessClone 此用法無效）
- 症狀對照：走走停停 → catmull 平滑；大塊件擺動裂縫 → 骨鏈 weighted mesh 錨貼身骨；交界裂開 → 切線兩側互疊 ≥8px；腳滑 → 靴轉 mesh 錨地；同部位中間裂線 → 切件歸屬錯
- bridge：`s4_bridge_sync.py`、`s4_bridge_verify.py`（三態判定）；遮罩要貼輪廓外擴一窄條
- S4 的 stall_frac 為循環待機設計，不適用有刻意停頓的 win（M4 改量「同方向中間 key 不煞車」，`motion_metric.py`）
- ⚠️ `s4_openai_client.py` 每次呼叫都是真實花費，批次前先告訴使用者大概要打幾次；外部知識 `knowledge/s4-genielabs-spine-ai-knowledge.md` 的來源授權禁止商用，只借思路、不抄程式碼
- 紀錄：S4 分支下更新 `STATE_S4.md`、`log/s4-*.md`、`knowledge/s4-*.md`（並在 `knowledge/README.md` 尾端 append）
