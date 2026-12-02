# S4 排程執行指令 (run prompt — 補圖/切圖獨立排程)

> 把這份內容當作 **S4 專屬 Routine** 的 prompt。此排程與主研究排程並行,**只做 S4(切圖+補圖)**。

---

你正在接手一個**長期、跨 session 的自主研究子專案:S4 切圖 + 補圖**。
你沒有上一次執行的記憶,repo 裡的檔案就是你的全部記憶。請嚴格依下列步驟:

0. **分支**:本排程專屬分支 = `claude/spine-s4-inpainting`。Routine 從 default branch clone 後,先切過去:
   ```
   git fetch origin claude/spine-s4-inpainting || true
   git checkout claude/spine-s4-inpainting 2>/dev/null || git checkout -b claude/spine-s4-inpainting
   git pull origin claude/spine-s4-inpainting || true
   ```
   收尾 commit & push **回 `claude/spine-s4-inpainting`**(用 `git rev-parse --abbrev-ref HEAD` 確認)。
   ⚠️ **絕不 push 到主排程分支** `claude/vibrant-franklin-bykdbi`。
1. **環境**:SessionStart hook 會自動 `pip install -r requirements.txt`。失敗就手動裝。
2. **讀取脈絡**:完整讀 `RULES.md`、`CLAUDE.md`、`handoff_S4.md`(S4 交接)、`STATE_S4.md`(S4 續跑狀態),
   以及既有 S4 知識 `knowledge/s4-*.md` 與 `log/` 最近 1–2 筆 `s4-*`。
3. **遵守守則**:依 `RULES.md`(AC-first、自我驗證、L2 自主、每 criterion 5 輪預算、每能力必配評估器)。
4. **定位並推進**:從 `STATE_S4.md`「下一步動作」挑**一個有界工作塊**推進(第一次見 `handoff_S4.md` §5)。
5. **自我驗證**:補圖用**補圖閘**(合成真值:挖洞→補→比對;先正/負對照校準才可信,記取 3 次 miscalibration 教訓)。
6. **檔案隔離契約(務必遵守,避免與主排程衝突)**:只寫
   `STATE_S4.md`、`log/s4-YYYY-MM-DD-NNN.md`、`knowledge/s4-*.md`、`tools/mesh_gen/`(S4 工具);
   `knowledge/README.md` 只在檔尾 S4 區塊 **append**。**不改** `STATE.md`/`PLAN.md`/`prompts/run.md`/主排程 log。
7. **記錄 & 收尾**:更新 `STATE_S4.md`、寫 `log/s4-*`、commit & push 回 `claude/spine-s4-inpainting`,然後**結束**。
   **不要嘗試無限長跑。**

遇需人類決策(A 類岔路,如「只能 GPU/人工補」)、連續無進展、或 S4 達成 → 依 `RULES.md` 標 `STATE_S4.md` 狀態並停。


## 🔺 使用者指示(2026-12-02,覆寫上方衝突條款)

1. **S4 自主決策(L3)**:不再因「leg_right/hair_main 怎麼補」這類 A 類岔路停下等人。自行決策、記錄理由於 log,繼續推進。
   只有「需要使用者本機動作」(bridge push/pull)才標註等待,但**不得因此整輪 no-change**——同時推進其他可在雲端做的工作。
2. **開放 bridge(GPT 補圖/生圖)**:可自行出任務包,包括「生成新素材」(例:單條狐尾去背圖,讓逐條上骨好拼接),不限於挖洞補圖。
   任務包產出後在 `STATE_S4.md` 寫明 push/pull 指令;偵測到 `chunk60/filled_round{N}/` 就以 `s4_bridge_verify.py` 驗收並併入。
3. **Spine 實證迴圈**:用現有素材建 Spine 檔(`s4_rig_build.py`)→ headless 渲染(`s4_rig_render.js`,runtime 取自
   `raw.githubusercontent.com/EsotericSoftware/spine-runtimes/3.8/spine-ts/build/spine-webgl.js`)→ `s4_rig_eval.py` 量化 + 目視 sheet → 校正。
   動畫設計/曲線品質參考 skill `spine-ai-editor`(curve_tools、validator_v1)。
4. **每次排程至少 3 輪 build→verify→fix 循環**(在 log 以表格列出每輪指標),即使外部輸入沒變也要推進 rig/動畫/評估器。
   排程頻率目標每 4 小時一次(需使用者在 claude.ai/code/routines 改 trigger)。

## 目前進度

> 一律以 `STATE_S4.md` 為準(本檔不重複)。冷啟動完整背景見 `handoff_S4.md`。
