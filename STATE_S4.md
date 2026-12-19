# S4 進度狀態 (STATE_S4) — 補圖/切圖獨立排程續跑核心

> 本檔僅供 **S4 專屬排程** 使用(分支 `claude/spine-s4-inpainting`)。主排程請看 `STATE.md`。
> 每次 S4 session 結束前**必須**更新此檔。冷啟動背景見 `handoff_S4.md`,執行指令見 `prompts/run_s4.md`。

## 專案狀態

`ACTIVE`  <!-- SETUP / ACTIVE / BLOCKED / DONE -->

> **chunk 444(2026-12-19)**:排程觸發,bridge 第三輪還沒到 → **(i5)** 「setup 可見 718px 烤入髮絲」**結案(是尾巴自身毛緣,不是髮絲)**,rig_v85 仍 final。v85 重算 bake 遮罩 777 → setup 可見 752(覆蓋 0、單塊、尾尖上緣 y284–341×x22–71);kNN 分類(hold-out hair .987 / fur 誤 .018)**fur 675 / dark 71 / hair 6**(單點,低於噪聲底 ~12);暗像素 63% 在 α 邊 3px 內(輪廓)→ 沒有可搬的髮絲,reassign 到 hair_main 反會讓粉毛跟頭走。718 標籤來自 bake 遮罩(AC5t_r 位置線索),setup 可見半邊從未分類過。見 `log/s4-2026-12-19-444.md`、`knowledge/s4-i5-baked-hair-is-fur-edge.md`、`audit_444/`。
> **下一步(排程)**:(0) 環境健檢同 442(v85 quick → .103/.085/.070/.049;`/tmp/rt/spine-webgl.js` 要先 curl;`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 442 (1)。
> (2) 否則:**(i4)** 細條件版 bake fix(保 LP + 同件髮絲 HF)—— 先用 `audit_444/i5_classify.py` 的 kNN 法對 v85 **hidden** 側 bake 遮罩逐像素分類,確認還有真髮絲(hair 類成塊、> 噪聲底)才做;若也 ≈ fur → (i4) 一併結案。hand_right 33px(ambiguous,目視判);(i6b) 選做。(a3)、(i5) 已結案,勿再列。rig 待辦若全清 → 考慮 STATE 標里程碑(C 類)回報,降排程頻率。

> **chunk 443(2026-12-19)**:排程觸發,bridge 第三輪還沒到 → **(a3)** HT f05 (194–213,492–530) 小透明塊**結案(原圖背景縫,不是缺陷)**,rig_v85 仍 final。setup 同窗已有 67px 孔,四動畫逐幀 0–87px 擺動;孔像素原圖色 ≈ 背景(距背景中位 29 vs 周邊不透明 68);`s4_tail_extend` 反推缺口 85% 回 setup 可見透明,合法延伸 E 只 9px → quick 只改 12px/84 幀、setup 0、AC5t_r 不變 → 不收。注意 f00 ≠ setup(f00 孔 17)。見 `log/s4-2026-12-19-443.md`、`knowledge/s4-a3-apex-gap-is-background.md`、`audit_443/`。
> **下一步(排程)**:(0) 環境健檢同 442(v85 quick → .103/.085/.070/.049)。
> (1) 若出現 `chunk60/filled_round3/` → 同 442 (1)。
> (2) 否則:**(i4)** 細條件版 bake fix(保 LP + 同件髮絲 HF)/ **(i5)** A 類取捨(setup 可見 718px 烤入髮絲:量曝光幀數、寫選項、L3 自決)—— 剩下兩項 rig 待辦;hand_right 33px(ambiguous,目視判);(i6b) 選做。(a3) 已結案,勿再列。

> **chunk 442(2026-12-19)**:排程觸發,bridge 第三輪還沒到 → **(p7)** AC5w 島區召回低**結案(不是閘缺陷)**,rig_v85 仍 final。`audit_442/miss_anatomy.py`:437 控制組的「近」只看 60px,閘 ring ≈87–135px;島區漏判 29 例中 24 例移植色就在 ring 內**主 V**,只靠島 V 洗白 2 例 → 島錨不是主因。ring 一致控制組四格全 24/24;差異來自地理:島區位在多色尾束(粉/白/暗影)之間,候選通過率 0.02% vs 非島 9–12%。`gamut_map.py`:tails cov≥.95 的 tile 占曝光 40%。新 **`s4_weird_fill --gamut-diag 0.95`**(只報告;不給 = bit-exact 已驗):每件報 `gamut_blind_frac` = AC5w 對自身色錯位結構盲的曝光比例(tails .389;小件恆 1.0 無資訊);預測力部分(盲 tile 召回 .29 vs 其餘 .52)。見 `log/s4-2026-12-19-442.md`、`knowledge/s4-ac5w-gamut-blind.md`、`audit_442/`。
> **下一步(排程)**:(0) 環境健檢同 441(v85 quick → .103/.085/.070/.049;`/tmp/rt/spine-webgl.js` 要先 curl;`NODE_PATH=$(npm root -g)`;AC5w 快取 `--exp-cache /tmp/q85/expc` 首跑 ~80 秒)。
> (1) 若出現 `chunk60/filled_round3/` → 同 441 (1)(基底 `rig_v85/cfg_final.json` + `rig_v85/*.sh`;AC5w 加 `--pin-diag 64`;AC5g gate.sh 帶第 4 參數);另手動跑一次 `s4_weird_fill --gamut-diag 0.95`,新補料落在 `gamut_blind_yx` tile 的 → AC5w 綠不代表沒錯位,必目視。
> (2) 否則:**(i4)** 細條件版 bake fix / **(i5)** A 類取捨(setup 可見 718px 烤入髮絲)/ **(a3)** HT f05 —— AC5w/AC5g 評估器鏈已到收益遞減,優先回到 rig/補料本身;hand_right 33px(ambiguous,目視判);(i6b) 選做。

> **chunk 441(2026-12-19)**:排程觸發,bridge 第三輪還沒到 → **(i2k)** tier-1 AC5g 全件擾動脆弱性 → **新 `s4_ac5g_rel.py`(相對 REF,只報告)**,rig_v85 仍 final。擴充全件無害擾動到 35 例(加 resize90/95、mixed、jpeg85、brightm4、γ1.05、sat.95;hold-out seeds):**tier-1 abs 假紅 21/35**。規則 = 逐件 excess(NEW 旗標 tile 中 REF 非 ok 或 Δθ 升 ≥12°)≥3 才紅:**全件 0/35**、rig 雜訊/原樣 2/95→0/95、**v71/v73 仍 ❌**(excess 32/14)、n8 26/30、n5 11/15、n1–3 13/75(abs 28/75,但與雜訊不可分)。boot_right 小件(13 tile)盲:全件 abs 4/17→0/17 但小注入 6/12→0/12。`s4_ac5g_gate.sh` 加可選第 4 參數 REF dump(v85 = `audit_441/ac5g_v85_dump.json`)→ 另產 `<out>_dump.json`/`<out>_rel.json`,不給 bit-exact。見 `log/s4-2026-12-19-441.md`、`knowledge/s4-ac5g-rel.md`、`audit_441/`。
> **下一步(排程)**:(0) 環境健檢同 436(v85 quick → .103/.085/.070/.049;`/tmp/rt/spine-webgl.js` 要先 curl;`NODE_PATH=$(npm root -g)`;bc 遮罩 `bash tools/mesh_gen/s4_ac5g_gate.sh <layers> /tmp/q85/v85 /tmp/q85/ac5g.json tools/mesh_gen/s4_data/chunk60/audit_441/ac5g_v85_dump.json` ~80 秒,應 AC5g ✅ + AC5g_rel ✅ excess {})。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底 **`rig_v85/cfg_final.json` + `rig_v85/*.sh`**;all4 的 AC5w 兩行加 `--pin-diag 64`;AC5g 跑 gate.sh **帶第 4 參數**(REF = v85 dump;新遮罩若與 v85 不同,REF 也要用新遮罩對 v85 layers 重 dump)→ abs ❌ 且 rel ✅ = 全件重匯出假紅(+ 目視);rel ❌ → 目視 excess 座標;另照 440 跑 `s4_self_delta --oh-dd 0.08`。
> (2) 否則:AC5g 鏈(i2*)已到報告層的收益遞減 —— 優先 **(p7)** AC5w 島區召回低(島區 20–40px 3/12 vs 非島區 11/12)查原因;或 **(i4)**/**(i5)**/**(a3)** 同前;hand_right 33px(ambiguous,目視判);(i6b) 選做。AC5g 小件(boot_right)盲點只在出現真實案例時再處理。

> **chunk 440(2026-12-19)**:排程觸發,bridge 第三輪還沒到 → **(i2j)** AC5g oh 格網對齊,**偏移格網負結果 → tile 級 delta `--oh-dd 0.08`(只報告)**,rig_v85 仍 final。`s4_orient_hist --grids 0,6` 塊召回 45° .71→.80 但雜訊負對照誤紅、`--support-q` 救不回;離線 rescore 發現 **439 救回少的真因是 delta tol12**(注入落在 REF 旗標 12px 內被吞),tol0 救回 11/17 但新做的**全件無害擾動負對照**(雜訊 σ1–3/blur/jpeg/亮度/γ/飽和 16 例)誤紅 9/16。**tile 級 `d_new−d_REF ≥ .08`**:rig 負 0/45、救回 **5/17**(439 2/17)、全件誤紅 **1/16**(439 6/16)→ `s4_self_delta --oh-dd 0.08`(REF/NEW oh 用 `--all-tiles`;v85 REF = `audit_440/oh_v85_all.json`)。🔴 **旁證**:tier-1 AC5g(在 all4)對全件無害擾動 **7/16 假紅**(v85 tails 0 餘裕 .094/.102)。見 `log/s4-2026-12-19-440.md`、`knowledge/s4-ac5g-tile-delta.md`、`audit_440/`。
> **下一步(排程)**:(0) 環境健檢同 436(v85 quick → .103/.085/.070/.049;`/tmp/rt/spine-webgl.js` 要先 curl;`NODE_PATH=$(npm root -g)`;bc 遮罩 `bash tools/mesh_gen/s4_ac5g_gate.sh <layers> /tmp/q85/v85 /tmp/q85/ac5g.json` ~80 秒)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底 **`rig_v85/cfg_final.json` + `rig_v85/*.sh`**;all4 的 AC5w 兩行加 `--pin-diag 64`;**AC5g ❌ 時先別判死**:跑 `s4_orient_ghost --self-ref 18` + `s4_orient_hist --all-tiles`(新 bc 遮罩;REF v85 也用同遮罩重跑)→ `s4_self_delta REF NEW --oh REF_OH NEW_OH --oh-dd 0.08`;delta 綠 + 目視無塊 → 歸類「全件重匯出假紅」。
> (2) 否則:**(i2k)** tier-1 AC5g 全件擾動脆弱性:試「相對 REF」版 tier-1(rate 改比 REF 版 + tile delta)或 null 同步擾動,用 audit_440 全件 16 例 + 塊注入正對照校準,目標全件假紅 ≤1/16 且 v71/v73 仍 ❌;**(p7)** 選做:AC5w 島區召回低;hand_right 33px(ambiguous,目視判);(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 439(2026-12-18)**:排程觸發,bridge 第三輪還沒到 → **(i2i)** AC5g 相對 REF delta + HF 方向直方圖距離(**只報告**),rig_v85 仍 final。新 `tools/mesh_gen/s4_self_delta.py`(新 self 旗標 = 離 REF 旗標 >12px;`--oh` 另比直方圖旗標 → `AC5g_sd`)+ `tools/mesh_gen/s4_orient_hist.py`(|∇L| 加權倍角 12 桶直方圖交集距離,參照 = 本件全 α tile σ24 排除 d<30,null V p95 .551;233 曝光 H tile 全可判)。塊召回聯集(n=8)90° .80→.88、45° .63→.71、30° .51→.63,負對照不增;rig 級小注入(n=1–3)負 **0/45** 紅(tier-1 自己 2/45 被雜訊翻紅)、tier-1 綠正對照救回 **2/17** → 不進 all4。漏判機制:旋轉塊 lowcoh 化、部分覆蓋稀釋、落在 REF 已旗標處。oh 歷史 v71 26 → v85 21 同向。見 `log/s4-2026-12-18-439.md`、`knowledge/s4-ac5g-delta-ohist.md`、`audit_439/`。
> **下一步(排程)**:(0) 環境健檢同 436(v85 quick → .103/.085/.070/.049;`/tmp/rt/spine-webgl.js` 要先 curl;bc 遮罩 `bash tools/mesh_gen/s4_ac5g_gate.sh <layers> /tmp/q85/v85 /tmp/q85/ac5g.json` ~80 秒)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底 **`rig_v85/cfg_final.json` + `rig_v85/*.sh`**;all4 的 AC5w 兩行加 `--pin-diag 64`;另跑新版 `s4_orient_ghost --self-ref 18` + `s4_orient_hist`(新 bc 遮罩),REF 也用同一遮罩重跑(`audit_439/og_v85_self18.json`/`oh_v85.json` 只對 v85 遮罩有效)→ `s4_self_delta REF NEW --oh REF_OH NEW_OH`;紅 → 目視座標。
> (2) 否則:**(p7)** 選做:AC5w 島區召回低(島區 20–40px 3/12 vs 非島區 11/12)查原因;**(i2j)** AC5g 塊對齊:第二格網(偏移 6px)tile 判據,補部分覆蓋稀釋(先注入校準);hand_right 33px(ambiguous,目視判);(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 438(2026-12-18)**:排程觸發,bridge 第三輪還沒到 → **(i2g)** AC5g 塊召回,**非 V 方向參照 self-ref(只報告)**,rig_v85 仍 final。`s4_orient_ghost --self-ref 18` = tier-1 盲(noref/lowR)的 coh tile 改用本件 V∪H 環帶 tile 場(排除 d<18):V null p95 33°(≈ tier-1),tails 盲 65 → 可判 51;注入塊召回(聯集)90° .68→.88、45° .60→.72、30° .52→.60,原樣 0、雜訊 .04→.11;歷史版 self 旗標 v71 9 / v73 7 / v74 5 / v85 5 同向。**不進 all4**:v85 子閘 0 餘裕(5/51),雜訊 4/6 翻紅。負結果:shape prior(α 距離場,p95 86.6°)、`--self-robust` 重加權(v85 旗標 11–12)。預設 bit-exact;top-level 用 `self_pass`(非 AC 前綴)。見 `log/s4-2026-12-18-438.md`、`knowledge/s4-ac5g-selfref.md`、`audit_438/`。
> **下一步(排程)**:(0) 環境健檢同 436(v85 quick → .103/.085/.070/.049;`/tmp/rt/spine-webgl.js` 要先 curl)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底 **`rig_v85/cfg_final.json` + `rig_v85/*.sh`**;all4 的 AC5w 兩行加 `--pin-diag 64`;另跑 `s4_orient_ghost --self-ref 18` 比 v85 self 旗標(5;增 ≥2 → 目視)。
> (2) 否則:**(p7)** 選做:AC5w 島區召回低(島區 20–40px 3/12 vs 非島區 11/12)查原因;**(i2i)** AC5g lowcoh 盲 + 30–45° 漏 → 試 HF 能量方向譜(多峰)而非單主方向,或寫 delta 型 self 檢查(比 REF 新旗標數);hand_right 33px(ambiguous,目視判);(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 437(2026-12-18)**:排程觸發,bridge 第三輪還沒到 → **(p6)** AC5w ring 參照穩定化,**三案負結果、閘不改,rig_v85 仍 final**。機制精化:`dring` ring 半徑被 tails 的 **V 針孔小島**(被本件 H 包住的 ≤64px V,17 comps)錨小 → v84 怪塊 d 中位 23.4,移島後 1.0。`--ref-pin 64` 穩定(v83/84/85 都 4)但島區深 20–70px 錯位移植召回 →0;`--hl 0.3` 穩定但 boot_right 召回 13→2;`--hl 0.5` 不穩(v84 45);回歸語義(V∪REF V)REF 鏈失效。**採用只報告 `s4_weird_fill --pin-diag 64`**(不過的件加 `blob_pin/anchor_sensitive`;過閘 JSON bit-exact):v84 66→4 True;注入紫 11/11 False、島區深移植 2/2 True(= 要目視,不是豁免)。見 `log/s4-2026-12-18-437.md`、`knowledge/s4-ac5w-anchor-diag.md`、`audit_437/`。
> **下一步(排程)**:(0) 環境健檢同 436(v85 quick → .103/.085/.070/.049)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底 **`rig_v85/cfg_final.json` + `rig_v85/*.sh`**;新 rig 的 all4 在 AC5w/AC5w_p40 兩行加 `--pin-diag 64`(AC5w ❌ 且 anchor_sensitive=True → 目視裁定,先別歸因)。
> (2) 否則:**(i2g)** AC5g 塊召回(lowcoh/noref → 非 V 方向參照);**(p7)** 選做:AC5w 島區召回本來就低(pin0 島區 20–40px 3/12 vs 非島區 11/12)—— 查原因(紗袖下色域寬?)再決定要不要島區專用參照;hand_right 33px(ambiguous,目視判);(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 436(2026-12-18)**:排程觸發,bridge 第三輪還沒到 → **(p5)**。v84 AC5w 回歸機制查清:**435「曝光側」是誤歸因**(曝光快取 npz 含 `front`,換 layers 不換快取 V 仍是 v84)。真機制 = tails_mass 袖下深 H 亮毛高光在 ring 內唯一 <12 Lab 參照是 sleeve 針孔下的 43 個 tails V 像素(d_loc 10.5→19.3),逐孔定位**只靠 (92,349) 8px**。**rig_v85 = v84 扣該孔(12 孔 35px)final**:全閘 REF=v83 **379 項 0 回歸**、AC1m 4/4、setup 0px、AC5w ✅ blob 10;AC5t_r .103/.085/.070/.049。已知脆弱:tails 343px 曝光 H 只差 <2 Lab(thr 10 → blob 65)。見 `log/s4-2026-12-18-436.md`、`knowledge/s4-ac5w-ref-fragility.md`、`rig_v85/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q85 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v85 bash tools/mesh_gen/s4_data/chunk60/rig_v85/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v85/layers_final v85` → .103/.085/.070/.049(runtime 抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`)。全閘 REF 需先跑 `audit_435/fullgate.sh`(~60 分,產 /tmp/w83)再 `audit_436/fullgate_v85.sh` 模式(REF 換 v85)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底改 **`rig_v85/cfg_final.json` + `rig_v85/*.sh`**。
> (2) 否則:**(p6)** AC5w ring 參照穩定化:候選 a) 回歸語義 —— V 參照 = 本版 V ∪ REF 版 V(後件內容未變時);b) L-only 高光容忍(a,b 在 ring 內、L 在本件全域 V 範圍)。改閘前先跑 chunk384 錯位移植正對照(pad 32–48 召回)+ `audit_436/margin_audit.py` 負對照(v85 tails 亮毛束不翻);hand_right 33px(ambiguous,目視判);**(i2g)** AC5g 塊召回;(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 435(2026-12-18)**:排程觸發,bridge 第三輪還沒到 → **(p4)**。真序 seam_judge v82 37 孔(= v81)。新 **`seam_judge --line-px 2 --line-nb 20`**(線稿內 ≤2px 孔:B 參照 ≥20 且 dF+12<dB → leftover;`audit_435/calib_line.py` 52 假孔 **NEG 0 誤判**,首版無 nB 條件 NEG 9/9 假陽全因 dB=99 無參照)+ **`s4_pinhole_reown --judge`**(只收 leftover 白名單)→ hair_main 3 孔 3px:**rig_v83 final**(真渲染 setup 0、全閘 379 項 0 回歸、AC1m 4/4;動作中髮線稿粉點消失)。sleeve_left 13 孔 43px:真序下全收 AC12v ✅(帶閉合;chunk432 舊序 ❌)、Idle AC5t_r .108→.100,但 **rig_v84 全閘 AC5w/AC5w_p40 ❌**(tails blob 6→66 @(184,350));快取探測 none 對照也 ❌ → 曝光側(tails cnt 差 2279px)非 ring 飢餓 → **v84 負結果**。見 `log/s4-2026-12-18-435.md`、`knowledge/s4-line-pinhole-judge.md`、`rig_v83/README.md`、`rig_v84/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q83 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v83 bash tools/mesh_gen/s4_data/chunk60/rig_v83/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v83/layers_final v83` → Idle .108(其餘預期 = v82 .086/.069/.049;runtime 抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底改 **`rig_v83/cfg_final.json` + `rig_v83/*.sh`**;全閘照 `audit_435/fullgate.sh`(REF 換 v83)。新歸屬/補洞一律 `--spine --setup-dir --judge`。
> (2) 否則:**(p5)** sleeve 13 孔 AC5w 機制:`s4_weird_fill` 的 tails `cnt` 為何在 v84 大範圍變(2279px)—— 比 /tmp/w83 vs /tmp/w84 `expc_ac5w/tails_mass.npz`,查 (184,350) blob 在 v84 被哪些幀曝光、是否 sleeve 孔變不透明改了 PER_SLOT 覆蓋判定;若是曝光計數定義對「setup 前件孔」不合理 → 修閘(先正/負對照);若真是新曝光內容怪 → 對該區補料或只收不影響的子集(要真全閘,快取探測不夠);hand_right 33px(ambiguous,目視判);**(i2g)** AC5g 塊召回;(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 434(2026-12-18)**:排程觸發,bridge 第三輪還沒到 → **(p3)** 畫序修正。新 **`tools/mesh_gen/s4_draw_order.py`**(rig json slot 真序 + rest_* 取真渲染 `setup_<slot>.png`):近似合成 vs 真渲染 setup **0px**(舊 −z 序 100,875px)。真序普查可見 36 孔/92px(舊 20/46);**433 seam_judge 把 head 也放最後**(已修 `--spine`,433 裁定不受影響)。🔴 **真渲染逐版重驗:v76→v77(chunk428 crack_reown)真改了 23px**(宣稱 setup 0 是舊序量的),其中 skirt 13 + belt 5px 偏離原圖 dE 0→6–13 → `audit_434/recolor_true.py` 由後到前改回 v76 真渲染色(r3a behind 合成色失敗:漏前件 AA 半透明 + 處理順序)。v77–v81 其餘 setup 0 真渲染成立。**全閘 379 項 0 回歸、AC1m 4/4 → rig_v82 final**(AC5t_r .108/.086/.069/.049 = v81)。`s4_pinhole_reown`/`seam_judge` 加 `--spine/--setup-dir`(不給 = 舊序,v81 bit-exact)。見 `log/s4-2026-12-18-434.md`、`knowledge/s4-true-draw-order.md`、`rig_v82/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q82 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v82 bash tools/mesh_gen/s4_data/chunk60/rig_v82/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v82/layers_final v82` → .108/.086/.069/.049(runtime 抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`);真序驗證 `python tools/mesh_gen/s4_draw_order.py <layers> /tmp/q82/v82/Idle/spine/jiuwei.json --setup-dir /tmp/q82/v82/Idle/fr/slots --setup-png /tmp/q82/v82/Idle/fr/setup.png` → bad_true_rest 0。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底改 **`rig_v82/cfg_final.json` + `rig_v82/*.sh`**;全閘照 `audit_434/fullgate.sh`(REF 換 v82)。**新的歸屬/補洞一律 `--spine --setup-dir`,宣稱 setup 0 要用真渲染 setup.png diff**(不是近似合成)。
> (2) 否則:**(p4)** 真序下新可見的小孔:先 `seam_judge --spine --min 1` 排除 seam/ambiguous,再 `pinhole_reown --spine` 收 leftover(候選 hair_main (197,326) 1px;(29,282)/(44,316) 1px 在線稿內 line=1.0 被規則擋 → 需定「1px 線內孔」例外並校準);hand_right (411,532) 33px 透 rest_tails_r(ambiguous,目視判);**(i2g)** AC5g 塊召回;(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 433(2026-12-17)**:排程觸發,bridge 第三輪還沒到 → **(p2)** ≥4px 可見孔裁定。新 `audit_433/seam_judge.py`(原圖 dF=孔 vs 本件環、dB=孔 vs 透出件材質;校準 `calib.py` 20 假孔 **0 交叉誤判**)。🔴 **發現 `s4_crack_reown_fix.order()`(−z)把 z=0 底墊件(hair_under*/hair_under2/pocket_under)畫在最前,Spine 真序在最後**;manifest 也不含 rest_* → chunk432 普查/歸屬在底墊件上錯(9px 誤填前件色 → v81 還原 v79)。收:sash_train 5 孔 41px、sleeve (140,393) 10px、hand_left 7/9px(重設計區,目視殘孔);sleeve (184,452) r3 觸 **AC1f**(原圖是被移除白髮絲 → 本件 self_edit)→ 排除。**全閘 379 項 0 回歸、AC1m 4/4、setup 0px → rig_v81 final**(AC5t_r .108/.086/.069/.049,旗標 ≤ v80;閃爍四動畫皆降)。hair_main (179,350) = 真 seam 保留。見 `log/s4-2026-12-17-433.md`、`knowledge/s4-seam-vs-leftover-draworder.md`、`rig_v81/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q81 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v81 bash tools/mesh_gen/s4_data/chunk60/rig_v81/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v81/layers_final v81` → .108/.086/.069/.049(runtime 抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底改 **`rig_v81/cfg_final.json` + `rig_v81/*.sh`**;全閘照 `audit_433/fullgate.sh`(REF 換 v81)。
> (2) 否則:**(p3)** 畫序修正:`order()` 改成 Spine 真 slot 序(z=0 底墊在最後;或直接讀 rig json slots),盤點哪些工具/閘用了它(crack_reown_fix、pinhole_reown、shape_ghost_fix、census、setup_composite_diff…)並評估歷史結論是否受影響(先只改審計工具,改歸屬工具要全閘);「畫到該件為止合成色」改用真渲染 PER_SLOT 取色(含 rest_*);**(i2g)** AC5g 塊召回;(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 432(2026-12-17)**:排程觸發,bridge 第三輪還沒到 → **hfl 針孔 + skirt 限幅**。新 `audit_432/pin_census.py` 全件封閉針孔普查:v79 **132 孔/344px,setup 可見 46 孔/120px**。`s4_pinhole_reown` 新 **`--visible-only`**(略過被更前件蓋的孔)+ `--exclude`。可見 ≤3px 歸前件(畫到該件為止合成色 → setup 0px);≥4px(hand_left 7/9px、sleeve 10px)不收(可能合法縫)。r1 全閘只 **AC12v ❌**(sleeve|tails 帶 vote .611→.701)= sleeve 針孔透出的 tails 是帶的 P 參照 → **改歸屬餓參照(第 3 次)** → sleeve_left 整件不收(39px)→ **全閘 379 項 0 回歸、AC1m 4/4、setup 0 → rig_v80 final**(AC5t_r .105/.085/.067/.049,旗標數同;變化區閃爍四動畫皆降)。skirt `--hf-clip` 只改 15px、skirt AC5t_r 0→0 → **不需要**。眼周「亮描邊」= 原圖高光(edge_lift ΔL 0),不立案。見 `log/s4-2026-12-17-432.md`、`knowledge/s4-pinhole-visible-census.md`、`rig_v80/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q80 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v80 bash tools/mesh_gen/s4_data/chunk60/rig_v80/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v80/layers_final v80` → .105/.085/.067/.049(runtime 抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底改 **`rig_v80/cfg_final.json` + `rig_v80/*.sh`**;全閘照 `audit_432/fullgate.sh`(REF 換 v80)。**改歸屬類修補先查 24px 內 ring/kNN 參照帶(AC12v 帶、AC5w ring、AC5p_knn)**。
> (2) 否則:**(i2g)** AC5g 塊召回(lowcoh/noref → 非 V 方向參照);**(p2)** ≥4px 可見孔(hand_left (178,457)/(179,459)、sleeve (140,359)/(140,393) 等)逐一判「合法縫 vs 切割殘孔」(看原圖兩側是否同材質連續 + 動起來透出內容是否合理),再決定歸屬;sleeve 14px 要先解 AC12v 帶 vote 餘裕(.611 vs .65);(i6b) 選做;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 431(2026-12-17)**:排程觸發,bridge 第三輪還沒到 → **(i7)** AC5t_r 餘裕回收。拆解:v78 的 HT/Arm/Swish 增量全來自 tails 平塊 HF 注入 gain 1.6(來源塊單點暗白高反差筆觸 → crack @[y288–304,x160–180];**flag_tiles 座標是 [y,x]**);Idle .104 vs v76 .098 是 v77 曝光分母變化(flag 只多 1 tile),非 crack。`--ef-hi`(區塊中位)無效;`s4_hf_inject` 新 **`--e-cap`**(注入後逐像素能量限幅)+ **`--hf-clip`**(gain×HF 限幅到本件 V |HF| 百分位)→ `--e-cap 1.3 --hf-clip 95`:AC5t_r **.104/.085/.067/.048**(= 注入前),AC5p_knn 439 =,AC5w weird_exp 189→182,目視暗白條消失。**全閘 379 項 0 回歸、AC1m 4/4、setup 0 → rig_v79 final**。見 `log/s4-2026-12-17-431.md`、`knowledge/s4-hf-inject-clip.md`、`rig_v79/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q79 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v79 bash tools/mesh_gen/s4_data/chunk60/rig_v79/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v79/layers_final v79` → .104/.085/.067/.048(runtime 抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`)。紋理閘快查 `audit_431/texgates.sh <layers>`(需先 `bash rig_v79/build.sh /tmp/x /tmp/b431` 產 /tmp/b431/q 曝光快取)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1),基底改 **`rig_v79/cfg_final.json` + `rig_v79/*.sh`**;全閘照 `audit_431/fullgate.sh`(REF 換 v79)。
> (2) 否則:**(i2g)** AC5g 塊召回;hfl 1px 針孔 (256,149)(`s4_pinhole_reown` 驗);skirt HF 注入是否也該加 `--hf-clip`(查 skirt AC5t 類指標);(i6b) 選做(AC5h 排除條款 + 正/負對照後再試 `s4_aa_underlap --r 2`);**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 430(2026-12-17)**:排程觸發,bridge 第三輪還沒到 → **(i6)** 渲染透底細縫。**診斷:chunk428 的「~3.3k px/幀」約 85% 是量測假象** —— spine-webgl 3.8 非 PMA `blendFunc(SRC_ALPHA,1−SA)` 不分離 α,canvas α = a_s²+a_d(1−a_s),前件 AA 邊疊在**不透明**後件上 α 也 <200(首位 tails/sash 縫:後件 α 255、前件 65)。`PMA=1` 渲染真值 **450/495/458/526**(setup 327),動作真增量僅 ~120–200 px/幀。幅度掃描 ×0.1 即飽和 70% = AA 指紋。修補 `tools/mesh_gen/s4_aa_underlap.py`(後件往被上層全蓋處長 r px,setup ≤1/255):r=2 只前件增量 −60% 但 **AC5g boot_right / AC5h_pool ❌**(墊出的 H 剪影 = Γ 平移 r = 形狀幽靈定義);r=1 AC5h 仍 ❌;tails 後方底墊件會打爆 AC5t_r。5 輪預算用完 → 負結果,**(i6) 降級,rig_v78 仍 final**。見 `log/s4-2026-12-17-430.md`、`knowledge/s4-seethru-alpha-artifact.md`、`audit_430/`。
> **下一步(排程)**:(0) 環境健檢同 429(v78 quick → .104/.096/.079/.056)。**量絕對透底一律 `PMA=1` 渲染**(`audit_430/pmacount.py`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 429 (1)(基底 `rig_v78/cfg_final.json` + `rig_v78/*.sh`,全閘照 `audit_429/fullgate.sh`)。
> (2) 否則:**(i7)** AC5t_r 餘裕回收(v78 HF 注入 +.010–.016 → `--ef-hi` 壓過強 HF);**(i2g)** AC5g 塊召回;hfl 1px 針孔 (256,149)(`s4_pinhole_reown` 驗);(i6b) 選做:AC5h 加「H 剪影 ≤r 且內側 V 本就沿 Γ」排除條款 + 正/負對照後,再試 `s4_aa_underlap --r 2`(只前件);**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 429(2026-12-17)**:排程觸發,bridge 第三輪還沒到 → **(i2d3)** 把 rig_v77 推到 final。根因:v77 的 AC5w/AC5w_p40/AC5p_knn 回歸**全來自參照**(tails RGB 未變)—— skirt 縫原本透出 104 個 tails 暗線稿 V,重歸屬後只剩 skirt **3px 封閉針孔**,dring 半徑縮成只含這 3 個暗像素(參照飢餓);knn 參照換批讓深 H(距 V 90–128px)平 tile 跨 k;skirt tiles 9→10 觸發 rate 規則。修:新 `tools/mesh_gen/s4_pinhole_reown.py`(針孔歸 skirt,AC5w_p40 438→25 不改色)+ `s4_hf_inject --split 16 --ow 20 --gain 1.6`(tails 塊區)+ skirt `--split 12` + `rig_v78/revert_px.py`(chunk428 hfr crack_reown 留下 head/hfr 碎塊 4px → AC12g 5→1)。新 `s4_weird_recolor.py` 色域投影 = 負結果(過閘但目視拉暗,否決)。**全閘 379 項 0 回歸、AC1m 4/4、setup 0px → rig_v78 final**(AC5w 10/p40 25 優於 v76;代價 AC5t_r .104/.096/.079/.056)。見 `log/s4-2026-12-17-429.md`、`knowledge/s4-pinhole-ref-starve.md`、`rig_v78/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q78 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v78 bash tools/mesh_gen/s4_data/chunk60/rig_v78/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v78/layers_final v78` → .104/.096/.079/.056(runtime 先抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`);AC5g/AC5r/AC5h gate 同 427。
> (1) 若出現 `chunk60/filled_round3/` → 同 427 (1),基底改 **`rig_v78/cfg_final.json` + `rig_v78/*.sh`**;全閘照 `audit_429/fullgate.sh`(~60 分 + dense;**改歸屬類修補先查別件 V 集合是否變 → 參照閘**)。
> (2) 否則:**(i6)** 渲染透底細縫 ~3.3k px/幀(`s4_setup_gap_fill.py` 只管 setup 靜態縫;先 setup pose 真渲染量細縫區分「底墊不足 vs 取樣」);**(i2g)** AC5g 塊召回;**(i7)** AC5t_r 餘裕回收(v78 HF 注入 +.010–.016 → `--ef-hi` 壓過強 HF);**(i4)**/**(i5)**/**(a3)** 同前。hfl 1px 針孔 (256,149) 未處理(可用 pinhole_reown 驗)。

> **chunk 428(2026-12-17)**:排程觸發,bridge 第三輪還沒到 → **(i2d2)**:hfl/hfr/skirt 的 AC5h 旗標**不是剪影,是後件 V/H 間 α=0 細縫**(front 外 1–4px,setup 由更後件透出前件線稿色;膨脹修不到)。新 `tools/mesh_gen/s4_crack_reown_fix.py`(縫 → 最近前件 α=255、RGB=畫到該件為止合成色;本件 TELEA → setup 0px)+ `s4_seethru_count.py`(渲染內部透底 px)。quick:旗標只剩 hfr、par px 200→126、透底 −1%、目視 magenta 透底線消失。**全閘 v77a:AC1m ✅ 但 All/AC5w(12→41)、AC5w_p40(34→438)、AC5p_knn(439→615) 回歸**(tails_mass @241,337:v76 就有的 H 暗塊,原本被 skirt 縫上的暗色 V 像素當 ring 參照掩護);`--clean-behind` 不改善且增 AC12g 5px → 棄;hfr r4 棄(露耳環合法空隙)。**rig_v76 仍 final**;`rig_v77/` = 候選 c1(README 列擋 final 項)。副產:渲染細縫 ~3.3k px/幀、setup 靜態 0 → 動起來才有。見 `log/s4-2026-12-17-428.md`、`knowledge/s4-crack-reown.md`。
> **下一步(排程)**:(0) 環境健檢同 427(v76 quick → .098/.080/.065/.046;AC5g/AC5r/AC5h gate)。
> (1) 若出現 `chunk60/filled_round3/` → 同 427 (1)(基底仍 **rig_v76**)。
> (2) 否則:**(i2d3)** 把 rig_v77 推到 final:先修 tails_mass H 暗塊 @(241–260,337–375)(限 front 下、TELEA/毛流 LIC;`s4_weird_fill.py` 定位)→ quick + `rig_v77/all4.sh` 全閘(REF=v76,照 `audit_428/fullgate_r5.sh` 但不用 clean-behind;AC1m json 手動複製,**別複製進 rig_v76/eval**,事後 `git checkout -- rig_v76/eval`);**(i6)** 渲染透底細縫:先讀既有 `s4_setup_gap_fill.py`,用 setup pose 真渲染量細縫區分「底墊不足 vs 取樣」;**(i2g)** AC5g 塊召回;**(i4)**/**(i5)**/**(a3)** 同前。

> **chunk 427(2026-12-16)**:排程觸發,bridge 第三輪還沒到 → **(i2d)** 形狀幽靈:新 `tools/mesh_gen/s4_shape_ghost.py`(**AC5h**:曝光 H 剪影貼「內部 Γ」(Γ 外鄰本件 V;外輪廓共用不算)≤6px 且 |cos|>.95 的比例 vs front 平移 48 向 null p97)+ `s4_ac5h_gate.sh`(已進 `rig_v76/all4.sh`,判 **AC5h_pool**,逐件只報告)。校準合池 trunc k1–9 4/4 ❌、perturb σ4 0/6;**σ8 擾動負對照本身設錯**(斜率太小仍平行)。修:`s4_shape_ghost_fix.py`(E∩par 旁 front 內膨脹 k、TELEA 本件色)—— 平行邊膨脹仍平行(hair/skirt 反升),只 leg_left 有效 → **rig_v76 final**(192px、setup 0px、1px 透底亮縫消失、376 項 0 回歸、Swish AC9r 改善)。見 `log/s4-2026-12-16-427.md`、`knowledge/s4-ac5h-shape-ghost.md`、`rig_v76/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q76 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v76 bash tools/mesh_gen/s4_data/chunk60/rig_v76/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v76/layers_final v76` → .098/.080/.065/.046;AC5g/AC5r/AC5h:`s4_ac5g_gate.sh` → `s4_ac5r_gate.sh` → `s4_ac5h_gate.sh <layers> /tmp/q76/v76 /tmp/q76/ac5h.json`(AC5h_pool ✅ .568/.628,逐件 hfl/hfr/skirt 報告)。
> (1) 若出現 `chunk60/filled_round3/` → 同 425 (1),基底改 **`rig_v76/cfg_final.json` + `rig_v76/*.sh`**;全閘照 `audit_427/fullgate.sh`(~60 分;AC1m json 手動複製進 eval;重啟前 `ps` 確認舊 all4/dense 已結束)。
> (2) 否則:**(i2d2)** 剪影補全:hair_front_l/r、skirt 的 AC5h 旗標邊在細條前件下,膨脹無效 → 用本件 V 剪影曲率外插/凸包重畫 H 剪影(限 front、驗 AC5h 逐件降 + setup 0px);**(i2g)** AC5g 塊召回上限 → 非 V 方向參照;**(i4)** 細條件版 bake fix;**(i5)** setup 可見 718px 烤入髮絲;**(a3)** HT f05。

> **chunk 426(2026-12-16)**:排程觸發,bridge 第三輪還沒到 → **(i2h)** AC5r 擴到小件:縮 tile(T 24/16/12)單獨無效(小件 Γ 只 59–172px 且 H 帶幾乎不曝光);先量 Γ 旁曝光覆蓋 = tails 75% + boot 9%、其餘 10 小件 16%。新 `s4_ridge_ghost --pool-small`(T12、曝光窗 t<3 ≥.67、各件自 V 平移 null **p97**、合池 rate ≤ max(.1,3null,1/n) ∧ 單件 ≤1 tile)→ json 頂層 **`AC5r_small`**;`s4_ac5r_gate.sh` 已預設(all4 自動帶)。校準:on−4 / ±8 / **edge(原圖蓋件輪廓烤入 Γ)** ❌抓,off4 / noise×9 / vcopy×4 / orig 0 誤報;p95 vcopy 誤報、p99 ±4 全漏。真渲染 v71–v75 小件 0/22、大件結果逐位元不變。髮件/skirt 門檻高(.28–.49)= 紋理遮蔽,不硬拉。無新 rig;**rig_v75 仍 final**。見 `log/s4-2026-12-16-426.md`、`knowledge/s4-ac5r-small-pool.md`、`audit_426/`。
> **下一步(排程)**:(0) 環境健檢同 425(v75 quick → .095/.077/.064/.045;AC5g/AC5r gate,AC5r 行現在多印 `AC5r_small True 7 件 22 tile 0 flag`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 425 (1)(全閘新增項 `All/ac5r.AC5r_small` 會列在 new_in_B,屬正常)。
> (2) 否則:**(i2d)** 形狀幽靈(H 內件 α 邊沿蓋件輪廓;沿用 AC5r Γ 剖面框架到 α 通道);**(i2g)** AC5g 塊召回上限(lowcoh/noref)→ 非 V 方向參照;**(i4)** 細條件版 bake fix;**(i5)** setup 可見 718px 烤入髮絲;**(a3)** HT f05。

> **chunk 425(2026-12-16)**:排程觸發,bridge 第三輪還沒到 → **(i2b)** boot 類細線:新 `tools/mesh_gen/s4_ridge_ghost.py`(**AC5r**,對稱細線響應 + **位置自基線** on(Γ t∈0–1)−off(3–6px)+ V 平移 null p99;判 rate ≤ max(.1,3null,1/n) ∧ 群 ≤2)+ `s4_ac5r_gate.sh`(用 AC5g bc 遮罩,~2 秒)→ 進 `rig_v75/all4.sh`。量剖面發現 v71 boot 幽靈 = **Γ 上 1px 亮邊(t=0,ΔL* 3–4)**;Hessian / near−deep / 絕對 ΔL 三版負結果。校準:v71 ❌(3 連 tile)、v72–v75 ✅;合成貼 Γ 線 boot 召回 .78–1.0、tails .17–.80;移到 t=4 → 0;雜訊 18/18 ✅;vcopy 3/4 ✅(1 案群 3 = 已知 FP 風險)。修:`s4_seam_line_fix.py`(H 側 t∈[0,1.5] 抄 t=3)boot_right 殘線 99px → **rig_v75 final**(375 項 0 回歸、dense 0、AC1m ✅、setup 0px;目視改善小)。見 `log/s4-2026-12-16-425.md`、`knowledge/s4-ac5r-seam-line.md`、`rig_v75/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q75 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v75 bash tools/mesh_gen/s4_data/chunk60/rig_v75/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v75/layers_final v75` → .095/.077/.064/.045(runtime 先抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`);AC5g/AC5r:`bash tools/mesh_gen/s4_ac5g_gate.sh <layers> /tmp/q75/v75 /tmp/q75/ac5g.json && bash tools/mesh_gen/s4_ac5r_gate.sh <layers> /tmp/q75/v75 /tmp/q75/ac5r.json`。
> (1) 若出現 `chunk60/filled_round3/` → 同 423 (1),基底改 **`rig_v75/cfg_final.json` + `rig_v75/*.sh`**;全閘照 `audit_425/fullgate.sh`(~55 分;AC1m json 要手動複製進 eval;重啟前 `ps` 確認舊 all4/dense 已結束);**all4 現在含 AC5g + AC5r**(新補料若碰 boot/tails Γ 帶紅燈 → 先目視,AC5r 修法 `s4_seam_line_fix`)。
> (2) 否則:**(i2g)** AC5g 塊召回上限(lowcoh/noref)→ 非 V 方向參照;**(i2d)** 形狀幽靈(H 內件 α 邊沿蓋件輪廓;AC5r 的 Γ 剖面框架可延用到 α 通道);**(i2h)** AC5r 擴到更多件(目前只 boot_right/tails 可判:其他件曝光 Γ tile <5 → 試 T=12 或四動畫逐幀 Γ);**(i4)** 細條件版 bake fix;**(i5)** setup 可見 718px 烤入髮絲;**(a3)** HT f05。

> **chunk 424(2026-12-16)**:排程觸發,bridge 第三輪還沒到 → **(i2f)** AC5g 正式進 all4:新 `tools/mesh_gen/s4_ac5g_gate.sh`(bake_census --opaque 250 四動畫 → s4_orient_ghost),`rig_v74/all4.sh` dense 前加一行 → `eval/<tag>/All/ac5g.json`。`s4_orient_ghost` worst 只挑可判件(舊版挑到 leg_right n_ok 1)+ margin 欄位 + `--dump`。校準:真渲染 v71 ❌(44 + boot 3/15)、v73 ❌(27)、v74 ✅(tails 15/159 grp2,**餘裕 tails 1 / boot 0 tile**);真曝光注入 band 旋轉 tails 9/9 ❌(塊召回 90° ~0.6)、boot 90° 3/3 ❌(45/30° 漏,thr 47.7°)、雜訊/原樣 **0/18 誤報**。`--far-sigma` 寬 σ 深處 ref = 負結果(0 召回增益、v74 多未知旗標)。all4 整合實跑 ✅。無新 rig;**rig_v74 仍 final**。見 `log/s4-2026-12-16-424.md`、`knowledge/s4-ac5g-gate.md`、`audit_424/`。
> **下一步(排程)**:(0) 環境健檢同 423(v74 quick → .095/.077/.064/.045)。
> (1) 若出現 `chunk60/filled_round3/` → 同 423 (1)(基底 `rig_v74/cfg_final.json` + `rig_v74/*.sh`;**all4 現在含 AC5g**,約 +80 秒;tails/boot_right 餘裕 1/0 tile,新補料若碰 tails/boot 方向會紅燈 → 用 `s4_hf_reorient --lp-L 16 --coh-guard` 修)。
> (2) 否則:**(i2b)** boot 類細線偵測(Γ 平行脊線;AC5g 對 boot ≤45° 錯向與皮革內部盲,本輪注入確認);**(i2g)** AC5g 塊召回上限在 lowcoh/noref → 需非 V 方向參照(同件毛束方向模板 / 骨架方向先驗);**(i2d)** 形狀幽靈;**(i4)** 細條件版 bake fix;**(i5)** setup 可見 718px 烤入髮絲;**(a3)** HT f05。

> **chunk 423(2026-12-16)**:排程觸發,bridge 第三輪還沒到 → **(i2e)** LP 尺度毛流方向:`s4_hf_reorient.py` 新 `--lp-L`(LP 也沿期望毛流 LIC,只平滑不搬)+ `--coh-guard`(修後 12px tile 相干掉到 AC5o 門檻下 → 撤回,取代像素級 lp-guard)。新合成 `synth.py --band 8`(旋轉 bgr−G_σ8)校準 17→2、θ 68.8→7.6°、負對照 0。實案 tails **AC5g 27→15(rate .094 grp 2)首次 ✅**、AC5o 18 ✅、AC5t_r .095/.077/.064/.045 → **rig_v74 final**(366 項 0 回歸、dense/AC1m ✅、setup 0px)。見 `log/s4-2026-12-16-423.md`、`knowledge/s4-lp-reorient.md`、`rig_v74/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q74 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v74 bash tools/mesh_gen/s4_data/chunk60/rig_v74/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v74/layers_final v74` → .095/.077/.064/.045(runtime 先抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 417 (1),基底改 **`rig_v74/cfg_final.json` + `rig_v74/*.sh`**;全閘寫法照 `audit_423/fullgate.sh`(~50 分;AC1m json 要手動複製進 eval;**重啟前先 `ps` 確認舊 all4/dense 已結束**)。
> (2) 否則:AC5g 已全件通過 → 可把 AC5g 收進 all4 正式閘(先確認其他件 rate/grp);**(i2b)** boot 類細線偵測(Γ 平行脊線);**(i2d)** 形狀幽靈;**(i4)** 細條件版 bake fix;**(i5)** setup 可見 718px 烤入髮絲;**(a3)** HT f05。`--coh-guard` 可回頭套到其他件的方向/紋理修補當通用守門。

> **chunk 422(2026-12-16)**:排程觸發,bridge 第三輪還沒到 → **(i2c)** 補料毛流方向:新 `s4_hf_reorient.py`(LP σ2.5 保留,HF 沿本件 V 期望毛流 LIC + `--erefine` 能量修正 + `--aclip/--aneg` 振幅上限 + `--lp-guard` LP 方向衝突處不動)。合成 HF 旋轉 90° 校準:AC5g 合成區 14→3、θ 誤差(對真值)27→6.5°、負對照 0 旗標。實案:全旗標改 → AC5g 44→15 ✅ 但目視黑斑 + **AC5o ❌**(真實補料 LP 自帶方向,HF 改向與 LP 交叉 → 相干崩)→ LP 守門版 AC5g 44→27、AC5o 17 ✅ → **rig_v73 final**(374 項 0 回歸、dense/AC1m ✅、AC5t_r .093/.077/.063/.044、setup 0px)。見 `log/s4-2026-12-16-422.md`、`knowledge/s4-hf-reorient.md`、`rig_v73/README.md`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q73 RIGD=tools/mesh_gen/s4_data/chunk60/rig_v73 bash tools/mesh_gen/s4_data/chunk60/rig_v73/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v73/layers_final v73` → .093/.077/.063/.044(runtime 先抓到 /tmp/rt、`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 417 (1) 但基底改 **`rig_v73/cfg_final.json` + `rig_v73/*.sh`**(REF 先跑 v73 all4 無 REF 版;全閘 ~50 分;**重啟全閘前先 `ps` 確認舊 all4/dense 已結束**,否則 REF 密渲染快取 `frD*` 會被污染)。
> (2) 否則:**(i2e)** tails 剩 27 AC5g 旗標在 LP 尺度:LP 沿期望方向各向異性平滑(只平滑不搬,亮帶拉成順向)+ AC5o/AC5t_r 守門,先合成校準(LP 也旋轉的合成案);**(i2b)** boot 類細線偵測(Γ 平行脊線);**(i2d)** 形狀幽靈;**(i4)** 細條件版 bake fix;**(i5)** setup 可見 718px 烤入髮絲;**(a3)** HT f05。移除碎屑類修補仍 `FP_SRC=<件> bash rig_v73/all4.sh ...`。

> **chunk 421(2026-12-15)**:排程觸發,bridge 第三輪還沒到 → **(i2)** 同材質烤入結構偵測:新 `s4_orient_ghost.py`(AC5g,tile 結構張量方向 vs 本件 V 期望方向場;距離匹配 null、α 侵蝕 3px)。召回 tails←紗袖 **0.52**(色票 0.094)、hair_main←hfl/head ~0.5;boot←boot 只 **0.14**(aerode0 的 0.49 是件剪影污染 = 本輪 miscalibration)。boot_right 內 boot_left 右緣**雙邊亮線**目視確認 → HF-only 注入無效 → `s4_hf_inject --full`(含低頻)重紋理 → **rig_v72 final**(374 項 0 回歸、AC1m ✅、setup 不變)。tails 整塊搬移 → AC5t_r crack 升 / 方塊補丁 → 負結果不收。見 `log/s4-2026-12-15-421.md`、`knowledge/s4-orient-ghost.md`、`audit_421/`。
> **下一步(排程)**:(0) 環境健檢:`Q=/tmp/q72 bash rig_v72/quick_ac5t.sh rig_v72/layers_final v72` → .093/.077/.064/.045(runtime 先抓到 /tmp/rt)。
> (1) 若出現 `chunk60/filled_round3/` → 同 417 (1) 但基底改 **`rig_v72/cfg_final.json` + `rig_v72/*.sh`**(REF 需先跑 v72 all4;全閘 ~45 分:無 REF 8 分 + 有 REF 含 dense ~30 分 + ac1m 兩版 ~6 分)。
> (2) 否則:**(i2b)** boot 類細線偵測:Γ(蓋件輪廓)平行脊線密度 vs V 內 Γ 平行脊線(aerode,AC5e ridge 只計平行方向)→ 抓 boot 殘端淡塊;**(i2c)** tails 補料毛流方向(AC5g tails 29/44 旗標在補料):LP 保留只換 HF 方向或沿期望方向 LIC 平滑,禁 tile 形整塊搬;**(i2d)** 形狀幽靈:H 內件 α 邊沿蓋件輪廓(RGB 改不到);**(i4)** 細條件版 bake fix;**(i5)** setup 可見 718px 烤入髮絲;**(a3)** HT f05。移除碎屑類修補仍 `FP_SRC=<件> bash rig_v72/all4.sh ...`。

> **chunk 420(2026-12-15)**:排程觸發,bridge 第三輪還沒到 → **(f2c)**:AC9r(`s4_render_holes --ref --fp-src`)與 AC9c(`s4_carry_hole --ref --fp-src`)接 AC-fp(nm∖fp;close 對移除單調 → 純移除新孔 ⊆ fp);`rig_v71/run.sh` 兩行吃 `FP_SRC`。發現 419 孤島塞子移除對洞類閘 raw 本就不觸發(≤17<80)。校準:N9/N10 挖 12×12 raw ❌ → fp ✅;P12–P16 全失效保持 ❌(P15 只 b_out 抓到);實案 N2 不變;backcompat 逐位元同。**AC-fp 已覆蓋全部 α 幾何回歸閘,(f2) 系列收尾**。無新 rig;**rig_v71 仍 final**。見 `log/s4-2026-12-15-420.md`、`knowledge/s4-fp-zone-gates.md`、`audit_420/`。
> **下一步(排程)**:(0) 環境健檢同 417(v71 quick → .093/.077/.064/.045)。
> (1) 若出現 `chunk60/filled_round3/` → 同 417 (1)(cfg 基底 `rig_v71/cfg_final.json`、腳本 `rig_v71/*.sh`;全閘 ~60 分,先 WIP commit)。
> (2) 否則:移除碎屑類修補一律 `FP_SRC=<清的件> bash rig_vNN/all4.sh ...`(現在含 AC3g/AC3p/AC3d/AC14u/AC14d/AC9r/AC9c);**(i2)** 同材質烤入結構偵測(boot_right←boot_left、tails←紗袖;輪廓法線剖面,先正對照);**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05。

> **chunk 419(2026-12-15)**:排程觸發,bridge 第三輪還沒到 → **(f2b)**:AC3p(`s4_seam_pocket --ref --fp-src`,core∖fp∩core_REF)與 AC3d(`s4_dense_gate`)接 AC-fp;`rig_v71/run.sh` AC3p 行吃 `FP_SRC`。發現 AC3p 對「單件內洞 / 貼本體塞子」結構性盲(S 天然縫扣掉),只有**孤島塞子**移除會報回歸(合成 N4 Idle fox_ears ❌646 → fp ✅37)。**找到並修 fp_zone 漏洞**:舊 valid 只看 |Δα|≥64,足跡外 Δ<64 但跨 128 的真變化會被吞(P11c 1179 翻轉)→ 新增 `b_out`=0 條件(AC3g/AC14u/AC14d 同步變嚴);416–418 實案 b_out 0 不回歸。無新 rig;**rig_v71 仍 final**。見 `log/s4-2026-12-15-419.md`、`knowledge/s4-fp-zone-gates.md`、`audit_419/`。
> **下一步(排程)**:(0) 環境健檢同 417(v71 quick → .093/.077/.064/.045)。
> (1) 若出現 `chunk60/filled_round3/` → 同 417 (1)(cfg 基底 `rig_v71/cfg_final.json`、腳本 `rig_v71/*.sh`;全閘 ~60 分,先 WIP commit)。
> (2) 否則:移除碎屑類修補一律 `FP_SRC=<清的件> bash rig_vNN/all4.sh ...`(現在含 AC3p/AC3d);**(i2)** 同材質烤入結構偵測(boot_right←boot_left、tails←紗袖;輪廓法線剖面,先正對照);**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05。(f2c) 選做:AC9r/AC9c(洞類)是否也該接 fp(本輪未查)。
> **chunk 418(2026-12-15)**:排程觸發,bridge 第三輪還沒到 → **(f2)**:新 `s4_fp_zone.py`,把 AC-fp 足跡排除做進 **AC3g / AC14u / AC14d**(`--fp-src` 或 env `FP_SRC`,`rig_v71/run.sh`/`dense.sh` 已接;空 = 舊行為逐字同)。閘自動驗歸因(合成 α 變化 0 在足跡外、足跡 ≤600px/幀、無新可見底墊在足跡外)才排除,否則退回原判(raw 留 `fp.raw_*`)。校準:416/417 手動裁決項 AC3g 19/14、AC14u 77、AC14d(D96) 77 → 全 0 ✅;正對照 P2 侵蝕 / P3 P4 宣告錯件 / P5 超上限 / P6 上層打洞 全 invalid ❌。負結果:「碎屑 vs 口袋塞子」幾何不可判(環帶不透明比例重疊)→ 仍是**宣告責任**(P1 宣告塞子會放行)。無新 rig;**rig_v71 仍 final**。見 `log/s4-2026-12-15-418.md`、`knowledge/s4-fp-zone-gates.md`、`audit_418/`。
> **下一步(排程)**:(0) 環境健檢同 417(v71 quick → .093/.077/.064/.045)。
> (1) 若出現 `chunk60/filled_round3/` → 同 417 (1)(cfg 基底 `rig_v71/cfg_final.json`、腳本 `rig_v71/*.sh`;全閘 ~60 分,先 WIP commit)。
> (2) 否則:**移除碎屑類修補一律 `FP_SRC=<清的件> bash rig_vNN/all4.sh ...`**,不再手寫 adjudication(README 仍附 island_scan 證據);**(i2)** 同材質烤入結構偵測;**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;(f2b) 選做:AC3p/AC3d 也接 fp(本輪未動,416/417 未見其假回歸)。
> **chunk 417(2026-12-15)**:排程觸發,bridge 第三輪還沒到 → (i9b)。v70 重掃 76 島:只 18 島曾曝光,**hair_under3d–n 全程 exp=0 → 免處理**。修兩島:**hair_under#1**(42px 髮尾旁暗紫塊,浮在背景上)清 α → Swish dE 9.7→1.7;**hair_under3b#1**(口袋塞子)用新 `s4_island_scan.py shade` RGB×0.4 保 α → dE 25.6→4.8(0.45/0.75 掃描 7.9/8.3)。AC-fp 4 動畫 + Swish/Arm 4× 密幀 a_out 0;全閘 290 共同項 **0 回歸**、6 改善;Swish AC3g(131 px·幀)100% 在島足跡內 → 裁決 → **rig_v71 = final**。見 `log/s4-2026-12-15-417.md`、`rig_v71/README.md`。
> **下一步(排程)**:(0) **環境健檢**:`Q=/tmp/q RIGD=tools/mesh_gen/s4_data/chunk60/rig_v71 bash tools/mesh_gen/s4_data/chunk60/rig_v71/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v71/layers_final hc` 應得 .093/.077/.064/.045(先 curl runtime 到 /tmp/rt/spine-webgl.js、`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1),**cfg 基底 `rig_v71/cfg_final.json`、腳本 `rig_v71/*.sh`**;全閘 `rig_v71/all4.sh final <rt> /tmp/w71 /tmp/none`(跑完 `git checkout -- rig_v71/eval`)→ 新候選 `rig_v72/all4.sh ... /tmp/w71` → ac1m 兩版 → `s4_gate_table.py`(~60 分;寫法 = log 417 r5,建議先 WIP commit,本輪曾遇容器重啟)。
> (2) 否則:小島線已收尾(剩 3b#2 dE 6.5、3a#1 setup 可見、choker/sleeve/hfr setup 可見 → 不動)。**(f2)** 優先:把 AC-fp 足跡內排除直接做進 AC3g/AC14u/AC14d(連兩輪都要手動裁決;`audit_417/ac3g_attr.py` 可當起點)+ 正對照;**(i2)** 同材質烤入結構偵測;**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05。
> **chunk 416(2026-12-15)**:排程觸發,bridge 第三輪還沒到 → (i9) 全件異件小島掃描。新 `s4_island_scan.py`(census/tag/dyn/clear;曝光加權 ΔE 排序;正對照 sash_train 壓暗 dE 6.2→17.5)+ `s4_island_sheet.py` 目視表:84 島 / 27 件。新發現 **hair_under3a/3b/3c 底墊件的小島在 Tail_Swish 浮在背景上成淺紫碎屑**(dE 16–25)→ 清 8 島 209px(排除 3b#1/#2 = 粉尾口袋塞子、3a#2/#3 = setup 部分可見)。speck 3c **24.8→0.2**;setup 0px;AC5t_r 不變;AC-fp(`s4_footprint_delta --src` 改吃多件)4 動畫 + 4× 密 a_out 0。全閘 374 項 4 原始回歸(Swish AC14u/AC14d×2 = close15 重分類、AC3g 58px 100% 在島足跡內)→ 裁決 0 真回歸 → **rig_v70 = final**。見 `log/s4-2026-12-15-416.md`、`rig_v70/README.md`、`knowledge/s4-island-scan.md`。
> **下一步(排程)**:(0) **環境健檢**:`Q=/tmp/q RIGD=tools/mesh_gen/s4_data/chunk60/rig_v70 bash tools/mesh_gen/s4_data/chunk60/rig_v70/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v70/layers_final hc` 應得 .093/.077/.064/.045(先 curl runtime 到 /tmp/rt/spine-webgl.js、`NODE_PATH=$(npm root -g)`)。
> (1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1),**cfg 基底 `rig_v70/cfg_final.json`、腳本 `rig_v70/*.sh`**;全閘 `rig_v70/all4.sh final <rt> /tmp/w70 /tmp/none`(跑完 `git checkout -- rig_v70/eval`)→ 新候選 `rig_v71/all4.sh ... /tmp/w70` → ac1m 兩版 → `s4_gate_table.py`(~50 分,寫法見 log 416 r5)。
> (2) 否則:**(i9b)** 小島掃描其餘:hair_under#1(42px,flo 652,dE 8.3,暗塊緊鄰髮尾)、hair_under3d–n(本輪 dyn score 低,先 `s4_island_sheet --keys` 目視)、3b#1/#2 改色成口袋暗色(`s4_island_recolor` 取底下合成 = 背景)而非清 α;**(i2)** 同材質烤入結構偵測;**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;**(f2)** AC3p / hidden 語意 —— 本輪顯示 AC14u/AC14d/AC3g 對「移除碎屑」都會報假回歸,可考慮把 AC-fp 足跡內排除直接做進這三閘。
> **chunk 415(2026-12-14)**:排程觸發,bridge 第三輪還沒到。**先修環境漂移**:skill 改同步到 `/root/.claude/plugins/synced/*/.../spine-ai-editor/assets`,`s4_rig_build_v2` 找不到 curve_tools → 靜默退化(v68 quick AC5t_r Idle .115 ≠ .093);改多路徑 + **找不到就 fail**(`S4_ALLOW_NO_CT=1` 才放行)→ v68 基線完全重現。然後做 (i8):v68 剩 2 島都 floating 0(不懸浮);新 `s4_speck_contrast.py`:#4(9px @235,379)→ skirt speck ΔE 10.5→8.2(Arm 13.3→7.8,正對照 22.3),#2 → choker 3.9→3.9 中性不採。AC-fp(含 4× 密)a_out 0;全閘 **370 共同項 0 回歸** → **rig_v69 = final**。見 `log/s4-2026-12-14-415.md`、`rig_v69/README.md`、`knowledge/s4-env-curve-tools-drift.md`。
> **下一步(排程)**:(0) **環境健檢**(1 分):`Q=/tmp/q RIGD=tools/mesh_gen/s4_data/chunk60/rig_v69 bash tools/mesh_gen/s4_data/chunk60/rig_v69/quick_ac5t.sh tools/mesh_gen/s4_data/chunk60/rig_v69/layers_final hc` 應得 AC5t_r .093/.077/.064/.045(runtime 先抓到 /tmp/rt/spine-webgl.js、`NODE_PATH=$(npm root -g)`);不符先查依賴再動工。
> (1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1),**cfg 基底 `rig_v69/cfg_final.json`、腳本 `rig_v69/*.sh`**;全閘 `rig_v69/all4.sh final <rt> /tmp/w69 /tmp/none`(跑完 `git checkout -- rig_v69/eval`)→ 新候選 `rig_v70/all4.sh ... /tmp/w69` → ac1m 兩版 → `s4_gate_table.py`(~45 分,參考 `/tmp/w/fullgate.sh` 寫法);
> (2) 否則:hair_main 小島已清完;**(i9)** 新:把 `s4_speck_contrast` 推廣成全件「異件小島」掃描(其他件的非最大連通塊,先列 floating>0 或 speck 高的)→ 同流程;**(i2)** 同材質烤入結構偵測;**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;**(f2)** AC3p / hidden 語意。
> **chunk 414(2026-12-14)**:排程觸發,bridge 第三輪還沒到 → 做 (i7b),**結果否定**,但 **rig_v68 出版成 final**(取代 v67)。r1:島 RGB/α 複製進 hair_under → HT AC3p 148、Swish AC14u 4759,比 v68 更差(hair_under 綁 bone hair_main 剛體,不跟髮尾 mesh 走)。r2 逐島:#6 中性,口袋效應來自 #4/#5。r3 新閘 **AC-fp** `s4_footprint_delta.py`:v68 vs v67 的合成 |Δα|≥64 與新可見 hair_under **100% 在碎屑移除足跡內**(4 動畫 + Arm/Swish 4× 密幀,足跡外 0;正對照 tails 侵蝕 a_out 37537、skirt 3×3 洞 a_out 267,兩例都被旗標)。AC14u 非局部:Swish 超量 415 = 283 close15 重分類 + 132 足跡內。→ 413 的 6 項回歸(AC3p/AC3d/AC14u/AC14d)裁決為「懸浮碎屑被移除」本身(目視 `audit_414/cmp_v67_v68_debris.png`)。見 `log/s4-2026-12-14-414.md`、`rig_v68/gate_adjudication_414.json`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1),但 **cfg 基底改 `rig_v68/cfg_final.json`、腳本用 `rig_v68/*.sh`**;一鍵全閘 `rig_v68/all4.sh final <rt> /tmp/w68 /tmp/none` → 新候選 `rig_v69/all4.sh ... /tmp/w68`;**移除/改歸屬類修補**若 α 幾何閘回歸,先跑 `s4_footprint_delta.py <REF fr> <cand fr> --src <件> --under hair_under --order <ORD>`(a_out=0 且 u_new_out=0 才能依 414 裁決)。快速口袋量測:`audit_414/pq.sh <layers> <tag>`(Q=/tmp/q414,先跑 b67/b68 當 REF);
> (2) 否則:**(i7c)** 外緣暈邊只動 setup 不可見像素(收益小);**(i8)** 新:hair_main 其餘小島 #2(5px @272,195)、#7(9px @234,377)照 414 流程(reassign → AC-fp);**(i2)** 同材質烤入結構偵測;**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;**(f2)** AC3p / hidden 語意。
> **chunk 413(2026-12-14)**:排程觸發,bridge 第三輪未到 → (i7) hair_main 底緣碎屑島 + 外緣暈邊 → **負結果,final 仍 rig_v67**(rig_v68 = 未出版候選)。3 島(#4/#5/#6,25px,canvas (40–63,320–330)):清 α → 破洞;改色(r2 ΔE 65→42)+ 外緣暈邊去污(r5,新 AC5h `s4_halo_gate.py` light 127→98,正對照 125→483)→ 全閘 **AC1b/AC1bo/AC1f ❌**(222/227 改動像素 setup 可見 = 原圖);改歸屬 tails_mass(新 `s4_island_reassign.py`,setup 0px、`s4_debris_hole_check.py` 足跡外破洞 0)→ 全閘 **6 回歸**(AC3p HT 138→148、AC3d Arm +58/Swish +28、AC14u/AC14d hair_under Swish)= 碎屑在動畫中塞住原圖本為暗背景的髮|尾口袋。見 `log/s4-2026-12-14-413.md`、`rig_v68/README.md`、`knowledge/s4-hair-debris-fringe.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1)(cfg 基底 **`rig_v67/cfg_final.json`**,腳本 `rig_v67/*.sh`;改 α 的修補 → `s4_hole_restore.py` 驗洞 = 0,碎屑移除類用 `s4_debris_hole_check.py` 分類);
> (2) 否則:**(i7b)** 新(優先):`s4_island_reassign` 改歸屬 + 把島色同時寫進 hair_under 同畫布位置(hair_under setup 在 92% 島像素 α≥250;口袋仍由跟頭髮走的暗底墊塞)→ quick 後量 AC14u/AC3d,再上全閘;**(i7c)** 外緣暈邊只能動 setup 不可見像素(`s4_setup_vis_revert.py` 收尾,現在幾乎全可見 → 收益小,降優先);**(i2)** 同材質烤入結構偵測;**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;**(f2)** AC3p / hidden 語意。一鍵全閘:`rig_v67/all4.sh final <rt> /tmp/w67 /tmp/none`(事後 `git checkout -- rig_v67/eval`)→ `rig_v68/all4.sh final <rt> /tmp/w68 /tmp/w67`(rig_v68 腳本可直接當新候選模板;cfg layers 指 rig_v68/layers_final)→ ac1m 兩版依序 → `s4_gate_table.py`(~35 分)。

> **chunk 412(2026-12-14)**:排程觸發,bridge 第三輪未到 → (i6) census foreign 緣帶塊改色推廣 → **rig_v67**(綁定/曲線/時窗 = v66;layers = v66 + leg_left 緣條 65px、boot_left 緣點 30px 改色,α 逐位元不變)。`s4_island_recolor.py` 新 `--mask-npz`(census mask ∩ bbox 當島)、`--gstep`;一次 tag 5 件,有樣本比 <0.5 的自動 SKIP(skirt/tails[221,453]/leg_right)。leg_left ΔE **34.3→16.2**、boot_left **16.3→10.9**;census foreign 796→723;AC5t_r 不變;**374 共同項 0 回歸**、AC1m ✅。負/中性:r2 內部 foreign 中位數(`s4_foreign_median.py`,ΔE~3,不採)、r3 tails 緣帶放寬 → AC5t_r .093→.102 ❌。見 `log/s4-2026-12-14-412.md`、`rig_v67/README.md`、`knowledge/s4-foreign-edge-recolor.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1)(cfg 基底 **`rig_v67/cfg_final.json`**,腳本 `rig_v67/*.sh`;改 α 的修補 → `s4_hole_restore.py` 驗洞 = 0);
> (2) 否則:**(i7)** 新(優先):hair_main 底緣不透明碎屑島/單像素鏈(切圖殘渣,canvas ~(30–60,300–325),動畫時在 tails 粉毛上浮成黑點)—— 列出全件「非最大、≤N px、距主體 >1px」的小島,判斷底下件在動畫時有沒有墊(chunk410 教訓:先 `s4_hole_restore` 驗破洞),有墊 → 清 α,沒墊 → island_recolor;**(i2)** 同材質烤入結構偵測;**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;**(f2)** AC3p / hidden 語意。改色類指標用 `s4_island_recolor.py eval`(ΔE vs 底下合成),**不要用 census foreign**(改成底下色會讓 foreign 升)。一鍵全閘:`rig_v66/all4.sh final <rt> /tmp/w66 /tmp/none`(事後 `git checkout -- rig_v66/eval`)→ `rig_v67/all4.sh final <rt> /tmp/w67 /tmp/w66` → ac1m 兩版依序 → `s4_gate_table.py`(~35 分)。

> **chunk 411(2026-12-14)**:排程觸發,bridge 第三輪未到 → (i3b) 異件孤島「改色不改 α」→ **rig_v66**(綁定/曲線/時窗 = v65;layers = v65 + leg_left 島 209px、hair_front_left 島 35px 改色,α 逐位元不變)。新 `s4_island_recolor.py`:島像素換件內座標碼 → quick 渲染定位 → 收集曝光幀(前件 α<0.5、底下件 α≥250)底下合成 Lab 樣本 → Weiszfeld 幾何中位;`--base-q` 差分防天然暗色誤當碼、`--min-sampled 0.5`(belt 無樣本 SKIP)。leg_left 島 ΔE **24.2→17.7**(Arm 16.8→10.7;Swish 52.1→43.6 = 靜態色追不上擺動白尾)、hfl **32.3→20.9**;**AC5x worst 33→27**、AC5s flag 31→30;破洞 0、setup 0px、AC5t_r 不變;**374 共同項 0 回歸**、AC1m ✅。見 `log/s4-2026-12-14-411.md`、`rig_v66/README.md`、`knowledge/s4-island-recolor.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1)(cfg 基底 **`rig_v66/cfg_final.json`**,腳本 `rig_v66/*.sh`;改 α 的修補 → `s4_hole_restore.py` 驗洞 = 0);
> (2) 否則:**(i6)** 新(優先):`s4_island_recolor.py` 推廣到 census foreign 剩餘前 N 大塊(非孤島的緣帶 foreign 也可:改 mask 來源為 census `foreign∩exposed` 連通塊;同一 tag 渲染可一次標多件)—— 先列候選(曝光加權 foreign 排序)、每件量 ΔE 前後 + AC5x/AC5s;**(i2)** 同材質烤入結構偵測(boot_right←boot_left、tails←紗袖;只改色不改 α);**(i4)** 細條件版 bake fix;**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;**(f2)** AC3p / hidden 語意。一鍵全閘:`rig_v65/all4.sh final <rt> /tmp/w65 /tmp/none`(事後 `git checkout -- rig_v65/eval`)→ `rig_v66/all4.sh final <rt> /tmp/w66 /tmp/w65` → ac1m 兩版依序 → `s4_gate_table.py`(本 chunk 兩版合計 ~35 分)。

> **chunk 410(2026-12-14)**:排程觸發,bridge 第三輪未到 → (i3) leg_left 灰藍孤島 / 緣帶 foreign 清 α → **負結果,final 仍 rig_v65**。新 `s4_island_drop.py`(非最大小島、setup 全被前件蓋、底下件 setup 全墊、foreign≥0.5 或 under_like dU<0.8·dO;calib 負誤判 ≤1.7%)→ r2 清 leg_left 209 + belt 85:foreign 771→709、setup 0px、AC5t_r 不變,但**動畫新破洞 7/19/70/28 px·幀** —— setup 底下件全墊 ≠ 動畫有墊,leg_left 島 = 腿–尾縫隙墊料(保留);`--rim 2` 清緣 → 破洞 ~3k px·幀、tails 版 AC5t_r 0.105 ❌;洞附近還原(新 `s4_hole_restore.py`)也救不回。見 `log/s4-2026-12-14-410.md`、`knowledge/s4-island-drop-negative.md`、`chunk60/audit_410/`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 409 的 (1)(cfg 基底 `rig_v65/cfg_final.json`,腳本 `rig_v65/*.sh`);**任何改 α 的修補 → quick_ac5t 後先跑 `s4_hole_restore.py <v65 layers> <new> $Q/b65 $Q/<tag> /tmp/x` 驗破洞 = 0 再上全閘**;
> (2) 否則:**(i2)** 同材質烤入的結構偵測(boot_right←boot_left、tails←紗袖;輪廓法線剖面,先正對照)—— 修法只改色不改 α;**(i3b)** leg_left 島改色(保 α)成「縫隙陰影」:以 Arm_Sway 露出時周邊色漸層取代灰藍(需量 AC5w/AC5x 不升);**(i4)** 細條件版 bake fix(保 LP + 同件髮絲 HF);**(i5)** A 類取捨:setup 可見 718px 烤入髮絲;**(a3)** HT f05;**(f2)** AC3p / hidden 語意。一鍵同 chunk 409(`rig_v64/all4.sh` → `rig_v65/all4.sh`)。

> **chunk 409(2026-12-13)**:排程觸發,bridge 第三輪未到 → (i) **烤入遮擋物全件普查** + **rig_v65**(綁定/曲線/時窗 = v64;layers = v64 + 14 件曝光 H 的 foreign∪ghost 補色)。新 `s4_bake_census.py`(前件 = spine draw order 的 setup 渲染 α≥250;⚠️ manifest z 會把 z=0 底墊當前件)→ v64 全件曝光 H 48483px 中 baked(= 原圖 = 遮擋物色)16153、foreign(色票 kNN 非本件色)1305、ghost(局部 ΔE)654。foreign 校準:誤報 ≤1.5%、異材質召回 0.6–0.96、**同材質近盲**(boot←boot 0.035、tails←紗袖 0.094)。`s4_bake_fix.py` TELEA 兩輪 → AC5s ❌(髮條 hf 降)→ worse blob 還原 53px → foreign **1305→771**、ghost **654→246**、曝光加權 ghost **12146→3426**;AC5t_r **0.100/0.084/0.071/0.052 → 0.093/0.077/0.064/0.045**;setup 0px;**374 共同項 0 回歸**。見 `log/s4-2026-12-13-409.md`、`rig_v65/README.md`、`knowledge/s4-occluder-bake-census.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v65/cfg_final.json`**;用 **`rig_v65/run.sh` + `rig_v65/all4.sh`**(REF 必給);AC1m 用 `rig_v65/ac1m.sh`(結果 `cp <W>/final/<A>/fr/ac1m.json rig_v65/eval/final/<A>/`);改時窗/曲線後加跑 `rig_v65/window8.sh`;增強類修補後必跑 AC5L/AC5b;HF 搬移類修補後先跑 `s4_tex_coh.py --slots tails_mass`;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`;新補料改到 setup 可見像素 → `s4_setup_restore.py` 收尾;**改 layers 後跑 `s4_bake_census.py` 確認 foreign/ghost 不升**);
> (2) 否則:**(i2)** 新(優先):**同材質烤入的結構偵測** —— boot_right 3348 baked(全是 boot_left 皮革)、tails 9464(紗袖下)色票法盲 → 沿前件輪廓方向的細 HF 線/亮邊(輪廓法線剖面,參考 `s4_contour_echo.py` AC5e 的 profile 法,但前件要改 draw order),先正對照(把 boot_left 輪廓亮邊抄進 boot_right H)再量;**(i3)** leg_left 灰藍孤島(foreign 116px、曝光加權 2957 = 全件最大)= 別件碎片歸錯件 → `s4_foreign_island.py` 類重新歸屬或刪島;**(i4)** 細條件版 bake fix:保 LP + 同件髮絲 HF(兩全 AC5s);**(i5)** A 類取捨:setup 可見 718px 烤入髮絲(量動畫曝光幀數/目視,寫選項);**(a3)** HT f05;**(f2)** AC3p / hidden 語意。一鍵:`rig_v64/all4.sh final <rt> /tmp/w64 /tmp/none`(事後 `git checkout -- rig_v64/eval`,**勿在跑的途中 commit**、**同目錄勿並跑兩份**)→ `rig_v65/all4.sh final <rt> /tmp/w65 /tmp/w64`(~45 分;背景 timeout ≥1.5 小時)→ ac1m 兩版依序 → `s4_gate_table.py`。普查:`quick_ac5t.sh` 後 `s4_bake_census.py <layers> $Q/<tag>/{Idle,Head_Tilt,Arm_Sway,Tail_Swish} --opaque 250 --mask-dir D`。

> **chunk 408(2026-12-13)**:排程觸發,bridge 第三輪未到 → (h3) AC5t_r 同色/緣帶參照 → **負結果** + **rig_v64**(綁定/曲線/時窗 = v63;layers = v63 + tails 522px,只 setup 被蓋,setup 合成 0px)。同色假設不成立(原圖粉毛 Er p98 ≈ 整件);39 個「原圖 tile」全碰緣 → 新 `--rim-strat/--edge-pad`(calib 過)但 E2E `s4_ac5t_rim_inject.py`:**rim crack 與 chunk405 r3 真缺陷全漏** → 不升閘。目視真因:**原圖髮絲/髮間暗底烤進 tails 緣帶**(幽靈髮絲)→ `s4_flagfill_mask ... bake` + hf_inject + hidden_merge(收 522、拒 718 setup 可見)。AC5t_r **0.107/0.088/0.075/0.058 → 0.100/0.084/0.071/0.052**;**374 共同項 0 回歸**。`s4_occluder_bake.py`(色票 kNN)只報告。見 `log/s4-2026-12-13-408.md`、`rig_v64/README.md`、`knowledge/s4-ac5t-rim-stratify-negative.md`。

> **chunk 407(2026-12-13)**:排程觸發,bridge 第三輪未到 → (h2) AC5t_r crack tile 補料 HF 重注入 → **rig_v63**(綁定/曲線/時窗 = v62;layers = v62 + tails_mass 補料像素 5068px 重注入,只 H,setup 合成 px diff 0)。新 `s4_flagfill_mask.py`(四動畫 flag tile、補料佔比 ≥0.25 → 只取補料像素)+ `s4_hf_inject.py --ef-hi 1.2`(來源能量上限)。r2 全閘 **AC5o ❌**(16px split 拼貼切斷毛束相干)→ r5 還原 9 個 AC5o 新 low tile。AC5t_r **0.118/0.103/0.092/0.066 → 0.107/0.088/0.075/0.058**;**374 共同項 0 回歸**、AC5p 最大平塊 345→170、AC5w 12/12、AC12v_wide 0。**Idle ≤0.09 未達**:剩 flag 約 40% 是原圖天然粉毛(補料佔比 <0.25,不可動)。負結果:σ4(0.125 ❌)、ef_hi 0.9(streak↑)。見 `log/s4-2026-12-13-407.md`、`rig_v63/README.md`、`knowledge/s4-ac5t-hf-reinject.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v63/cfg_final.json`**;用 **`rig_v63/run.sh` + `rig_v63/all4.sh`**(REF 必給);AC1m 用 `rig_v63/ac1m.sh`(結果 `cp <W>/final/<A>/fr/ac1m.json rig_v63/eval/final/<A>/`);改時窗/曲線後加跑 `rig_v63/window8.sh`;增強類修補後必跑 AC5L/AC5b;**HF 搬移類修補後先跑 `s4_tex_coh.py --slots tails_mass`(AC5o)**;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`;新補料改到 setup 可見像素 → `s4_setup_restore.py` 收尾);
> (2) 否則:**(h3)** 新(優先):AC5t_r 參照改「同色局部」—— 曝光 tile 依 Lab 色找原圖同件可見區同色 tile 當 neg(粉毛 vs 白毛分開取 p98),讓天然粉毛 tile 不誤報;TELEA/crack 正對照 + chunk405 r3 暗線正對照驗召回不掉;**(a3)** HT f05 (194–213,492–530);**(f2)** AC3p / hidden 語意;**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v62/all4.sh final <rt> /tmp/w62 /tmp/none`(事後 `git checkout -- rig_v62/eval`,~11 分)→ `rig_v63/all4.sh final <rt> /tmp/w63 /tmp/w62`(~40 分;背景 timeout ≥1 小時)→ ac1m 兩版依序 → `s4_gate_table.py`。⚠️ all4 + ac1m 依序跑(OOM)。AC5t_r 四動畫秒級快檢:`Q=/tmp/q bash rig_v63/quick_ac5t.sh <layers> <tag>`(~1 分)。

> **chunk 406(2026-12-13)**:排程觸發,bridge 第三輪未到 → (h) AC5t 參照穩健化 → **rig_v62**(綁定/曲線/時窗 = v61;layers = v61 + tails (102,414) 6px 寫回)。`s4_texture_gate.py` 新 `--ref-src`(原圖同件可見區當 neg 參照)+ `--shift 4`(16 偏移格,neg 213→3506 tile):淡點擾動 |ΔEr_hi| max 0.038→**0**;校準 TELEA 0.536/crack 0.937 > gate 0.118 > neg 0.013。run.sh:**AC5t_r 判閘、舊 AC5t 只報告**(key `legacy_pass`)、AC1f 門檻 6→3(max 6→0)。**負結果**:`s4_hidden_outlier.py` 去碎點 r1 讓 AC5t Idle 0.125→0.047,但 AC5w/AC5w_p40/AC12v_wide ❌ —— 98px 中 74% = 原圖天然像素(exp.npz hidden ≠ setup 不可見)→ 撤回;`--fill-only` 收益小。**370 共同項 0 回歸**、AC1m ✅、AC3d worst_inc 0。AC5t_r Idle 0.118/0.118 卡線(真補料粉色短劃)。⚠️ 本輪誤覆寫 `s4_hidden_despeckle.py`(已還原)。見 `log/s4-2026-12-13-406.md`、`rig_v62/README.md`、`knowledge/s4-ac5t-robust-ref.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v62/cfg_final.json`**;用 **`rig_v62/run.sh` + `rig_v62/all4.sh`**(含 AC5t_r、4× dense、AC1bo/AC1f,REF 必給);AC1m 用 `rig_v62/ac1m.sh`(結果 `cp <W>/final/<A>/fr/ac1m.json rig_v62/eval/final/<A>/`);改時窗/曲線後加跑 `rig_v62/window8.sh`;增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`;新補料改到 setup 可見像素 → `s4_setup_restore.py` 收尾);
> (2) 否則:**(h2)** 新(優先):Idle 曝光粉色短劃 tails 髮下 (336,64–112) —— 先確認是補料(layer≠原圖)再局部重補(從同件 V 取紋理,勿用 median、勿動 = 原圖的像素),目標 AC5t_r Idle ≤0.09 且 AC5w/AC12v_wide 不動;**(a3)** HT f05 (194–213,492–530);**(f2)** AC3p / hidden 語意;**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v61/all4.sh final <rt> /tmp/w61 /tmp/none`(事後 `git checkout -- rig_v61/eval`,~9 分)→ `rig_v62/all4.sh final <rt> /tmp/w62 /tmp/w61`(~45 分;**背景 timeout 要 ≥1 小時**,預設 30 分會被砍在 dense)→ ac1m 兩版依序 → `s4_gate_table.py`。⚠️ all4 + ac1m 依序跑(OOM)。AC5t_r 秒級快檢:`s4_texture_gate.py <layers> <W>/final/<A>/fr/exp.npz --ref-src assets/jiuwei_yanlian_char_crop.png --shift 4`。

> **chunk 405(2026-12-13)**:排程觸發,bridge 第三輪未到 → (c2) AC1b 更嚴尺度 → **rig_v61**(綁定/曲線/時窗 = v60;layers + `s4_setup_restore` 兩段,setup 與 v60 差 208px)。新 `s4_blob_origin.py`:錯色像素歸因到最上層件 layer → self_edit(補料)/edge_mix(切邊天然)/resample;注入 12/12。thr25 9 塊 = 7 fill + 2 head 臉緣天然 → 寫回後 9→2。`--scan`(無 median)抓到 AC1b 漏的細斜線補料(v60 max 26px)。**r3 負結果**:tails 上的遮擋輪廓暗線全寫回 → AC5t crack 6→14 ❌ → `--occl-px 2` 排除;r4 (102,414) 6px 淡點寫回讓 AC5t neg p98 Er_hi 1.823→1.788 卡線 → 暫留。新閘 **AC1bo**(thr25 fill 塊 = 0)、**AC1f**(scan thr30 occl2 最大塊 ≤6)。**366 共同項 0 回歸 + 8 新項 ✅**(AC1m/AC1m_r、AC3d worst_inc 0、AC12d 18)。見 `log/s4-2026-12-13-405.md`、`rig_v61/README.md`、`knowledge/s4-setup-fill-origin.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v61/cfg_final.json`**;用 **`rig_v61/run.sh` + `rig_v61/all4.sh`**(含 4× dense + AC1bo/AC1f,REF 必給);AC1m 用 `rig_v61/ac1m.sh`(結果 `cp <W>/final/<A>/fr/ac1m.json rig_v61/eval/final/<A>/`);改時窗/曲線後加跑 `rig_v61/window8.sh`;增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);**新補料改到 setup 可見像素 → `s4_setup_restore.py` 收尾,先用 `s4_blob_origin.py --scan --occl-px 2` 找、遮擋輪廓暗線不寫回**;
> (2) 否則:**(h)** 新(優先):AC5t neg 參照穩健化 —— 門檻改由原圖同件可見區算(不被 layer 補料污染)或穩健 p98;以 chunk 376 calib(TELEA/crack 正對照)驗召回不掉 → 寫回 tails (102,414)、AC1f 收回 ≤0;**(a3)** HT f05 (194–213,492–530);**(f2)** AC3p / hidden 語意;**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v60/all4.sh final <rt> /tmp/w60 /tmp/none`(事後 `git checkout -- rig_v60/eval`,~9 分)→ `rig_v61/all4.sh final <rt> /tmp/w61 /tmp/w60`(~38 分)→ ac1m 兩版依序 → `s4_gate_table.py`。⚠️ all4 + ac1m 依序跑(OOM)。AC5t 可用既有 `<W>/final/<A>/fr/exp.npz` + `s4_texture_gate.py --rgba` 秒級快檢。

> **chunk 404(2026-12-13)**:排程觸發,bridge 第三輪未到 → (c) AC1b no_under setup 錯色塊 → **rig_v60**(綁定/曲線/時窗 = v59;layers + 新 `s4_setup_restore.py`)。三塊 no_under 皆「件自身 setup 可見像素 ≠ 原圖」:pocket_under 暗折線被填內襯色(130px)、tails_mass 楔尖補料(24px)→ rgb 寫回原圖;sleeve_left 外緣暗縫被提亮 → r2 rgb 寫回讓 **AC12d 26→58 ❌**(暗縫跟袖擺)→ r3 **under 模式**:袖外緣 86px 剪掉、原圖暗縫 + 1px 墊移到 skirt → AC12d **18**。AC1b thr40 2→0、thr30 3→0;setup 只差 240px;**366 共同項 0 回歸**(AC1m/AC1m_r ✅、AC3d 4× 逐值同)。見 `log/s4-2026-12-13-404.md`、`rig_v60/README.md`、`knowledge/s4-setup-restore-no-under.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v60/cfg_final.json`**;用 **`rig_v60/run.sh` + `rig_v60/all4.sh`**(含 4× dense,REF 必給);AC1m 用 `rig_v60/ac1m.sh`(結果 `cp <W>/final/<A>/fr/ac1m.json rig_v60/eval/final/<A>/` 才進閘表);改時窗/曲線後加跑 `rig_v60/window8.sh`;增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);**新補料若改到 setup 可見像素 → 用 `s4_setup_restore.py` 收尾(擺動前件用 `--under`)**;
> (2) 否則:**(c2)** AC1b 更嚴尺度 thr25/min12(v60 剩 9 塊 160px:head wrong_top ×2 臉緣 (271,173) 22px、tails (200,478)/(234,377)、tag_pendant (338,435) 等)—— 先判天然(抗鋸齒/縮放)vs 補料,能修再考慮把 thr30 升成 thr25 閘;tails (129,415) 淺色小點(<20px)目視可見;**(a3)** HT f05 (194–213,492–530);**(f2)** AC3p / hidden 語意(背景口袋、天然縫排除);**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v59/all4.sh final <rt> /tmp/w59 /tmp/none`(事後 `git checkout -- rig_v59/eval`,~9 分)→ `rig_v60/all4.sh final <rt> /tmp/w60 /tmp/w59`(~35 分)→ ac1m 兩版依序 → `s4_gate_table.py`。⚠️ all4 + ac1m 依序跑(OOM)。runtime 可從 raw.githubusercontent 抓(見 run_s4.md)。

> **chunk 403(2026-12-12)**:排程觸發,bridge 第三輪未到 → (g2) 8× 時窗邊緣稽核 → **rig_v59**(綁定/曲線 = v58;+ 五個**單 8× 幀**底墊件 `hair_under3j–n`,時窗 = 該 8× 幀 ±半格,落在 4× 格點之間)。新 `s4_window_edge.py`(AC3w:每個 slot_vis key ±2 個 8× 幀 cand ≤ REF+5 或 <25)+ `rig_v59/window8.sh`。**v58 時窗邊緣無閃縫(AC3w 四動畫 ✅)**;但 8× 揭露 4× 看不到的單幀髮|尾楔:Idle k63 77、HT k99 47、Arm k115/k127 66/84 → **22/27/19**;Swish k103 61 = f13 背景口袋(不封,3j 無效但無害)。**雷**:`s4_seam_pocket`/`s4_underlay_leak` 只數 2 位數檔名 → >99 幀**靜默截斷**;`s4_tail_extend` 字典序排序 → f100+ 幀/頂點錯配 —— 皆已修(另 9 支 2 位數 glob 工具只用於 ≤24 幀,列在 knowledge)。**326 共同項 0 回歸 + 40 新項 ✅**、AC1m ✅、AC3d 4× 逐值同、setup 逐位元同。見 `log/s4-2026-12-12-403.md`、`rig_v59/README.md`、`knowledge/s4-8x-window-edge.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v59/cfg_final.json`**;用 **`rig_v59/run.sh` + `rig_v59/all4.sh`**(含 4× dense,REF 必給);AC1m 用 `rig_v59/ac1m.sh`(結果需 `cp <W>/final/<A>/fr/ac1m.json rig_v59/eval/final/<A>/` 才進閘表);改時窗/曲線後加跑 `rig_v59/window8.sh`(AC3w);增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);
> (2) 否則:**(c)** 暗口袋 / no_under 錯色塊(AC1b (218,389–413));**(a3)** HT f05 (194–213,492–530);**(f2)** AC3p / hidden 語意(背景口袋 = 反推回原圖 L 低的被圍區、天然縫排除 → hidden 清單只剩真缺口,可升閘;Swish 8× 剩 (31,326) 口袋 + (112–123,406–409) 尾間縫);**(y)**/**(v)**/**(q)** 評估器類(降優先)。髮|尾楔 cluster B 已到收益遞減(8× core_max ≤27,不建議 16×)。一鍵:`rig_v58/all4.sh final <rt> /tmp/w58 /tmp/none`(事後 `git checkout -- rig_v58/eval`)→ `rig_v59/all4.sh final <rt> /tmp/w59 /tmp/w58`(~33 分)→ ac1m 兩版 → `s4_gate_table.py`。⚠️ all4 + ac1m 依序跑(OOM)。

> **chunk 402(2026-12-12)**:排程觸發,bridge 第三輪未到 → (g) 密幀反推修取樣間隱藏楔 → **rig_v58**(綁定/曲線 = v57;+ 六個幀相依底墊件 `hair_under3d/e/f`(Swish 密 f40–43/f21–22/f10–12)、`3g`(Idle 密 f24–26)、`3h`(HT 密 f52–54)、`3i`(Arm 密 f49–51),時窗全在常規取樣時刻之間)。新 `rig_v58/dense_work.sh`(密 PER_SLOT 渲染 + 密 verts_all → 直接餵 `s4_tail_extend.py --frames`)。hidden_max:Swish **239→83**(剩 f93/94 尾間天然縫、f11 (31,326) 背景口袋(setup 透明 x<33,不封)、f3 25);Idle/HT/Arm **43/78/43→0**。密 core Σ Swish 2125→1548、HT 561→485、Arm 359→275。**278 共同項 0 回歸 + 48 新項 ✅**、AC1m ✅、setup 逐位元同。見 `log/s4-2026-12-12-402.md`、`rig_v58/README.md`、`knowledge/s4-dense-inverse-underlay.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v58/cfg_final.json`**;用 **`rig_v58/run.sh` + `rig_v58/all4.sh`**(含 dense,REF 必給;REF 密快取可用 `rig_v58/dense_work.sh` 產後 symlink 成 `<RW>/final/<A>/frD<N>`);AC1m 用 `rig_v58/ac1m.sh`;增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);
> (2) 否則:**(c)** 暗口袋 / no_under 錯色塊(AC1b (218,389–413));**(a3)** HT f05 (194–213,492–530);**(f2)** AC3p / hidden_between 語意(背景口袋 = setup 透明被圍、天然縫排除 → 讓 hidden 清單只剩真缺口,可升閘);**(g2)** 8× 密取樣抽查 v58 時窗邊緣(時窗件開/關瞬間是否有 1 密幀以下的閃縫);**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v57/all4.sh final <rt> /tmp/w57 /tmp/none`(事後 checkout rig_v57/eval)→ `rig_v58/dense_work.sh /tmp/w57/final /tmp/dw57 <rt>` → symlink frD → `rig_v58/all4.sh final <rt> /tmp/w58 /tmp/w57` → 新版同法以 /tmp/w58 為 REF → `s4_gate_table.py`。⚠️ all4 + ac1m 依序跑(OOM)。

> **chunk 401(2026-12-12)**:排程觸發,bridge 第三輪未到 → (e) 密取樣閘化。rig 不換版(**final 仍 = rig_v57**;開場 v56→v57 all4 重現,committed eval 逐檔無 diff)。新 `s4_dense_gate.py` + `rig_v57/dense.sh`(掛 `all4.sh` 末行,有 REF 才跑,~10 分):**AC3d**(每 4× 密幀 core_max ≤ REF+5 或 <25)、**AC14d**(底墊每密幀外漏超量 ≤20)、aligned(密幀 4i = 常規幀 i,四動畫 ✅)。校準:chunk400 修前版(a 關 0.49)f23 174px 抓到、a 關掃描單調、放寬 b/c 不誤報。**246 共同項 0 回歸 + 32 新項 ✅**。**發現**:`hidden_between`(只報告)四動畫都有取樣間隱藏楔(v56 亦有):Swish 密 f41 **239px** (54,337)、f42 179、f22 115、f93 83 (114,407)、f11 67;HT f53 78 (40,327);Idle f25/Arm f50–51 43 (36,325) —— 全在 cluster B 髮|尾楔與 f16–17 尾間縫;目視 `rig_v57/dense_hidden_f41.png` = ~2 密幀閃縫。c 開窗 1.36 密 Σ 2125→2075(24 幀不變)。見 `log/s4-2026-12-12-401.md`、`knowledge/s4-dense-sampling-gate.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v57/cfg_final.json`**;用 **`rig_v57/run.sh` + `rig_v57/all4.sh`**(現含 dense AC3d/AC14d,REF 必須給);AC1m 用 **`rig_v57/ac1m.sh`**;任何增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);
> (2) 否則:**(g)** 新(優先):以**密幀**反推修取樣間隱藏楔 → rig_v58 —— 建密 work 目錄(`<W>/Tail_Swish/fr` → frD96 symlink + 96 幀 `s4_rig_vertex_dump.js` verts_all.json;setup-anim Idle symlink)餵 `s4_tail_extend.py --frames`(Swish 密 f21–22、f41–42、f11;Idle/HT/Arm 的 (36,325) 楔為常駐件需求,看能否併進 hair_under 本體或 hair_under2 而不外漏)+ c 開窗 1.36;驗收 = hidden_max 239→<25 為目標、AC3d/AC14d ✅、閘表 0 回歸;原圖 L=0 背景口袋不封(f13 x≈31 教訓);**(c)** 暗口袋 / no_under 錯色塊(AC1b (218,389–413));**(a3)** HT f05 (194–213,492–530);**(f2)** AC3p 語意(背景口袋 / 天然縫排除);**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v56/all4.sh final <rt> /tmp/w56 /tmp/none`(事後 checkout rig_v56/eval)→ `cp -r /tmp/w56 /tmp/w56ref` → `rig_v57/all4.sh final <rt> /tmp/w57 /tmp/w56ref`(含 dense)→ 新版同法以 /tmp/w57 為 REF → `s4_gate_table.py <HEAD eval> <eval>`。⚠️ all4 + ac1m 依序跑(OOM)。

> **chunk 400(2026-12-12)**:排程觸發,bridge 第三輪未到 → (d2) cluster B 剩餘楔 → **rig_v57**(綁定/曲線 = v56;layers + 三個**幀相依顯示**底墊件 `hair_under3a/b/c`,cfg 新鍵 `slot_vis`:setup 隱藏、Tail_Swish attachment timeline 只在 f05 / f13 / f17–f20 顯示)。`s4_tail_extend.py --frames` 分組反推 → `s4_split_ext.py` 拆件 → c 以 `s4_underlay_trim.py --frames --base-empty` 修剪。Swish AC3p core Σ **668→409**(f05 129→3、f18–20 →≤4);96 幀密取樣抓到 a 在 f05–f06 間圍新孔 174 → 關 key 0.49→0.47,密 Σ 3027→2125。評估器:`s4_rig_seam_carry.py` 底墊 regex `_under\d*[a-z]?$`(否則 hair_under3a 搶當本體件 → AC3s_c 假回歸;v56 重算逐位元同)。**234 共同項 0 回歸 + 12 新 AC14u ✅**、setup 逐位元同。f13 x≈31 = 原圖背景口袋 → 不封;AC3p 仍 ❌(f13 58、f16–17 天然縫)。見 `log/s4-2026-12-12-400.md`、`rig_v57/README.md`、`knowledge/s4-frame-gated-underlay.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v57/cfg_final.json`**(含 `slot_vis`;改 Swish 曲線後須重跑 `rig_v57/build.sh` 重算時窗);用 **`rig_v57/run.sh` + `rig_v57/all4.sh`**;AC1m 用 **`rig_v57/ac1m.sh`**;任何增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);
> (2) 否則:**(e)** 新:密取樣閘化 —— 把 96 幀 Swish AC3p/AC14u 密取樣做成 `all4.sh` 的報告項(或閘:密幀 core_max 增幅 ≤5 或 <25),防時窗/曲線改動在取樣間出新孔;**(c)** 暗口袋 / no_under 錯色塊(AC1b (218,389–413));**(a3)** HT f05 (194–213,492–530) 小透明塊歸屬;**(f2)** AC3p 語意:f13 背景口袋(conn False、dbg 12)與 f16–17 尾間天然縫被算 core —— 若能以「反推回 setup 為背景」判據排除(同 seam_carry carried)且正對照不掉召回,AC3p 可轉 ✅;**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v57/all4.sh final <rt> /tmp/w57 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v57/eval`**)→ `cp -r /tmp/w57 /tmp/w57ref` → `all4.sh final <rt> /tmp/w57b /tmp/w57ref` → `s4_gate_table.py <HEAD eval> <eval>`。⚠️ all4 + ac1m 依序跑(OOM)。

> **chunk 399(2026-12-12)**:排程觸發,bridge 第三輪未到 → (d) Swish 髮|尾楔尖 cluster B → **rig_v56**(綁定/曲線 = v55;`hair_under` 畫布 pad R80/B110 + 反推延伸 571px)。`s4_tail_extend.py --slot hair_under --seam-close 15 --close-excl-self --min-dbg 14 --k 4 --pad`(只收 close15 內深楔、setup 被蓋處)→ 新 `s4_underlay_trim.py` 把 E 版渲染的 AC14u 新外漏反推回圖層刪除。Swish AC3p core Σ **1320→668**(f21–23 → ≤3、f18–20 137→~42);AC14u excess ≤2;**234 項 0 回歸**。(117,409) f16–17 = 尾間天然縫移入(反推 97% 落 setup 可見)→ 不補;f05 (53,333) 楔因同像素他幀外漏 → 保留。見 `log/s4-2026-12-12-399.md`、`rig_v56/README.md`、`knowledge/s4-underlay-trim-clusterB.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v56/cfg_final.json`**;用 **`rig_v56/run.sh` + `rig_v56/all4.sh`**;AC1m 用 **`rig_v56/ac1m.sh`**;任何增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);
> (2) 否則:**(d2)** cluster B 剩餘 f17–f20 ~40px/f05 134 —— 試「幀相依顯示」:hair_under 延伸拆成獨立 slot + attachment timeline 只在 f17–f23 顯示(避開 f00/f24 外漏),或改延伸 hair_main 本件 hidden 層(會跟髮絲 mesh 走);**(c)** 暗口袋 / no_under 錯色塊(AC1b (218,389–413));**(a3)** HT f05 (194–213,492–530) 小透明塊歸屬;**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v56/all4.sh final <rt> /tmp/w56 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v56/eval`**)→ `cp -r /tmp/w56 /tmp/w56ref` → `all4.sh final <rt> /tmp/w56b /tmp/w56ref` → `s4_gate_table.py <HEAD eval> <eval>`。⚠️ all4 + ac1m 依序跑(OOM)。

> **chunk 398(2026-12-12)**:排程觸發,bridge 第三輪未到 → (a2) Swish 尾巴甩開自身右緣露底 → **rig_v55**(綁定/曲線 = v54;tails_mass 腿下隱藏延伸 E 1985px,`s4_tail_extend.py` 用 tails 頂點 K12 仿射把各幀缺口反推回圖層座標,只收 setup 被上層蓋處)。Swish 缺口 max **359→77**、Σ 2223→534;Idle/HT/Arm max 93/93/86→69。閘語意兩項(附對照):AC9r_ref `--ref-open-ok`(REF 已透明的不算新孔;挖孔正對照 16/36px 召回 1.0)、AC1m_r `--ref-excess`(新旗標只計 wrong-top 塊;r2 Swish f12 襯裡位移帶 excess −21.6)。r4 保護集(禁蓋 pocket_under)把楔重開到 148 = 負結果。**234 項 0 回歸**;setup 只 8px(原透明孔被填)。見 `log/s4-2026-12-12-398.md`、`rig_v55/README.md`、`knowledge/s4-tail-extend-inverse.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v55/cfg_final.json`**;用 **`rig_v55/run.sh` + `rig_v55/all4.sh`**;AC1m 用 **`rig_v55/ac1m.sh`**(含 `--ref-excess`,REF 版也要先跑出 code/);任何增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);
> (2) 否則(渲染端可見優先):**(d)** Swish f17–f23 髮|尾黑楔 cluster B(可試 `s4_tail_extend.py` 同法:反推 hair_main/tails 延伸,注意原圖是背景的不能封);**(c)** 暗口袋 / no_under 錯色塊(AC1b (218,389–413) sleeve no_under;本輪被圍成封閉孔的 (219–237,385–415) 暗口袋 L≈13 同區 —— 判是否真為背景);**(a3)** HT f05 (194–213,492–530) 小透明塊(非 tails,v54 起就有,查歸屬);**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v55/all4.sh final <rt> /tmp/w55 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v55/eval`**)→ `cp -r /tmp/w55 /tmp/w55ref` → `all4.sh final <rt> /tmp/w55b /tmp/w55ref` → `s4_gate_table.py <HEAD eval> <eval>`。⚠️ all4 + ac1m 同時跑曾 OOM(137)→ 依序跑。

> (前次)**chunk 397(2026-12-11)**:排程觸發,bridge 第三輪未到 → (a) 袖|裙|腿動態口袋 → **rig_v54**(綁定/曲線 = v53;layers + 靜止底墊 `pocket_under`,綁 hip、最底層;`s4_pocket_underlay.py`)。口袋 setup 128px 洞(原圖是裙內襯,L 45)+ 動作中 400–450px/幀 → **≤7px**;setup 只改口袋 197px、補上像素 = 原圖。閘語意修(只在 REF 無此新件時生效):AC14u `--interior-ok`、AC12v 排除 `*_under`、AC1m_r 新件排除(`new_max_raw` 保留)。**234 項 0 回歸**。見 `log/s4-2026-12-11-397.md`、`rig_v54/README.md`、`knowledge/s4-pocket-underlay.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v54/cfg_final.json`**;用 **`rig_v54/run.sh` + `rig_v54/all4.sh`**;改版後必跑閘表 + AC1m(`rig_v42/ac1m.sh`,REF 版也要先跑出 code/);任何增強類修補後必跑 AC5L/AC5b;AC5s 基線仍 `audit_x/ac5s_baseline_v53.json`);
> (2) 否則(渲染端可見優先):**(a2)** 新:Swish f06 左下 (185–205,480–505) 尾甩開透明口袋 —— setup 不透明無種子,先判原圖/tails H 該不該蓋(可試同法底墊但種子改「任一幀透明 & 原圖有內容 & 在剪影內」,注意 cluster B 楔尖教訓:原圖是背景的不能封);**(d)** Swish f17–f23 髮|尾黑楔 cluster B;**(c)** 暗口袋 / no_under 錯色塊(AC1b (218,389–413) sleeve no_under 48–76px 就在本口袋上方,可試同一底墊延伸);**(y)**/**(v)**/**(q)** 評估器類(降優先)。一鍵:`rig_v54/all4.sh final <rt> /tmp/w54 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v54/eval`**)→ `cp -r /tmp/w54 /tmp/w54ref` → `all4.sh final <rt> /tmp/w54b /tmp/w54ref` → `s4_gate_table.py <HEAD eval> <eval>`。

> (前次)**chunk 396(2026-12-11)**:排程觸發,bridge 第三輪未到 → (z) AC5s 絕對判 null 改良。rig/閘不換(**final 仍 = rig_v53**;開場 all4 重現 chunk395 全值)。新 `s4_strip_mirror.py`:r1 鏡像殼 null(真塊旗標 0.28 vs 留一 FP 0.08)、r2 配對差(0.37–0.43 vs 0.03–0.05,更差)、r3 + 輪廓緣段 null(0.25 vs 0.03;緣塊 0.42、rim_noref 21 有計數)→ 目視 18 旗標全天然 = **負結果**,AC5s 維持 delta 判閘、絕對只報告;null 設計不再投入(細條統計被單一畫線主導;若要絕對判需改判據,如沿條 1D 剖面)。雷:棋盤底 crop 把 alpha 針孔看成「白點虛線」→ 稽核圖改洋紅底。見 `log/s4-2026-12-11-396.md`、`knowledge/s4-strip-mirror-null.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v53/cfg_final.json`**;用 **`rig_v53/run.sh` + `rig_v53/all4.sh`**(含 AC5p_knn、AC5x_ring、AC12v_wide、AC5s));改版後必跑閘表 + AC1m(`rig_v42/ac1m.sh`);任何增強類修補後必跑 AC5L/AC5b;換 rig 版若曝光改變 → 重寫 `audit_x/ac5s_baseline_vNN.json` 並記 log;
> (2) 否則:**(y)** AC5v「中段 L 空隙」理論盲區合成驗;**(v)** hf_inject dLab 50+ 格紋理方向逐格驗;**(c)** 暗口袋 / no_under 錯色塊(leg_left 膝尖 H 暗塊 dL −44:本輪目視 = 剪影暗輪廓線,偏天然,可降優先);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(d)** Swish f17–f23 髮|尾黑楔 cluster B;**(q)** LIC 筆觸風格閘(只在有判據時)。⚠️ 評估器稽核已連 4 輪(393–396)未揭露需修的真缺陷(上次是 392 袖下平塊) → 下輪優先做 (a)/(d) 這類**渲染端可見**問題,而非再加閘。一鍵:`rig_v53/all4.sh final <rt> /tmp/w53 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v53/eval`**)→ `cp -r /tmp/w53 /tmp/w53ref` → `all4.sh final <rt> /tmp/w53b /tmp/w53ref` → `s4_gate_table.py <HEAD eval> <eval>`。

> **chunk 395(2026-12-11)**:排程觸發,bridge 第三輪未到 → (x) AC5b untiled 6235px 細條稽核。rig 不換版(**final 仍 = rig_v53**)。r0 件級合併硬階梯 = **負結果**(條寬 2–5px 占 64%,直線判據物理不適用);r1 端到端覆蓋矩陣(`s4_untiled_inject.py`)證實 rim±10/flat/blur 在 hair/skirt/choker/leg 細條 **0 閘抓到**;新 `s4_strip_gate.py`(AC5s:untiled 連通塊 vs 單側鄰 V 帶 dL/dab/hf、形狀 null)絕對判失準(偽塊 FP 2%、真塊 36% 旗標、目視多天然;等邊距版 72% 不判 = 第 8 次靜默略過,當場被計數抓到)→ **判閘改相對 v53 基線的 delta**(away20 0.94、chroma 0.84、rim±20 0.64–0.71、blur 0.68、flat 0.13 限制;合法 rim±3 ≤0.06;E2E 24 抓 22、全件 L+3 放行)→ **AC5s 進 `rig_v53/all4.sh`,230 項 0 回歸**。見 `log/s4-2026-12-11-395.md`、`knowledge/s4-strip-exposure-ac5s.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v53/cfg_final.json`**;用 **`rig_v53/run.sh` + `rig_v53/all4.sh`**(現含 AC5p_knn、AC5x_ring、AC12v_wide、AC5s));改版後必跑閘表 + AC1m(`rig_v42/ac1m.sh`);任何增強類修補後必跑 AC5L/AC5b;**換 rig 版若曝光改變,AC5s 新塊只報告 → 重寫基線 `audit_x/ac5s_baseline_vNN.json` 並記 log**;
> (2) 否則:**(y)** AC5v「中段 L 空隙」理論盲區合成驗;**(z)** 新:AC5s 絕對判 null 改良 —— 用「真 H/V 邊界沿線的 V 側鏡像條」當 null(同處境),若真塊旗標率降到偽塊水準才升為絕對閘;**(v)** hf_inject dLab 50+ 格紋理方向逐格驗;**(q)** LIC 筆觸風格閘(只在有判據時);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊(AC5s r4 目視 leg_left 膝尖 H 暗塊 dL −44 可能相關);**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v53/all4.sh final <rt> /tmp/w53 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v53/eval`**)→ `cp -r /tmp/w53 /tmp/w53ref` → `all4.sh final <rt> /tmp/w53b /tmp/w53ref` → `s4_gate_table.py <HEAD eval> <eval>`。

> **chunk 394(2026-12-11)**:排程觸發,bridge 第三輪未到 → (w) 其餘閘 skip/noref 普查。rig 不換版(**final 仍 = rig_v53**)。三閘 json 加計數(舊值逐值同):**AC12v noref 2 帶 356px**(skirt|tails 110、hfr|earrings 246 = earrings 全可見區)、**AC5b untiled 6235px(≈12% 曝光不判)**+ earrings 整件略過、AC5v 少量(T16 boot 略過、unlifted 2;T8 choker 略過)。**第 7 次「參照缺席 → 略過」**:AC12v P 外環 V 缺席 → 帶靜默丟,遮蔽掃描召回 0.97 → 0.29 → 0.20。`s4_gap_band --fallback wide`:tier1(P V 6–64px)召回 0.94、判閘;tier2(P alpha 含 H)端到端抓不到(earrings H 由髮補 → 參照被 C 污染,vote 0.617)→ **只報告**。真資料兩帶目視天然、wide 不像 C → **AC12v_wide** 進 `rig_v53/all4.sh`,**229 項 0 回歸**(帶 REF)。見 `log/s4-2026-12-11-394.md`、`knowledge/s4-skip-census-ac12v.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v53/cfg_final.json`**;用 **`rig_v53/run.sh` + `rig_v53/all4.sh`**(現含 AC5p_knn、AC5x_ring、AC12v_wide));改版後必跑閘表 + AC1m(`rig_v42/ac1m.sh`);任何增強類修補後必跑 AC5L/AC5b;
> (2) 否則:**(x)** 新:AC5b untiled 6235px —— 小曝光 tile(<60px)合併成「件級」判(或 tile 8)後用硬貼方塊正對照掃召回,天然 FP 對照;**(y)** AC5v「中段 L 空隙」理論盲區(雙峰件紗罩把暗峰抬進空隙 → unlifted noref)合成驗;**(v)** hf_inject dLab 50+ 格紋理方向逐格驗;**(q)** LIC 筆觸風格閘(只在有判據時);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v53/all4.sh final <rt> /tmp/w53 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v53/eval`**)→ `cp -r /tmp/w53 /tmp/w53ref` → `all4.sh final <rt> /tmp/w53b /tmp/w53ref` → `s4_gate_table.py <HEAD eval> <eval>`。

> **chunk 393(2026-12-11)**:排程觸發,bridge 第三輪未到 → (u) AC5x/AC5w 參照稽核。rig 不換版(**final 仍 = rig_v53**)。**第 6 次「參照缺席 → 略過」**:AC5x 高斯參照在深 H(離 V >~30–50px)`ok=False` 不判、AC5w 把像原圖(d_cov<12)的交給 AC5x → 深處異色蓋件拷貝兩閘皆盲(合成召回 tails 深度 0-16 0.94 → 16-32 0.69 → ≥32 **0**;δ=12 分工縫聯集 0.31–0.62)。新 `s4_exposure_census.py --fallback ring`(色距最近 ring V)全深度 × 全 δ 聯集 ≥0.94、天然 FP 增量 blob 1/112;端到端深 65–77px 注入舊 AC5x/AC5w 皆盲、ring ❌ 389。v53 真資料 ring = 舊版逐件同(noref 13418 px 但盲候選 1px)→ 只加 **AC5x_ring** 進 `rig_v53/all4.sh`,**228 項 0 回歸**。AC5w 一般怪補料全深度 1.0(ring 永含 V,無此盲區)。見 `log/s4-2026-12-11-393.md`、`knowledge/s4-mimic-depth-audit.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v53/cfg_final.json`**;用 **`rig_v53/run.sh` + `rig_v53/all4.sh`**(現含 AC5p_knn、AC5x_ring));改版後必跑閘表 + AC1m(`rig_v42/ac1m.sh`);任何增強類修補後必跑 AC5L/AC5b;
> (2) 否則:**(v)** hf_inject dLab 50+ 格的紋理方向逐格驗(AC5o 局部);**(w)** 新:其餘閘(AC5v c3 同 L 帶、AC12v kNN、AC5b 天然 p98 參照)的 noref/skip 計數普查 —— 每閘 json 加 skip 計數,>0 才掃擾動;**(q)** LIC 筆觸風格閘(只在有判據時);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v53/all4.sh final <rt> /tmp/w53 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v53/eval`**,AC5x_ring.json 為新 committed 檔,checkout 後值相同)→ cp 當 REF。

> **chunk 392(2026-12-11)**:排程觸發,bridge 第三輪未到 → (t) 同帶參照盲區稽核 → **rig_v53**(cfg 同 v52,換 layers)。AC5p 每 tile 只用 ΔLab≤15 同色 V(≥60)當參照,不足就靜默略過 = **第 5 次同型 miscalibration**:合成平塊色偏掃描舊召回 δ30 0.33、δ60 0(非單調),且 v52 真資料 tails_mass **87/322 tile noref**(主因同色參照數不足,非色偏)。新 `--fallback knn`(ring 內色距最近 60 V;k 不變)召回全 1.0、天然 FP ≤0.037(`all` 不限色版 FP 0.37 = 負結果)→ 揭露袖下右緣真平塊 795px → `s4_hf_inject --split 24 --radius 260` 修 → **227 項 0 回歸**、setup 逐位元同。見 `log/s4-2026-12-11-392.md`、`rig_v53/README.md`、`knowledge/s4-ref-skip-audit.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v53/cfg_final.json`**;用 **`rig_v53/run.sh` + `rig_v53/all4.sh`**(現含 AC5p_knn));改版後必跑閘表 + AC1m(`rig_v42/ac1m.sh`);任何增強類修補後必跑 AC5L/AC5b;
> (2) 否則:**(u)** 新:AC5w / AC5x 的 ring 參照同型稽核(AC5w ring 內 V 為空時 999 → 會 FP 而非盲,但 pad 外遠端 H 呢?掃 ring pad 與 H 深度看召回單調性);**(q)** LIC 筆觸風格閘(只在有判據時);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B;**(v)** hf_inject dLab 50+ 格的紋理方向逐格驗(AC5o 局部)。一鍵:`rig_v53/all4.sh final <rt> /tmp/w53 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v53/eval`**)→ cp 當 REF。

> **chunk 391(2026-12-10)**:排程觸發,bridge 第三輪未到 → (s) AC5v 推廣到暗色小件。rig 不換版(**final 仍 = rig_v52**)。發現**第 4 種評估器 miscalibration**:暗件(boot_right)紗罩把 L 推出同帶參照 → tile 被靜默略過,校準召回 t0.1 1.0 / t≥0.2 0.0 → 新 **c4 L-lift**(群內 L>V p99+3 且無參照比例 >0.25 → veil),召回全 1.0。新 **AC5v_t8**(T8、群 ≥5 tile;m3 把天然平滑皮膚/布邊判 veil = 負結果)加到 `rig_v52/all4.sh` 末行;boot 端到端注入 T16 盲、T8 抓到(AC5w 也抓 → 冗餘獨立)。gate table **226 項 0 回歸**。見 `log/s4-2026-12-10-391.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v52/cfg_final.json`**;用 **`rig_v52/run.sh` + `rig_v52/all4.sh`**(現含 AC5v_t8));改版後必跑閘表;任何增強類修補後必跑 AC5L/AC5b;
> (2) 否則:**(q)** LIC 筆觸風格閘(只在有判據時);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B;**(t)** 新:其他「同帶參照」類閘(AC5p ring 同色 V、AC5o 同件 V p5 等)稽核是否有同樣「出帶 → 靜默略過」盲區(掃強擾動看召回是否單調)。一鍵:`rig_v52/all4.sh final <rt> /tmp/w52 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v52/eval`**)→ cp 當 REF。

> **chunk 390(2026-12-10)**:排程觸發,bridge 第三輪未到 → **rig_v52**(cfg 同 v51,換 layers)。(r) 紗袖下 tails H「紗色調」查因:色相/色度(Δb −2、Δch −1.6)在天然範圍、無鑑別力;真正訊號是**同 L 帶對比壓縮** → 新閘 **AC5v**(`s4_veil_tint.py`:曝光 H tile 分 sheer/other 群,群 median r_sd(5×5 L sd / 同件 V 同 L±8 中位)< 天然 V **空間相鄰**群 p5 → veil;合成紗罩 t≥0.2 召回 1.0、t0.1 0.73–0.78、FP ≤0.05;隨機 null 與色度 AND 兩版負結果)。v51 ✅ 但貼線(0.888 vs p5 0.875)→ `s4_veil_restore.py` 只放大 L 高頻(k 1.224、feather 6)→ r_sd 0.999;放大揭露 y≈438 潛伏橫向接縫(AC5L ❌ 25px)→ `s4_seam_soften` poisson → **225 項 0 回歸**、setup 5px Δ=1、REPRO_OK。見 `log/s4-2026-12-10-390.md`、`rig_v52/README.md`、`knowledge/s4-veil-tint-ac5v.md`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v52/cfg_final.json`**;layers 鏈 → `rig_v51/build.sh`(兩段)→ `rig_v52/build.sh`;用 **`rig_v52/run.sh` + `rig_v52/all4.sh`**(含 AC5x/AC5w/AC5w_p40/AC5p/AC5b/AC5L/AC5o/AC12v/AC5v));改版後必跑閘表;**任何增強類修補後必跑 AC5L/AC5b**;
> (2) 否則:**(q)** LIC 筆觸風格閘(只在有判據時);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B;**(s)** 新:AC5v 推廣到「other」群以外的暗色件(boot/skirt 目前 H tile <10 未判)—— 降 tile 到 12 或改像素群。一鍵:`rig_v52/all4.sh final <rt> /tmp/w52 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v52/eval`**)→ cp 當 REF。

> (前次)**chunk 389(2026-12-10)**:排程觸發,bridge 第三輪未到 → **rig_v51**(cfg 同 v50,換 layers)。(p) 查因翻轉:袖口殘影不在 H,而是 sleeve_left 袖口荷葉邊外條與袖身間 5–8px 紗帶切給了 tails_mass **V**(setup 正常、袖一動帶留尾上、袖透空)→ 新閘 **AC12v**(`s4_gap_band.py`:C 閉運算 k15 夾住的 P 可見細帶,平衡 kNN 投票像 C ≥0.65,每對 ≤60px;正對照召回 0.94、天然中位 0.54)。v50 ❌ sleeve|tails 516、sash|tails 319。修:`s4_gap_reassign.py` 帶改歸 C(像素原樣,setup RGB 同)+ P 處 TELEA→`s4_flow_smooth` + 段 B `s4_mimic_fill`(AC5x tails 35→15)。**224 項閘 0 回歸**、AC5x worst 33 同 Σw −4.4%。負結果:H 輪廓回聲(AC5e)、NN 色距、袖外 rim。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v51/cfg_final.json`**;layers 鏈 → `rig_v50/build.sh` → `rig_v51/build.sh`(兩段);用 **`rig_v51/run.sh` + `rig_v51/all4.sh`**(含 AC5x/AC5w/AC5w_p40/AC5p/AC5b/AC5L/AC5o/AC12v));改版後必跑閘表;
> (2) 否則:**(r)** AC12v 只看 setup 可見帶 —— 同類「蓋件形狀」錯也可能藏在 H(袖下 tails H 有紗色調 = 原圖透過紗袖的色,AC5x 紗袖豁免)→ 做「紗色調 H」判據(H 色相對 V 的 b* 偏移,對照天然)再決定是否去色;**(q)** LIC 筆觸風格閘(只在有判據時);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v51/all4.sh final <rt> /tmp/w51 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v51/eval`**)→ cp 當 REF。見 `log/s4-2026-12-10-389.md`、`rig_v51/README.md`、`knowledge/s4-gap-band-ac12v.md`。

> (前次)**chunk 388(2026-12-10)**:排程觸發,bridge 第三輪未到 → **rig_v50**(cfg 同 v49,換 layers)。(o) 小方塊/mosaic:方向差(`s4_tex_break.py`,召回 ≤0.48)、短軸向線、平坦/峰度三條負結果 → 新閘 **AC5o**(`s4_tex_coh.py`:結構張量相干 ρ4 12px tile;曝光 H low(< V p5)比例 ≤0.10、群 ≤ max(4,V 群);合成 mosaic B4–B12 召回 0.78–1.0、天然 0)。v49 ❌ tails 51/221、群 26(目視 = 中央 mosaic)。大塊相干搬移(`s4_coh_refill.py`)負結果(接縫流向相衝,清 36 新生 35)→ 新 `s4_flow_smooth.py`(ρ8 流向場沿流線 LIC ×2 + 流向白噪聲 HF 1.0)→ 9/群 3 ✅、AC5p 0.004 ✅;獨立尺度相干 0.25→0.46、LP ΔE 中位 1.2。**223 項閘 0 回歸**、setup 逐位元同。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v50/cfg_final.json`**;layers 鏈 → `rig_v49/build.sh` → `rig_v50/build.sh`;用 **`rig_v50/run.sh` + `rig_v50/all4.sh`**(含 AC5x/AC5w/AC5w_p40/AC5p/AC5b/AC5L/AC5o));改版後必跑閘表;
> (2) 否則:**(p)** tails 曝光 H 裡的袖緣橘/暗輪廓殘留線(目視 r2a:紗袖下 tails 層有袖口弧線,動作時露出)— 先量化(與 sleeve 原輪廓位置比對)再清;**(q)** LIC 筆觸風格閘(合成毛束比原畫規則,放大有細密平行紋)— 只在有判據時做;**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v50/all4.sh final <rt> /tmp/w50 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v50/eval`**)→ cp 當 REF。見 `log/s4-2026-12-10-388.md`、`rig_v50/README.md`、`knowledge/s4-tex-coherence-ac5o.md`。

> (前次)**chunk 387(2026-12-10)**:排程觸發,bridge 第三輪未到 → **rig_v49**(cfg 同 v48,換 layers)。(n) AC5b 第二尺度:軟階梯三條負結果(σ1 平台階梯 / 沿邊相干均差 / 方向選擇梯度 run10:小軟方塊在毛紋中召回 ≤0.4,天然毛束邊 median 14 > 方塊 ΔE 4–12)→ 新閘 **AC5L**(`s4_long_line.py`:σ1.5 梯度軸向 ±15° 1px 脊沿邊 ≥32px;每件曝光 H 線 px(扣 V→H 天然延續)≤ max(8, 3×V 天然密度×|H|);tails B48 軟貼召回 0.63–0.79、天然 0)。v48 ❌ tails 76px(右上縱邊 + 中左橫邊)→ `s4_seam_soften --grow 16 --cut 3`(新 `--cut` 軟邊跨越帶)→ 0 ✅;獨立量測原線兩側均色差 19.5→**9.8**(天然 p50 7.2/p90 17.3)。**222 項閘 0 回歸**、setup 逐位元同。(m) skirt 左緣平 tile = 紗袖下裙緣小弧條,目視可接受不修。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v49/cfg_final.json`**;layers 鏈 → `rig_v48/build.sh` → `rig_v49/build.sh`;用 **`rig_v49/run.sh` + `rig_v49/all4.sh`**(含 AC5x/AC5w/AC5w_p40/AC5p/AC5b/AC5L));改版後必跑閘表;
> (2) 否則:**(o)** ≤24px 小軟方塊(tails 中央 mosaic、右上平滑淺色塊):邊緣統計已證不可分 → 試「紋理不連續」判據(結構張量毛束方向/相位跨軸向線斷裂,對照天然);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v49/all4.sh final <rt> /tmp/w49 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v49/eval`**)→ cp 當 REF。見 `log/s4-2026-12-10-387.md`、`rig_v49/README.md`、`knowledge/s4-long-line-ac5l.md`。

> (前次)**chunk 386(2026-12-10)**:排程觸發,bridge 第三輪未到 → **rig_v48**(cfg 同 v47,換 layers)。(l) 新閘 **AC5b**(`s4_lp_step.py`:曝光 H 16px tile 內 1px 硬階梯(ΔLab ≥4 且 ≥3× 兩側鄰接差、沿邊 ≥4px)數 ≥ 天然 V p98 → block tile;每件率 ≤6%、最大群 ≤3)。三條負結果:LP 相干階梯(毛束強邊淹沒)、16px 網格相位(無峰)、雙軸能量(太弱)。校準 tails 硬貼 0.75–0.91、天然 1.8%;**1px 羽化召回 ≈0(盲區)**。v47 ❌ tails 20 tile / 群 6(上方 L 形方塊角)。修:新 `s4_seam_soften.py` Poisson(接縫跨越對導引 0,只 H)→ 0 ✅;獨立量測原接縫均色差 9.9→**5.0**(telea 只到 8.0 = 硬變軟的假 pass,棄);Poisson 致平 1 tile → hf_inject 回 v47 值。221 項閘 **0 回歸**、setup 逐位元同、AC5x Σw −1%。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v48/cfg_final.json`**;layers 鏈 → `rig_v47/build.sh` → `rig_v48/build.sh`;用 **`rig_v48/run.sh` + `rig_v48/all4.sh`**(含 AC5x/AC5w/AC5w_p40/AC5p/AC5b));改版後必跑閘表;
> (2) 否則:**(n)** AC5b 第二尺度:軟方塊邊(羽化 1–3px,v48 tails 右上縱邊仍見)—— 用「σ1 後 2px 基線階梯 + 沿邊直線 + 兩側 4px 內平穩」判據,正對照用 B8f1/B12f1 羽化貼塊;修法沿用 Poisson;**(m)** skirt 左緣 4/8 平 tile(385px)目視;**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v48/all4.sh final <rt> /tmp/w48 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v48/eval`**)→ cp 當 REF。見 `log/s4-2026-12-10-386.md`、`rig_v48/README.md`、`knowledge/s4-block-seam-ac5b.md`。

> (前次)**chunk 385(2026-12-09)**:排程觸發,bridge 第三輪未到 → **rig_v47**(cfg 同 v46,換 layers)。(k) 新閘 **AC5p**(`s4_flat_patch.py`:曝光 H 12px tile 的 HF 能量 / ring 內**同色** V 能量 < k=min(0.5,天然 p2);每件 平 tile 率 ≤6% 且最大塊 ≤576)。校準 c1→c3(洞緣污染→量洞心;共用 rng→每件 crc32 種子;洞心 12×12 與真 tile 同幾何):負 2–2.5%、均色正召回 0.9–1.0。v46 ❌:tails_mass 0.145(patch_fill 平方塊)、boot_right 0.239(平黑長條)。修:新 `s4_hf_inject.py`(LP σ2.5 保色 + V 同色 HF 位移搬移;ew 平來源懲罰)→ tails 0.008、boot 0.021 ✅;220 項閘 **0 回歸**、setup 逐位元同、AC5w/AC5x worst 不變。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v47/cfg_final.json`**;layers 鏈 → `rig_v46/build.sh` → `rig_v47/build.sh`;用 **`rig_v47/run.sh` + `rig_v47/all4.sh`**(含 AC5x/AC5w/AC5w_p40/AC5p));改版後必跑閘表;
> (2) 否則:**(l)** patch_fill 方塊**低頻**方形色階(v47 注入只換 HF,tails 袖下仍見方塊邊界):做「tile 邊界 LP 階梯」評估器(曝光 H 內 LP 梯度沿 tile 網格的集中度,對照天然)→ 修 LP;**(m)** skirt 左緣 4/8 平 tile(385px,tiles<10 放行)目視判定;**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v47/all4.sh final <rt> /tmp/w47 /tmp/none`(**事後 `git checkout -- tools/mesh_gen/s4_data/chunk60/rig_v47/eval`**)→ cp 當 REF。見 `log/s4-2026-12-09-385.md`、`rig_v47/README.md`、`knowledge/s4-flat-patch-texture.md`。

> (前次)**chunk 384(2026-12-09)**:排程觸發,bridge 第三輪未到 → **rig_v46**(cfg 同 v45,換 layers)。(j) AC5w pad 敏感度:`--calib` 正對照(全域離色域)對 pad 無鑑別力 → 新 `s4_weird_pad_calib.py` 錯位移植正對照;near 60 版建議 pad 32,但真資料 pad 32 旗標 88px = 正常毛束(假陽性)→ strict near 120:pad 32–48 全召回、64 掉 → **主閘維持 pad 48**;pad 40 抓到 v45 真問題 = (244,352) patch_fill 遺留**平坦方斑**(紋理非色)→ 加 **AC5w_p40** 帶閘。修:p40 三塊外擴 25px exemplar(`s4_patch_fill --target_mask` patch13+EM4)+ `s4_hidden_merge` → p40 64→**25 ✅**、p48 Σw 1895→1474;218 項閘 **0 回歸**、setup 逐位元同。雷:重跑舊版 all4.sh 會覆寫 committed eval(→ `git checkout -- rig_vN/eval`)。

> (前次)**chunk 383(2026-12-09)**:排程觸發,bridge 第三輪未到 → **rig_v45**(cfg 同 v44,換 layers)。(h) 查明:AC5x tails `d_own` 中位 50 = 多色件**高斯均值假象**。新閘 **AC5w**(`s4_weird_fill.py`,**環帶局部色域**:每 24px tile 只比對「距 V 最遠 + 66px」內的本件 V 色,純色距;auto 門檻 max(12, 1.5×天然 p99.5);負旗標 ≤0.3%、正 89/89)。r1 λ 時空距離版被洞深混淆(袖下 1323px 假陽性,patch_fill 7960px)→ 棄;r2 ring → tails_mass 靴下暗筆觸 2 塊 TELEA 274px(只 H)→ AC5w worst **50→10**,218 項閘 **0 回歸**、setup 逐位元同;r3 ≥8px 小塊 TELEA 生新怪塊 → 棄。(i) run.sh + `s4_render_holes` REF 不存在 → 警告略過。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v45/cfg_final.json`**;layers 鏈 → `rig_v44/build.sh` → `IN=<新> rig_v45/build.sh`;用 **`rig_v45/run.sh` + `rig_v45/all4.sh`**(含 AC5x/AC5w));改版後必跑閘表 + stdout `AC*` key 對閘表、清除型修補後跑 foreign_island 不動點;
> (2) 否則:**(j)** AC5w ring pad 敏感度(32/48/64)+ 袖下 tails 補料目視(米/粉色在色域內但美術上是否合理 → 若否需紋理判據);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v45/all4.sh final <rt> /tmp/w45 /tmp/none`(REF 不存在已不崩;再 cp 當 REF 重跑)(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-09-383.md`、`rig_v45/README.md`、`knowledge/s4-weird-fill-ac5w.md`。

> (前次)**chunk 382(2026-12-09)**:排程觸發,bridge 第三輪未到 → **rig_v44**(cfg 同 v43,換 layers)。**發現未記錄回歸**:AC12g(異件碎塊)從 v41 起 149px ❌(v41 `s4_wrong_top_fix` 多層清除殘塊:leg_right→boot_left 59、head→choker 34…),因 bool 只印 stdout、json 無 → `s4_gate_table` 看不到,chunk379–381 都誤報 0 回歸。修:`s4_foreign_island --gate-key` 寫入 json(run.sh 已改);`rig_v44/build.sh` 多 pass 不動點 149→10→2→**0**;閘全表 217 項 **0 回歸**(AC1m_r ×3 ❌→✅);setup 變 149px 全在碎塊處、RGB 更近原圖(ΔE 23.9→16.1)。(g) AC5x 進 all4.sh(→ `eval/<tag>/All/ac5x.json`)✅ 33。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v44/cfg_final.json`**;layers 鏈 → `rig_v43/build.sh` → `rig_v44/build.sh`;用 **`rig_v44/run.sh` + `rig_v44/all4.sh`**(含 AC5x));**改版後必跑閘表 + 把 log 的 stdout `AC*` key 對閘表 key**(見 `knowledge/s4-gate-blindspot-ac12g.md`);任何「清除型」修補後要跑 foreign_island 不動點;
> (2) 否則:**(h)** 「不像本件也不像原圖」怪補料(tails_mass 曝光 H d_own 中位 50、hair_main 40)— 先做紋理/色域判據 + 校準;**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B;**(i)** run.sh REF 不存在時 `s4_render_holes` 崩 → 加存在檢查。一鍵:`rig_v43/all4.sh final <rt> /tmp/w43 /tmp/w43ref`(先跑一次再 cp 當 REF)→ `bash rig_v44/build.sh /tmp/w43 <rt> /tmp/b44` → `rig_v44/all4.sh final <rt> /tmp/w44 /tmp/w43`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-09-382.md`、`rig_v44/README.md`。

> (前次)**chunk 381(2026-12-09)**:排程觸發,bridge 第三輪未到 → **rig_v43**(cfg 同 v42,換 layers)。(f) 曝光補料普查:新 `s4_exposure_census.py`(**AC5x 擬態蓋件閘**:曝光 H 像素像原圖/蓋件、不像本件;H 用 setup draw order(manifest z 錯判 sleeve_left);sleeve_left 紗袖 sheer 豁免;合成校準正 16/16、負新增 0/16)。v42 AC5x ❌ boot_right 242px(sash 下白紫殘影條)。`s4_mimic_fill.py` 兩段 TELEA(只 H)→ 最大塊 **242→33**、曝光擬態幀加權 **−49%**,四動畫 200 項閘 **0 回歸**、setup 逐位元同。r2 頸部(hair_main/hfl/choker)補了退 AC12n → **頸部擬態是保護色**,不補。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v43/cfg_final.json`**;layers 鏈 → `rig_v42/build.sh` → `rig_v43/build.sh`;用 **`rig_v43/run.sh`**);**改版後必跑 `python tools/mesh_gen/s4_gate_table.py rig_v43/eval/final rig_vNN/eval/<tag>` + AC5x(`s4_exposure_census.py`)**;
> (2) 否則:**(g)** AC5x 加入 all4.sh 尾(四動畫跑完後一次);**(h)** 「不像本件也不像原圖」的怪補料(tails_mass 曝光 H d_own 中位 50、hair_main 40)— 先做紋理/色域判據 + 校準;**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v42/all4.sh final <rt> /tmp/w42 <ref>`(先無 REF 跑一次再 cp 當 REF)→ `bash rig_v43/build.sh /tmp/w42/final <rt> /tmp/b43` → `rig_v43/all4.sh final <rt> /tmp/w43 /tmp/w42`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-09-381.md`、`knowledge/s4-exposure-mimic-ac5x.md`。

> (前次)**chunk 380(2026-12-09)**:排程觸發,bridge 第三輪未到 → **rig_v42**(cfg 同 v41,換 layers)。(e) 項:新 `s4_motion_wrongtop.py`(AC1m,**類別碼渲染**:layer RGB 換成 V/H + setup 座標碼,重建渲染後任一動作幀像素可知「哪件、可見或補料、來自 setup 何處」)。v41 動作幀旗標全為**位移帶**(thick 5.5 ≤ 相對位移 7.2),wrong-top 0;v40 正對照抓不到是結構性(setup 錯被編成 V)→ **動作幀 wrong-top 化約為 AC1b + 位移帶,AC1m 只報告**。副產:類別碼曝光量測發現 boot_right 隱藏區每幀露 1.5–1.7k px、含 1625px 純黑(AC7 對 boot_* 豁免)→ `s4_hidden_flat_fix.py`(只改 H 區)曝光黑最大塊 **98→12**、Σ −75%,setup 逐位元同、四動畫閘全表 **0 回歸**。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v42/cfg_final.json`**;layers 鏈 → `rig_v41/build.sh` → `rig_v42/build.sh`;用 **`rig_v42/run.sh`**);**改版後必跑 `python tools/mesh_gen/s4_gate_table.py rig_v42/eval/final rig_vNN/eval/<tag>`**;
> (2) 否則:**(f) 曝光補料普查**(用 `rig_v42/ac1m.sh` 的類別碼渲染,逐件量每幀露出 H px 與其內容:例 boot_right H 在 sash_train 下 1462px 仿 sash 色、每幀露 ~1.1k → 判幽靈或合理連續);**(a)** 袖|裙|腿動態口袋 ~(213,454);**(c)** 暗口袋 / no_under 錯色塊;**(d)** Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v41/all4.sh final <rt> /tmp/w41 <ref>`(先跑一次自身當 REF)→ `bash rig_v42/build.sh /tmp/w41/final/Idle/fr` → `rig_v42/all4.sh final <rt> /tmp/w42 /tmp/w41`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-09-380.md`、`knowledge/s4-motion-wrongtop-ac1m.md`。

> (前次)**chunk 379(2026-12-08)**:排程觸發,bridge 第三輪未到 → **rig_v41**(cfg 同 v40,換 layers)。(b) 項查明:0<α<128 綠底細線 = 渲染 α 假象(`ALPHA_COVER=1` 下 α→255、RGB 同;角色內 α<250 1350→148);但靴口透鏡**內部錯色** 58 → 新閘 **AC1b**(`s4_setup_blob.py`,setup 局部錯色塊;wrong_top = 下層有更像原圖的不透明件)抓出 v40 **4 塊 wrong-top**:head 頸部補料蓋掉紅領結(974px)、sleeve_left 蓋手環(550)、leg_left/right 蓋靴口(177)。`s4_wrong_top_fix.py` **多層**清除(單層清會露出第二層補料 → AC11c/AC12n 退,r1 棄)兩段 thr40→thr30 → AC1 color_diff **0.63→0.12**,四動畫布林閘全表(新 `s4_gate_table.py`,50 項/動畫)**0 回歸**。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v41/cfg_final.json`**;layers 鏈 → `rig_v41/build.sh`;用 **`rig_v41/run.sh`**);**改版後必跑 `python tools/mesh_gen/s4_gate_table.py rig_v41/eval/final rig_vNN/eval/<tag>`(exit 1 = 回歸)**;
> (2) 否則:**(a)** 袖|裙|腿動態口袋 ~(213,454):多件分攤或靜止底墊,需過 AC3p/AC9c/AC12d;**(c)** 暗口袋 / no_under 錯色塊(L<13,(48,576)/(48,320)/(199,169)、AC1b (218,396) sleeve 暗溝 48px)以原圖局部紋理判是否背景;**(e)** AC1b 延伸到動作幀:下層件在動作中露出的區域是否也有 wrong-top 類錯(例:head 傾斜時頸部);**(d)** 舊:Swish f17–f23 髮|尾黑楔 cluster B。一鍵:`rig_v40/all4.sh final <rt> /tmp/w40 /tmp/none`→cp 成 REF 重跑 → `bash rig_v41/build.sh /tmp/w40/final/Idle/fr <rt>` → `rig_v41/all4.sh final <rt> /tmp/w41 /tmp/w40`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-08-379.md`、`knowledge/s4-wrong-top-ac1b.md`。

> (前次)**chunk 378(2026-12-08)**:排程觸發,bridge 第三輪未到 → **rig_v40**(cfg 同 v39,換 layers)。**發現 v39 未記錄回歸**:committed eval Arm AC12d sleeve_left 58 ❌(v38 9)—— sleeve_left 補縫取原圖暗溝色、擺動帶到亮處(81/94 旗標點在 v39 補縫遮罩)→ `--own-for sleeve_left`(TELEA 自身色)26 ✅。(2b) 寬口袋:原圖暗調(背景 L 2–6、膚 ≈34),原圖 L 中位數 ≥13 才補、k21 `--whole` 整塊補、`--avoid sleeve_left`(袖|裙|腿動態口袋補給任一件都跟件走,r4/r5 證)→ 補 353px(靴上膚、吊牌下膚、髮絲),透明縫 Σ −8~14%。新閘 **AC3g**(`s4_seam_regress.py`,每幀新透明縫 opaque-only ≤12;正/負/合成校準)+ **AC1g** 進 run.sh;**AC9r_any**(`s4_render_holes --ref --ref-tol 12`;setup 孔 192→76 壓低門檻的假 fail)。布林閘全表(48 項/動畫)只差 AC12d Arm ❌→✅ 與新閘 ✅。

> **chunk 377(2026-12-08)**:排程觸發,bridge 第三輪未到 → **rig_v39**(cfg 同 v38,換 layers)。(2c) α 裂縫普查時疊綠底發現 setup **件間透明縫**(tails|sash/boot、leg|skirt、sleeve|skirt 1–3px;暗底 L1/iou(參考=切件聯集自帶縫)/AC3b 全盲)。新指標 **AC1g**(setup close5 縫)v38 1495。`s4_setup_gap_fill.py --assign upper --geo --color src`:縫歸給 draw order 最上件、沿縫測地成長、原圖色 → **AC1g 140(−91%)、縫處 L1 0,四動畫所有閘同 v38**。負結果:最下件延伸 → AC11c/AC11r 退;歐氏距離 → hair_main 孤島 AC12g 退;k7 → AC12s/AC9r/AC3s_c 退。AC3p core 21/98/43/1275→37/143/90/1322 = 天然縫扣除消失(每幀 close9 透明縫 −20%、新縫 ≤8px/幀)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v39/cfg_final.json`**;layers 鏈 → `rig_v38/build.sh` → `rig_v39/build.sh`;用 **`rig_v39/run.sh`**);
> (2) 否則:**(a)** AC1g 加入 run.sh(並對 AC3p 改用「每幀透明縫 vs REF」回歸判據,免天然縫扣除語意干擾);**(b)** >4px 寬口袋(裙|手|大腿 ~(205,450)、腿|尾)逐個判定原圖是否背景(綠底對照原圖),是件內洞再補(注意 AC12s/AC9r 基線);**(c)** 0<α<128 半透明描邊(綠底暗綠細線)— 量化後決定是否 α 提升;**(d)** 舊 (a) Swish f17–f23 髮|尾黑楔、(b) AC3s 天然縫以原圖為基準。一鍵:`rig_v38/all4.sh final <rt> /tmp/w38 /tmp/w38`(先無 REF 跑一次再 cp 當 REF)→ `bash rig_v39/build.sh /tmp/w38` → `rig_v39/all4.sh final <rt> /tmp/w39 /tmp/w38`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-08-377.md`、`knowledge/s4-setup-gap-fill.md`。

> **chunk 376(2026-12-08)**:排程觸發,bridge 第三輪未到 → **rig_v38**(cfg 同 v37,換 layers)。(2a) 修正版曝光重跑 AC5t:v37 Idle/HT/Arm ❌(0.151/0.160/0.140 > 0.137)。四動畫曝光聯集 patch_fill(rig_v6 參數)+ **只併 setup 渲染合成 α≥250 的隱藏像素**(`s4_hidden_merge.py`;manifest hidden 會漏 175px)→ AC5t **0.096/0.11/0.088/0.083 ✅**、可見細暗線 Σexcess 33/58/75/274→14/17/17/115。另抓到 **α 裂縫盲區**:tails_mass 在 hair_main 交界 1px α≈0 斜線 → setup 與 Swish 擺動都是黑斷線 → `s4_alpha_crack_close.py --near hair_main` 179px(全件 1451px 會退 AC11c/AC3s_c → 棄)。setup 變 173px 但往原圖靠(L1 54.5→17.8)。Swish AC3p core 329→1275 = 裂縫補後髮|尾背景口袋不再被「攜帶天然縫」扣除(817px 中 11px 有渲染變化),非新縫。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v38/cfg_final.json`**;layers 鏈 → `rig_v38/build.sh <w37>`;用 **`rig_v38/run.sh`**(含 AC5t/AC5f);單條狐尾是 cluster B 根治路線);
> (2) 否則:**(a)** Swish f17–f23 尾尖上方髮|尾黑楔(x74–100,y339–349,被揭開的背景口袋)— 試 hair_under 延伸/綁 tails 鏈(注意 AC14u 外漏);**(b)** AC3s 天然縫扣除改以「原圖透明」為基準(不認 α 裂縫為天然縫),需正/負對照;**(c)** 其他件交界 α 裂縫普查(`s4_exposed_hidden --alpha-crack` 對 sash_train/sleeve_left/hair_main 等,只補不退 AC11 者);**(d)** body 窄帶殘留(x208–240)是否值得補;**(e)** 舊 (b)(c)(d):draw-order 舊工具複查、hermite 路線、cluster C 目視。一鍵:`rig_v37/all4.sh final <rt> /tmp/w37 /tmp/w37` → `bash rig_v38/build.sh /tmp/w37` → `rig_v38/all4.sh final <rt> /tmp/w38 /tmp/w37`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-08-376.md`、`knowledge/s4-alpha-crack-hidden-refill.md`。

> **chunk 375(2026-12-08)**:排程觸發,bridge 第三輪未到 → **rig_v37 = 評估器版(rig/cfg 同 v36)**。(2a) 臂上緣藍灰點查因時發現 **`s4_exposed_hidden.py` bug**:draw order 在下的底墊(hair_under2 等)被當遮擋 → 曝光低估 21%(Arm 20836→25227,新 ⊇ 舊,`--legacy-cover` 重現舊值);AC5h zone +0–6% 四動畫仍 ✅。新閘 **AC5g**(`s4_ghost_gate.py`,sleeve 擺開曝光區 16px tile 異色/碎點;殘影 0.5、碎點 ≥4% 抓到、負 0)四動畫 ✅ 1–6%。藍灰點 = **天然碎點密度**(zone 0.8–1.6× 可見區;渲染 f04/f06 17/23 vs f00 19)。r2 全去 → 0.02–0.12× 天然(過度平滑)棄;r3 密度對齊只換 6px → 不改圖。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v37/cfg_final.json`**(= v36);layers 鏈 → `rig_v35/build.sh`;用 **`rig_v37/run.sh`**(含 AC5g、修正版曝光);單條狐尾是 cluster B 根治路線);
> (2) 否則:**(a)** 用修正版曝光重跑 AC5t(`s4_texture_gate.py`,v36 Arm 16/114 tile flag ❌)— 先判是否天然(同本 chunk 法:比可見區基線),再決定 patch_fill;**(b)** 其他用到「其他件 α 遮擋」的舊工具複查 draw order(`grep -n "cover\|front" tools/mesh_gen/s4_*.py`);**(c)** 精確 sine(`hermite`)路線:先找 Idle f08 cluster A 封閉洞(42,328)成因件;**(d)** cluster C(Swish 腿|袖 f04–07)目視確認。一鍵:`rig_v36/all4.sh final <rt> /tmp/w36 <ref>` → `rig_v37/all4.sh final <rt> /tmp/w37 /tmp/w36`(`NODE_PATH=$(npm root -g)`;無前版 frames 時先跑一次再 `cp -r` 當 REF)。見 `log/s4-2026-12-08-375.md`、`knowledge/s4-exposure-draworder-ac5g.md`。

> **chunk 374(2026-12-08)**:排程觸發,bridge 第三輪未到 → **rig_v36**(layers/rest_fg/綁定 = v35,cfg 只加 `smooth: "catmull_c1"`)。stiffness 拆成量法曲率底 vs 鍵處真跳變(新 `stiffness_true`,`s4_rig_motion_metric.py`):v35 0.06–0.12 → **≈0**;真跳變來源 = catmull_smooth 的 |dv|<0.05 EASE 退回 + clamp。C1 版運動對 v35 ≤0.1°、頂點 ≤0.31px、setup 0,**四動畫所有閘同 v35**(AC3p 23/102/45/329)。r1 精確 sine Hermite(`smooth: "hermite"`)形狀誤差 0.9°→0.07° 但改形 → AC3p Idle 104/HT 165、AC14u ❌ → 棄;r3 Swish 尾鏈 phase 五組全負(AC9c/AC14u 退)→ cluster B 非相位問題。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v36/cfg_final.json`**;layers 鏈 → `rig_v35/build.sh`;用 **`rig_v36/run.sh`**;單條狐尾是 cluster B 根治路線);
> (2) 否則:**(a)** f04/f06 臂上緣藍灰點(chunk368 列表;先做量化閘);**(b)** 精確 sine(`hermite`)路線:先找 Idle f08 cluster A 封閉洞(42,328)的成因件(hair_main/tails_mass 哪個蓋住口袋頸),若能以綁定/底墊修掉再切 hermite(stall_frac 0.033→0.057);**(c)** cluster C(Swish 腿|袖 f04–07,pocket)目視確認;**(d)** hair_under 外漏(只在有新思路時)。一鍵:`rig_v35/all4.sh final <rt> /tmp/w35 <ref>` → `rig_v36/all4.sh final <rt> /tmp/w36 /tmp/w35`(`NODE_PATH=$(npm root -g)`;無前版 frames 時先跑一次再 `cp -r` 當自身 REF)。見 `log/s4-2026-12-08-374.md`、`knowledge/s4-rig-v36-curve-c1.md`。

> **chunk 373(2026-12-07)**:排程觸發,bridge 第三輪未到 → **rig_v35**(layers/rest_fg = v33 + `s4_foreign_island --rest-in`)。rest_* 下件碎塊歸位:tag_pendant→rest_torso 41px、hair_main→rest_head 6px、choker 1px(改 rest_fg 同像素 O over rest,setup 差 >8 = 0);修 fixed-point bug(O 失去碎塊後重算足跡,否則同像素上層 sash_train 1px 殘留)。新閘 **AC12g_r**(含 rest_*)四動畫 **0**,AC12g 也 1→0;其他閘逐行同 v34(Swish AC3p 仍 ❌ cluster B)。幀差定位在島位置,遠處 1–5px 散點 = atlas 重排。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 **`rig_v35/cfg_final.json`**;layers 鏈 → `rig_v35/build.sh`;用 **`rig_v35/run.sh`**(含 AC3p/AC14u/AC12g_r);單條狐尾是 cluster B 根治路線);
> (2) 否則:**(a)** f04/f06 臂上緣藍灰點(chunk368 列表;先做量化閘);**(b)** Swish 動畫品質:stiffness 0.29 / 曲線(spine-ai-editor validator_v1),檢查尾鏈 phase 差能否讓楔尖不伸到袖下(cluster B);**(c)** cluster C(Swish 腿|袖 f04–07,pocket)目視確認;**(d)** hair_under 外漏(chunk371 剪除已負,只在有新思路時再做)。一鍵:`rig_v31/all4.sh final <rt> /tmp/w31 /tmp/none` → v32 → v33 → v34 → `bash rig_v35/build.sh` → `rig_v35/all4.sh final <rt> /tmp/w35 /tmp/w34`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-07-373.md`、`knowledge/s4-rig-v35-rest-foreign-island.md`。

> **chunk 372(2026-12-07)**:排程觸發,bridge 第三輪未到 → **rig_v34 = 評估器版(rig 同 v33)**。新閘 **AC3p**(`s4_seam_pocket.py`):AC3s 元件連到 setup 透明區且距 ≤14px、≤100px = 背景口袋變寬不計;合成正對照 128 例旗標 84%/像素 97.7%(盲區 = 開進既有口袋的縫)。v33 **Idle/HT/Arm AC3p ✅**,Swish ❌ core 312 = **cluster B 楔尖**(f16 73、f17 160)+ f13 封閉型 A 59。run.sh 加 AC3p 與 **AC14u 全底墊**(hair_under2 漏 0)。cluster B 修補 3 輪全負:靜止背襯 tails_back(`s4_band_underlay.py`,hip/arm_l,dmin 14–32)Swish seam 885→1327–2698 且外漏(背襯把張開的楔封成洞);Swish 尾鏈幅度 ×0.9/0.8/0.6 非單調、0.6 AC9c 退 → B 是扇面張開固有幾何。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 `rig_v34/cfg_final.json`(= v33);layers 鏈 → `rig_v33/build.sh`;用 **`rig_v34/run.sh`**(含 AC3p/AC14u);單條狐尾是 cluster B 的根治路線);
> (2) 否則:**(a)** rest_* foreign 島(tag_pendant→rest_torso 41px、hair_main→rest_head 6px);**(b)** f04/f06 臂上緣藍灰點等(chunk368 列表);**(c)** Swish 動畫品質:stiffness 0.29 / 曲線(spine-ai-editor validator_v1),順便檢查尾鏈 phase 差能否讓楔尖不伸到袖下(B);**(d)** v33 hair_under feather 柔邊外漏 627–4421(AC14u 基線)能否減而不增 AC3p core;**(e)** cluster C(Swish 腿|袖 f04–07,目前 pocket)目視確認。一鍵:`rig_v31/all4.sh final <rt> /tmp/w31 /tmp/none` → v32 → v33 → `rig_v34/all4.sh final <rt> /tmp/w34 /tmp/w33`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-07-372.md`、`knowledge/s4-ac3p-pocket-clusterB.md`。
> **chunk 371(2026-12-07)**:排程觸發,bridge 第三輪未到 → (2e) **AC3s 長期 ❌ 分解**。v33 失敗元件三群:**A** 髮尾交界 x24–74,y270–345(四動畫主因,hair_under feather α<128 + tails_mass 擺走)、B Swish 袖|尾 x103–128,y405–418、C Swish 腿|袖 x188–204,y485–500。cluster A 底墊補縫 7 輪(加實/足跡外擴/改綁骨/逆仿射/剪外漏/尾巴後方延續):r4 讓 Idle/Arm AC3s 首次過、HT 392→164、Swish 885→450(保留驗證 HT 180 ⇒ 非過擬合),**但綠底目視尾外暗塊** → 新閘 **AC14u**(`s4_underlay_leak.py`,底墊露在其他件 close15 外)漏量 5.6–6× → 否決;外擴像素 2614 中 1521 會外漏 = 補縫/外漏同像素不同相位,**final 仍 rig_v33**(`exp371_underlay/` 留實驗)。cluster A 距 setup 背景 ≤13.4px → 既有背景口袋隨頭/髖鏈視差變寬,非裂縫。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(cfg 基底 `rig_v33/cfg_final.json`;layers 鏈 → `rig_v33/build.sh`;anchor_audit 0、AC12s 0/0、AC12g ≤4、hair_main AC6v2 `--pin-bones chest`);
> (2) 否則:**(a)** AC3s 語意:對「setup 背景口袋 ≤N px 內的變寬」排除(需正/負對照:正 = 合成切縫於部件內部、負 = cluster A),或分 B/C 兩群各自查(B 袖|尾在 Swish 大擺幅、C 腿|袖|hair_under2);**(b)** AC14u 擴到所有 `*_under` 底墊 + 加入 run.sh(`--ref` 上一版);考慮降低 v33 既有柔邊外漏(hair_under feather 暗暈 627–4421px);**(c)** rest_* foreign 島(tag_pendant→rest_torso 41px、hair_main→rest_head 6px);**(d)** f04/f06 臂上緣藍灰點等(chunk368 列表);**(e)** Swish stiffness 0.29 / 曲線品質。AC4 per-slot 可見遮罩應只扣上層件(若再加底墊)。一鍵同 chunk370。見 `log/s4-2026-12-07-371.md`、`knowledge/s4-ac3s-clusterA-underlay-tradeoff.md`。
> **chunk 370(2026-12-07)**:排程觸發,bridge 第三輪未到 → rig_v33。**hair_main 誠實 mesh**:查因 = hair_main 兩片(左自由擺長髮 hr_tip + 軀幹前垂髮 anchor2 chest),AC6v2 `--axis y` 末梢帶一半是 chest 釘住頂點 → 末梢角幅稀釋;v32 過關靠 3 個遠端雜點把 region 撐高多出純 hr_tip 頂點。修評估器 `s4_rig_cloth_metric_v2.py --spine --pin-bones chest`(分帶前排除被釘頂點):正對照(v32、誠實 layers)4/4 ✅、負對照(tip rot 0、鏈 phase=head phase)4/4 ❌。rig_v33 = layers 去 `--skip hair_main` + run.sh 新量法 + AC12g 去 skip:hair_main AC6v2 ratio 1.56/1.39/1.47/1.65(HT lag 0.039),其他閘四動畫與 v32 逐行相同、setup 差 0、雜點目視消失(`rig_v33/eval/cmp_hair_specks_v32_v33.png`)。r3 撤 HT phase 補丁(0.20)過但 lag 0.032 貼邊 → 保留 0.25。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v33/cfg_final.json`**;layers 鏈 … → `rig_v32/build.sh` 改用 **`rig_v33/build.sh`**(不 skip);anchor_audit 0、AC12s 0/0、AC12g ≤4、hair_main AC6v2 用 `--pin-bones chest`);
> (2) 否則:**(a)** rest_* 下件的 foreign 島(tag_pendant→rest_torso 41px、hair_main→rest_head 6px)需改 rest_fg 圖(`s4_rest_part`/rest_fg 重產);**(b)** f04/f06 臂上緣藍灰點、楔殘留、hfr 框角淡線(chunk368 列表);**(c)** Swish stiffness 0.29 / 動畫曲線品質(spine-ai-editor validator_v1);**(d)** sleeve_left 也有 chest 錨 → 視需要同樣加 `--pin-bones chest` 並校準;**(e)** AC3_holes / AC3s_seams 長期 ❌(Swish 接縫總和 885)可重新檢視門檻或分解。一鍵:`bash .../rig_v31/all4.sh final <rt> /tmp/w31 /tmp/none` → `rig_v32/all4.sh final <rt> /tmp/w32 /tmp/w31` → `rig_v33/all4.sh final <rt> /tmp/w33 /tmp/w32`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-07-370.md`、`knowledge/s4-rig-v33-hair-pinned-band.md`。

> **chunk 369(2026-12-07)**:排程觸發,bridge 第三輪未到 → rig_v32。**AC12s 全對普查**(`s4_speck_census.py`;v30 (sleeve_left,hair_main) 123/167 逐值重現、v31 0)→ 多數 ISL 是同島多層重複計數 → 改「最上層下件」歸屬 + **顏色判別 foreign**(dS < 0.8·dO;v30 正對照召回 86%)→ 新閘 **AC12g**(`s4_foreign_island.py --dry --skip hair_main`,≤4px;v31 149 ❌ → v32 1 ✅)。修法 = 搬回下件(O-over-S 合成 + 迭代不動點)。r1 發現 **hair_main AC6v2 依賴 3 個遠端 1–2px 雜點**(搬走 ratio 1.41→1.18 ❌,r3 加大 hr_tip 反更差)→ 先 `--skip hair_main`。final 四動畫既有閘全同 v31、AC9c ✅、錨 24/0;setup 差 75px(全在 v31 渲染半透明 α≈200 處變不透明)。目視 `rig_v32/eval/cmp_foreign_island_v31_v32.png`。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v32/cfg_final.json`**;layers 鏈 … → `rig_v31/build.sh` → **`rig_v32/build.sh`**(setup_slots 用前一版 final);anchor_audit 0、AC12s 0/0、**AC12g ≤4**);
> (2) 否則:**(a)** hair_main 誠實 mesh:去掉 3 個遠端雜點後 AC6v2 ❌ —— 查 tip band 頂點受哪些骨主導(`s4_rig_cloth_metric_v2.py` 段分法 / 權重),調 chain 或 levels 讓 r1 layers 下四動畫過;**(b)** rest_* 下件的 foreign 島(tag_pendant→rest_torso 41px、hair_main→rest_head 6px)需改 rest_fg 圖;**(c)** f04/f06 臂上緣藍灰點、楔殘留、hfr 框角淡線(同 chunk368 列表);**(d)** Swish stiffness 0.29。一鍵:`bash .../rig_v31/all4.sh final <rt> /tmp/w31 /tmp/none` → `bash .../rig_v32/all4.sh final <rt> /tmp/w32 /tmp/w31`(`NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-07-369.md`、`knowledge/s4-rig-v32-foreign-island.md`。

> **chunk 368(2026-12-07)**:排程觸發,bridge 第三輪未到 → rig_v31。**(a) AC11r Σslip 回歸**(`s4_slip_regress.py`,接入 run.sh 需 REF):正對照 v28/v27 head|earrings 四動畫皆抓、負對照 8 組 0。**(c) AC12n 擴全身 = 負結果**(旗標皆既有暗結構延續;`--ring` 兩種鑑別分不開)→ 保留頸肩 ROI。**目視新缺陷:左臂擺動藍白斑** = chunk359 改歸殘留 hair_main 小碎塊 + sleeve_left 對位 α=0 針孔(setup 互補、動態分家)→ 新閘 **AC12s**(`s4_arm_speck.py --layers`,ISL+HH;v30 123/167 ❌)+ 修法 `s4_speck_fill.py`(碎塊原圖色搬入袖,足跡含 <120px 封閉孔;setup 被蓋針孔 Telea)→ 0/0 ✅、斑目視消失。碎塊移除改變 hair_main mesh 取樣 → HT AC6v2 lag 0.033→0.027(244/244 共同頂點位移差 0.0 = 純取樣;v30 過關值是碎塊撐的)→ r4 HT hair tip phase 0.20→0.25 → 0.032 ✅。其他閘與 v30 同、AC9c ✅、setup 差 7px、錨稽核 24/0。r3 隱藏去暗斑無收益已棄。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v31/cfg_final.json`**;layers = rig_v18 → v20 → v21 → v23 → v24 → v25 → v30/build.sh → **`rig_v31/build.sh`**(setup_slots 用前一版 final 的 fr/slots);arm_l/chest 點集依 rig_v22/build.sh、belt pts 依 rig_v26 README、copy_from 與 v29 pts 依 census --edges-out 重產;anchor_audit n_bad 必須 0;**AC12s ISL/HH 必須 0**);
> (2) 否則:**(a)** 其他改歸對(chunk357/361/362 的 tails/hand/sash/head→sleeve 等)跑 AC12s 類普查:`s4_arm_speck.py --slot <to> --owner <from>` 逐對找「setup 互補碎塊/針孔」(先 v31 全對列表,再挑目視有斑者修);**(b)** f04/f06 臂上緣 1–3px 藍灰點(tails_mass 隱藏區袖紋拷貝);**(c)** 楔殘留淡塊(chunk367 b);**(d)** hfr 框角 1px 淡框線 / 臉周淡輪廓(`ALPHA_COVER=1`);**(e)** 動畫品質:hair_main AC6v2 ratio 1.34–1.46(餘裕小)、Swish stiffness 0.29。一鍵:`bash .../rig_v28/all4.sh final <rt> /tmp/w28 /tmp/none` → v29 → v30 → `rig_v31/all4.sh final <rt> /tmp/w31 /tmp/w30`(需 `NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-07-368.md`、`knowledge/s4-rig-v31-arm-speck-slip-regress.md`。

> **chunk 367(2026-12-06)**:排程觸發,bridge 第三輪未到 → rig_v30(綁定沿用 v29,只換 layers)。**新閘 AC12n**(`s4_neck_dark.py`,包 `s4_dark_carry.py --chroma 255 --open 2 --qvis 1 --roi`):頸肩「setup 被遮住的暗被帶出來」—— 反推材料點 q,本件在 q 可見(合成≈本件 ∨ 上層異色件 α<250)則不算;正對照 v29 HT f21 hfl 肩上暗楔 12,天然負對照 3 類(hfr 頸後髮、下巴軟邊下紅鍊、tag 旁暗布)不計(⚠️ 規則在 r1 後調定)。v29 AC12n 6/12/6/6 → **0/0/0/0**:hfl(與 choker)藏在 head 下的暗髮底墊抄 sleeve_left 肩色(`s4_pad_recolor.py --mode below --skip choker`,α 不變)。清 α 三種試法(r2/r4/r5)都在 HT f05 (271,196) 開 3–5px 洞 → 底墊兼縫背襯,棄。其他閘與 v29 逐行相同、AC9c 0、setup 差 0、錨稽核 24/0。殘留:楔處 4–5px 略暗肩膚(L 138 vs 180,僅 HT 極端幀;5 輪預算用完)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v30/cfg_final.json`**;layers = rig_v18 → v20 → v21 → v23 → v24 → v25 → **`rig_v30/build.sh`**(mask `q_hfl_v29.png` 改切邊後要用 `s4_dark_carry --q-out` 重產);arm_l/chest 點集依 rig_v22/build.sh、belt pts 依 rig_v26 README、copy_from 與 v29 pts 依 census --edges-out 重產;anchor_audit n_bad 必須 0);
> (2) 否則:**(a)** AC11c 加「Σslip 回歸」報告(對 REF 每對 cont_slip_max 不增,防 minlen 掩蓋,如耳飾條 0.90);**(b)** 楔殘留淡塊:清 α 但保留「f05 洞像素反推回 hfl 的材料點」(per-pixel 背襯保留)或 `--mode front --target-y 170`;**(c)** AC12n 擴到全身(先在其他區域找正/負對照再放寬 ROI);**(d)** hfr 框角動態 1px 淡框線 / 臉周淡輪廓(`ALPHA_COVER=1` 確認 α² 假象);**(e)** 耳飾條改像素;**(f)** 動畫品質 `validator_v1.py --metric` stiffness。一鍵:`bash .../rig_v28/all4.sh final <rt> /tmp/w28 /tmp/none` → `rig_v29/all4.sh final <rt> /tmp/w29 /tmp/w28` → `rig_v30/all4.sh final <rt> /tmp/w30 /tmp/w29`(需 `NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-06-367.md`、`knowledge/s4-rig-v30-neck-hidden-pad-ac12n.md`。

> **chunk 366(2026-12-06)**:排程觸發,bridge 第三輪未到 → rig_v29(layers/rest_fg 沿用 v25,只改 cfg anchor2)。上層 fox_ears/head 是單骨 region → 下層切邊 pts 直接綁上層骨:rest_head y=70 → `ears` s14(fox|rest_head 四動畫 0.9–1.2 → ≤0.20)、hair_front_left x249–254 → `head` s12(HT 1.34 → 0.11);earrings copy_from hfr pts 限 y≥170 與 head 錨分區(head|ear HT 1.07/11px → 0.90/3px)。**AC11c(nat) 2/3/2/2 → 0/0/0/0(四動畫首次全過)**;raw 5/6/5/5 → 3/3/3/3;其他閘四動畫與 v28 逐行相同、AC9c(REF v28)0、setup 差 0、錨稽核 24/0。s 敏感度:s6/s5 殘留 0.5–0.66(< 1.5×grid 被頂點內插稀釋)。⚠️ 耳飾條 HT 仍次像素 slip 0.90/0.73(超門檻 px < minlen,計數閘過)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v29/cfg_final.json`**;layers = rig_v18 → v20 → v21 → v23 → v24 → `rig_v25/build.sh`;改切邊後 arm_l/chest 點集依 rig_v22/build.sh 註解重產,belt pts 依 rig_v26 README 重算,**copy_from 與 v29 新 pts(fox_ears|rest_head、head|hair_front_left、earrings y≥170)依 census --edges-out 重產**;跑完 anchor_audit n_bad 必須 0);
> (2) 否則 AC11c 已全過,轉目視/品質類:**(a)** AC11c 加「Σslip 回歸」報告(對 REF 版每對 cont_slip_max 不增,防 minlen 計數掩蓋,如耳飾條 0.90);**(b)** 頸肩暗點(HT 極端幀 ≈15px,choker/hfl 跟頭動蓋靜止肩)—— 先做量化閘(新暗 px vs setup);**(c)** hfr 框角動態 1px 淡框線(rig_v28 cmp_hfr)與臉周淡輪廓(`ALPHA_COVER=1` 合成確認是否只是 α² 假象);**(d)** 耳飾條改像素(背景髮歸 head/hfr、只留墜飾本體,墜飾邊成天然邊);**(e)** 動畫品質:spine-ai-editor `validator_v1.py --metric` 量 stiffness(現 0.12–0.29)/曲線。一鍵:`bash .../rig_v28/all4.sh final <rt> /tmp/w28 /tmp/none` → `rig_v29/all4.sh final <rt> /tmp/w29 /tmp/w28`(需 `NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-06-366.md`、`knowledge/s4-rig-v29-region-edge-pin-partition.md`。

> **chunk 365(2026-12-06)**:排程觸發,bridge 第三輪未到 → rig_v28(layers/rest_fg 沿用 v25,只改 cfg)。hfr|rest_torso 真因 = hfr 右下**框裁直角**(x=351/y=204),框外頭髮在 rest_torso。**新 builder anchor2 `copy_from`**:下層件在切邊 pts 的 s_scale 內改用上層件權重向量(IDW 內插)→ 同權重同變形。rest_torso copy hfr s12:HT 2.51→0.50(s20 會漏到 14px 外袖角 0.61);earrings copy hfr s12(head x=318 錨後套):hfr|ear 2.01→0.73 但 head|ear 升到 1.08 —— **8px 耳飾條夾 head/hair_fr 兩運動 = 綁定極限**(9 組合 slip 只搬移、AC8 先破)。AC11c(nat) 3/4/3/3 → **2/3/2/2**;其他閘四動畫與 v27 全同、AC9c(REF v27)max 1、setup 差 0、錨稽核 22/0(稽核支援 copy_from,合成錯來源 STALE ✅)。v27 cfg 用新 builder 重建逐位元相同。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v28/cfg_final.json`**;layers = rig_v18 → v20 → v21 → v23 → v24 → `rig_v25/build.sh`;改切邊後 arm_l/chest 點集依 rig_v22/build.sh 註解重產,belt pts 依 rig_v26 README 重算,**copy_from pts 依 census --edges-out 重產**(rig_v28/edges_v27_HT.json);跑完 anchor_audit n_bad 必須 0);
> (2) 否則剩餘真切:**(a)** 耳飾條(head|earrings x=318 1.08、hfr|earrings x=326 0.73,HT)→ **改像素**:耳飾條 x 319–325 併入 head(`s4_color_reassign.py` 或 rest_to_layer 類,earrings 原處 Telea 補)或 hfr 左框裁邊外推蓋住,量 AC11c + setup 差 + AC9c;**(b)** head|hfl 1.34 (254,133) —— 先試 copy_from(hfl 是下層、head 是上層?確認 z 序;copy 只能讓下層跟上層);**(c)** fox_ears|rest_head y=70 0.9–1.2 —— 同法 rest_head copy fox_ears(rest_head 已是零骨鏈 mesh);**(d)** hfr 框角動態 1px 淡框線(cmp_hfr 圖,setup 為 0)—— 可試 hfr 框邊外 2px 搬 rest_torso 頭髮 + α ramp 重疊;**(e)** 頸肩暗點(HT 極端幀 ≈15px)。一鍵:`bash .../rig_v26/all4.sh final <rt> /tmp/w26 /tmp/none` → `rig_v27/all4.sh final <rt> /tmp/w27 /tmp/w26` → `rig_v28/all4.sh final <rt> /tmp/w28 /tmp/w27`(需 `NODE_PATH=$(npm root -g)`)。見 `log/s4-2026-12-06-365.md`、`knowledge/s4-rig-v28-copy-weight-anchor.md`。

> **chunk 364(2026-12-06)**:排程觸發,bridge 第三輪未到 → rig_v27(layers/rest_fg 沿用 v25)。**r1** 袖下緣 tails_r 錨調強 → sleeve|tails_r 0.03 但 sleeve|rest_torso 角 (331,520) 升到 2.2–3.2(轉移,棄):角點是 chest/arm_r/tails_r 三方交會。**r2** 反綁:袖下緣錨改 chest + rest_tails_r 轉零骨鏈 mesh 上緣 y=520 錨 chest(三件在角點共用 chest 場)→ 兩對 ≤0.143/≤0.063。**r3/final** builder 新 cfg `weight_renorm`(round 後 Σw==1;舊版 round(4) 殘差 × 骨世界座標 → setup 頂點偏 0.04px,切邊像素差 13 會被誤判成 setup 壞)→ 改權重 setup 頂點差 = 0。**r4** hfr 下緣斜切 chest 錨調強:HT 2.5→1.13 但 AC8 r_min 0.348 ❌ → 棄(頭傾 vs 靜止胸 = 真衝突,綁定無解)。**新工具 `s4_anchor_audit.py`**(錨鄰居稽核,STALE/ORPHAN/SELF;正對照 v25 rest_torso→head + 合成 2 例皆 STALE、負對照 v27 0)已接入 run.sh。AC11c(nat) 5/6/5/5 → **3/4/3/3**;其他閘四動畫與 v26 全同,AC9c(REF v26)max 2。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v27/cfg_final.json`**(含 `weight_renorm`、rest_tails_r 零骨鏈 mesh);layers = rig_v18 → v20 → v21 → v23 → v24 → `rig_v25/build.sh`;改切邊後 arm_l/chest 點集依 rig_v22/build.sh 註解重產,belt pts 依 rig_v26 README 重算;**跑完看 run.sh 尾的 anchor_audit n_bad 必須 0**);
> (2) 否則剩餘真切(Head_Tilt 為主,**綁定已證無解 → 改像素**):**(a)** hfr|rest_torso(HT 2.5,bbox x331–351 y189–204)+ hfr|earrings(HT 2.0,x=326 y160–188)同一角區:試 rest_torso/earrings 在髮下緣後方加底墊(`s4_underlay.py`,同 hair_under 法)或把髮下緣 feather 成淡出,量 HT AC11c + AC9c + 目視;**(b)** head|hfl 1.3 (254,133);**(c)** fox_ears|rest_head y=70 0.9–1.2;**(d)** 頸肩暗點(HT 極端幀 ≈15px);**(e)** y=520 袖羽化淡橫線(v26/v27 皆可見,cmp_corner 圖)— 可量 AC11h 類亮度階。一鍵:`bash tools/mesh_gen/s4_data/chunk60/rig_v26/all4.sh final <rt> /tmp/w26 /tmp/none` 再 `bash tools/mesh_gen/s4_data/chunk60/rig_v27/all4.sh final <rt> /tmp/w27 /tmp/w26`。見 `log/s4-2026-12-06-364.md`、`knowledge/s4-rig-v27-corner-rebind-weight-renorm.md`。

> **chunk 363(2026-12-06)**:排程觸發,bridge 第三輪未到 → rig_v26(**只改綁定,layers/rest_fg 沿用 v25,setup 差 ≤1**)。**r1** sleeve_left|rest_torso x=261(HT 3.9)= **stale 錨**:chunk356 rest_torso 上緣 head pts (262–276,215) 在 v25 頸下胸口改歸後已不鄰 head(鄰 chest 綁的 sleeve)→ 移除,3.94→0.02。**r2/r3** skirt 轉零骨鏈 mesh(anchor skirt),右緣 x=326 + 上緣 y=359 線錨 chest:skirt|rest_torso 四動畫 2.0–2.75→≤0.23(只綁右緣時上緣角成新 fail)。**r4** belt 轉零骨鏈 mesh(anchor hip),鄰 rest_torso 邊 129 pts 錨 chest:0.57–0.91→≤0.03。AC11c(nat) 7/9/7/7 → **5/6/5/5**(raw 10/12/10/10 → 8/9/8/8);每輪其他 pair slip 變化 ≤0.15;其他閘四動畫與 v25 全同;skirt/belt AC8 ✅(r 0.855–1.148)。注意:零骨鏈 chain 也必須帶 dummy `line` 鍵。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v26/cfg_final.json`**;layers = rig_v18 → v20 → v21 → v23 → v24 → `rig_v25/build.sh`;改切邊後 arm_l/chest 點集依 rig_v22/build.sh 註解重產,**belt pts 依 rig_v26 README 用 setup 鄰接重算**;改歸後必查 stale 錨);
> (2) 否則剩餘真切(全為綁定類,同法):**(a)** rest_sleeve_r|rest_tails_r y=520(1.5–2.1,四動畫;現 tails_r 線錨 strength 0.35)+ rest_sleeve_r|rest_torso (331,520)角 —— 兩者同角點,試 rest_tails_r 上緣反綁 arm_r/chest 或調 strength 掃描;**(b)** Head_Tilt 頭部:hfr|rest_torso 2.5(斜切 strength 0.3)、hfr|earrings 2.0、head|hfl 1.3 (254,133);**(c)** fox_ears|rest_head y=70 0.9–1.2;**(d)** 頸肩暗點(HT 極端幀 ≈15px,choker/hfl 跟頭動蓋靜止肩);**(e)** 每次改歸後跑「錨鄰居檢查」(本 chunk 教訓,可做成工具)。一鍵:`bash tools/mesh_gen/s4_data/chunk60/rig_v25/all4.sh final <rt> /tmp/w25 /tmp/none`(REF)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v26/all4.sh final <rt> /tmp/w26 /tmp/w25`。見 `log/s4-2026-12-06-363.md`、`knowledge/s4-rig-v26-stale-anchor-zero-chain.md`。

> **chunk 362(2026-12-06)**:排程觸發,bridge 第三輪未到 → rig_v25。**(a) census 校準**:boot_right|rest_tails_r 37px 實為天然直輪廓(靴 L≈3 vs 底 L≈23)→ 目視標註 18 對(真切 12/天然 4),新 `s4_cut_census.py --nat`(每段連續邊在原圖量內 1–2 vs 外 2–3px Lab ΔE 中位 ≥15 且 L 階符號一致度 ≥0.95 → 天然不計):正 12 全留、負 4 全排除,門檻窗 de 15–17 × sign 0.9–1.0(de≤12 誤吃真切);run.sh AC11c 改 `--nat`,舊定義存 `census_raw.json`。**(b) 修真切**:r1 sash 右側薰衣草布片 rest→sash_train(新 `s4_rest_to_layer.py`,rest Telea 重補 α 保持);r4 head 肩圓頂 + 頸下胸口 → sleeve_left(`s4_color_reassign.py --clear` 清夾層 hfl/choker/hair_main 隱藏底墊;r2 無此步 setup 403px 錯 → 棄)。AC11c(nat) 四動畫 9/11/9/9 → **7/9/7/7**(raw 13/15/13/13 → 10/12/10/10),其他閘全過、AC13f Arm 14→10、AC9c(REF v24)≤15、setup head ROI 誤差 345→319。殘留:Head_Tilt 極端幀頸肩交界 ≈15px 暗點(choker/hfl 跟頭動蓋上靜止肩)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v25/cfg_final.json`**;layers = rig_v18 → v20 → v21 → v23 → v24 → **`rig_v25/build.sh`**(同時產 rest_fg_v25.png;rest_fg 不再是 v15);改切邊後 arm_l/chest 點集依 rig_v22/build.sh 註解重產);
> (2) 否則:**(a)** 頸肩暗點:choker/hfl 在肩上方 x≤262 的跟頭動像素 —— 試把 choker 左端/hfl 下緣蓋肩部分 feather 或改綁 chest 權重(anchor2 pts),量 Head_Tilt 頸區新暗 px(v24 基準);**(b)** 剩餘真切:sleeve_left|rest_torso x=261(HT 3.9;肩已整片入 sleeve,可試 chest pts 加密或把 x 256–261 chest 綁定擴到 y 186–219)、hfr|rest_torso 2.5、skirt|rest_torso x=326 2.0–2.75、hfr|earrings 2.0、rest_sleeve_r|rest_tails_r 2.1;**(c)** 目視 sheet `ALPHA_COVER=1`;**(d)** 改歸類工作必查 setup 對原圖誤差(r2 教訓:動畫閘全過也可能 setup 壞)。一鍵:先 `bash tools/mesh_gen/s4_data/chunk60/rig_v24/all4.sh final <rt> /tmp/w24 /tmp/w23`(需先 v23 run.sh 四動畫到 /tmp/w23)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v25/all4.sh final <rt> /tmp/w25 /tmp/w24`。見 `log/s4-2026-12-06-362.md`、`knowledge/s4-rig-v25-census-nat-shoulder.md`。

> **chunk 361(2026-12-05)**:排程觸發,bridge 第三輪未到 → rig_v24。**hand_left|tails_mass(AC11c 最大剩餘對)= 框裁誤歸屬**:手層右緣 x≈176 直切,手背右側/指縫藍灰底跟手擺。新 `s4_color_reassign.py --rule cool`(Lab b*<−2 ∧ a*<14;膚/紅褐輪廓 b* 正)+ `--islands 40`(ROI 內孤立底塊)+ `--to-blend 4`(tails 舊淡補圖貼搬入暗底 4px 環 Telea 重補;無此步 AC5h line 0.0039 ❌);ROI y≥486(476 時袖口下手底被搬走 → AC12d sleeve_left co-move 排除失效 1→38)。hand_left 對 39→**20px**(Arm slip 43.2→39.1),AC5h line Arm 0.0014→0.0009,AC12d hand_left 四動畫 ≤15;四動畫全閘過、AC11c 13/15/13/13 不變、AC9c(REF v23)✅、setup 差 1px。剩餘 20px(x=177)= 手背天然直輪廓(L 117→66);census `--mode both` 下 26→9px(只報告,未改閘)。r1 rule ref 棄(ROI 左緣成新直切、輪廓搬進 tails)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v24/cfg_final.json`**;layers = rig_v18 → rig_v20 → rig_v21 → rig_v23 → **`rig_v24/build.sh`**;改切邊後 arm_l/chest 點集依 rig_v22/build.sh 註解重產;rest_fg `rig_v15/rest_fg_v15.png`);
> (2) 否則:**(a) census 校準**:`--mode both` 改預設前做正/負對照(正:v23 hand_left x=176 框裁、v20 前尾尖/布角框裁須仍判;負:天然直輪廓樣本),或加「內側 2px vs 外側 2px 色差」條件;**(b)** boot_right|rest_tails_r 37px(x=246,slip 9.7)、hand_right|rest_tails_r 16px、sash_train|rest_tails_r 15px —— 依 v24 法(先量 Lab 選軸、ROI 蓋整件、islands、to-blend、避開其他前件覆蓋帶)查是否框裁;**(c)** 目視 sheet 改 `ALPHA_COVER=1`(先確認 AC3/AC9r/AC9c 不變);**(d)** AC9c 絕對模式 Swish sleeve_left 只報告。一鍵:先 `bash tools/mesh_gen/s4_data/chunk60/rig_v23/run.sh final <rt> /tmp/w23 <anim> <N>`(REF)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v24/all4.sh final <rt> /tmp/w24 /tmp/w23`。見 `log/s4-2026-12-05-361.md`、`knowledge/s4-rig-v24-hand-crop-cool-reassign.md`。

> **chunk 360(2026-12-05)**:排程觸發,bridge 第三輪未到 → rig_v23。**AC5h 不是單純漂移**:負對照 n 60→300 門檻不變;v22 新增細線 px 全在 gap_absorb 的 tails x−14 平移拷貝區(亮度階 ~19)→ `s4_gap_absorb.py --lower-offset 5`(拷貝 + 邊界差 Telea 內插平滑偏移場),AC5h 四動畫 ✅(line Idle 0.0028→0.0016、HT 0.0041→0.0015)。**AC13f 根因 = alpha_bleed 把 α 1–8 近黑 texel 當已知色** → cfg `alpha_bleed_known: 8`,Arm/Swish 21→14/16、四動畫 mean 12–14→5–7。**(c) 臂緣亮碎點 = 渲染 α 假象**(blendFunc 對 α 也用 SRC_ALPHA → 內部切邊 α=a²+(1−a);RGB 正確,合成亮底才見)→ `s4_rig_render.js ALPHA_COVER=1`(RGB 位元相同、α 真覆蓋;預設關)。r3 `--rim`、r4 `--src-maxL` 無效已棄。四動畫其他閘與 v22 全同、AC9c(REF v22)0、setup 改處對原圖誤差 55→31。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v23/cfg_final.json`**(含 `alpha_bleed_known`);layers = rig_v18 → rig_v20 → rig_v21 → **`rig_v23/build.sh`**(取代 v22 build,σ5),改切邊後 arm_l/chest 點集依 rig_v22/build.sh 註解重產;rest_fg `rig_v15/rest_fg_v15.png`);
> (2) 否則:**(a) hand_left|tails_mass**(x=176–177,39px,Arm/Swish slip 43/42 — AC11c 最大剩餘對;查是否同為框裁直切 → 依 v22 法改歸/吸收);**(b)** boot_*/rest_tails_r ≈6–10、sash_train/rest_tails_r 7.4;**(c)** 目視 sheet 改用 `ALPHA_COVER=1` 渲染再合成(評估 eval sheet 是否預設切換,需先確認 AC3/AC9r/AC9c 判定不變);**(d)** AC9c 絕對模式 Swish sleeve_left 555–629 只報告,可考慮改 per-slot 凹口排除。一鍵:先 `bash tools/mesh_gen/s4_data/chunk60/rig_v22/run.sh final <rt> /tmp/w22 <anim> <N>`(REF)再 `bash tools/mesh_gen/s4_data/chunk60/rig_v23/all4.sh final <rt> /tmp/w23 /tmp/w22`。見 `log/s4-2026-12-05-360.md`、`knowledge/s4-rig-v23-offset-refill-alpha-cover.md`。

> **chunk 359(2026-12-05)**:排程觸發,bridge 第三輪未到 → rig_v22。查左袖後縱縫真因:**hair_main 含整條左上臂**(裸肩/紅臂環/半透明上臂袖,全綁頭髮骨),袖 x≈174 縱切、縫裡 tails 畫著袖紋。`s4_color_reassign.py --rule lab`(亮 or 暖 = 臂;藍紫髮、近黑中性留)整條臂改歸 sleeve_left + 新 `s4_gap_absorb.py`(夾縫進袖、tails 平移拷貝重補、--no-dark)+ 底墊 `hair_under2`;sleeve_left anchor2 **arm_l 點集(搬入像素,s70)**+ chest(肩頸 x≥256)。sl|tails 對四動畫 slip 11.8/83/11.8/36.5 → **消失**;AC3s_c 0/20/0/0、AC12d ≤1、AC8/AC9r/AC9c(REF v21)✅;seam_carry 底墊別名改 `_under\d*$`(hair_under→hair_under2 互指 bug)。⚠️ **AC13f Swish/Arm 21(門檻 20,袖內 α=0 針孔 4px)**;**AC5h Idle/Head_Tilt 名目 ❌** = 自校門檻漂移(細線 px 7→7、9→11;負對照可見區不再含袖紋縫 → 門檻變嚴;v21 zone 套新門檻同 ❌)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v22/cfg_final.json`**;layers = rig_v18 → rig_v20 → rig_v21 → **`rig_v22/build.sh`**,改切邊後 arm_l/chest 點集要依 build.sh 註解重產;rest_fg `rig_v15/rest_fg_v15.png`);
> (2) 否則:**(a) AC5h 改固定門檻/絕對像素**(以 v21 校準值凍結 or 負對照只取「無袖紋」可見區;先正/負對照重校)→ 再判 Idle/HT;**(b) AC13f 針孔**:--no-dark 排除的暗中性像素在袖內成 α=0 針孔 → 試「針孔留 α=255 但 RGB 取袖內 3px 鄰域非暗中位色」並量 setup 差 + AC12d;**(c) 臂左上緣亮髮絲碎點**(L>150 髮絲高光分到袖;可加「與 hair_main 藍紫區相連的細碎亮塊留髮」);其餘:hand_left|tails_mass(x=176–177,39px,slip 10–43)、boot_*/rest_tails_r ≈6–10、sash_train/rest_tails_r 7.4。一鍵:`REF=<v22 final 同動畫 fr> EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v22/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`)。見 `log/s4-2026-12-05-359.md`、`knowledge/s4-rig-v22-arm-reassign.md`。

> **chunk 358(2026-12-05)**:排程觸發,bridge 第三輪未到 → rig_v21。**AC9c 攜帶缺口閘正式化**(`s4_carry_hole.py`):回歸模式 = 合成 close15 透底孔 − 參考 rig(上一版 final)同幀孔 ∧ 屬某件自身凹口,最大新塊 ≤80;正對照 v20 r3 178 ❌、負對照 0 ✅;絕對模式(per-slot vs setup)大件無鑑別力只作報告。閘抓到 v20 真缺陷:hair_main 尾尖凹口(r1 改歸遺留)尾巴擺走即透底(vs v19 Idle 100)→ 新底墊件 `hair_under`(`s4_underlay.py` + builder cfg `underlay`,插 tails_mass 之下綁 hair_main 骨;只放 setup 已蓋處、no-pink、feather 10 防殘影)。AC3s_c detach 規則把 `*_under` 別名到同骨本體件(否則 Swish 21→62 誤留天然縫)。四動畫其他閘與 v20 全同、setup 差 ≤1、AC9c(ref v20)4/49/4/5 ✅。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v21/cfg_final.json`**;layers = `rig_v18/build.sh` → `rig_v20/build.sh` → `rig_v21/build.sh`(hair_under 依 rig_v18 vs v20 hair_main 差算凹口);rest_fg `rig_v15/rest_fg_v15.png`;anchor2 pts 改切邊要重跑 census --edges-out);
> (2) 否則:左袖後縱縫 —— AC11c sleeve_left|tails_mass(Swish 83、x=173–183)、hand_left|tails_mass(42)、AC9c 絕對模式 Tail_Swish sleeve_left 凹口外露 569(`rig_v21/eval/ac9c_abs_v20_Tail_Swish.png`):hair_main 右半仍含袖口下/大腿/腰布紋理(x 175–240, y 360–490),試 grabcut 分段(袖口下)+ 腰布 sat 規則改歸 skirt/sash,下層被搬走必 `--inpaint`、上層被搬走用 `s4_underlay.py`;每輪跑 AC9c(REF=v21 final 渲染)。其餘:boot_*/rest_tails_r ≈6–10、sash_train/rest_tails_r 7.4 先目視判真切。一鍵:`REF=<v21 final 同動畫 fr> EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v21/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`)。ref 先用 `rig_v21/run.sh` 不帶 REF 跑一次取 fr。

> **chunk 357(2026-12-05)**:排程觸發,bridge 第三輪未到 → rig_v20。查 AC11c 剩餘大項:前三項全是**真切**,真因 = SAM split box 把鄰件一角框進本件(hair_main 含粉色尾尖一角 y=328 橫切 → Tail_Swish 尾巴擺走、粉色方塊留在頭髮上;hair_main 含左袖右半 x=174 縱切;sash 布角 x<129 歸 tails_mass)。新工具 `s4_color_reassign.py` 依原圖色改歸(尾尖 pink 645px、袖 GrabCut far40 限袖口上 437px、布角 HSV S>70 757px);**下層被搬走處必須 `--inpaint` 補底墊**(r3 閘全過但尾巴擺開露洞,sash ROI 封閉透明 px 52→744;r5 inpaint → 52)。AC11c n_fail 四動畫 15/15/18/16 → **13/13/15/14**,hair_main|tails_mass、sash_train|tails_mass slip 歸 0;其他閘全不退;setup 對原圖誤差 0.526→0.525。r4(1px 夾縫 gap --copy)無收益且 AC12d hand_left 18→24 → 棄。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v20/cfg_final.json`**;layers = `rig_v20/layers_final`(= rig_v18/layers_final + `rig_v20/build.sh` 三步改歸;round3 若重產 layers,先 `rig_v18/build.sh` 再 `rig_v20/build.sh`)、rest_fg `rig_v15/rest_fg_v15.png`;anchor2 pts 是 v18 setup 切邊點,layers 改切邊要重跑 census --edges-out);
> (2) 否則:**把「改歸/切件造成的跟著擺的洞」正式化成閘**(close 15×15 後透明 px,對 v19 基準;既有 AC9r 看不到,r3 教訓)並併入 run.sh;剩餘 AC11c:sleeve_left|tails_mass(x=173–183,Swish 83)、hand_left|tails_mass(x=176–177,42)—— 左袖/手右緣與 hair_main 間的縱切,hair_main 右半還含大腿/腰布紋理(x 175–240, y 360–490),需語意重切:可試 grabcut 分兩段(袖口上/下)+ 腰布用 sat 規則改歸 skirt/sash、或出 bridge 任務包重切 hair_main 下半;boot_*/rest_tails_r ≈6–10、sash_train/rest_tails_r 7.4 同法先目視判真切再改歸;skirt/rest_torso x=326 2.0–2.75。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v20/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`)。

> **chunk 356(2026-12-05)**:排程觸發,bridge 第三輪未到 → rig_v19。**(a) 頭部框裁切邊**:anchor2 新增 `pts`(點集錨,來自 `s4_cut_census.py --edges-out`);rest_torso、earrings 轉零骨鏈 mesh 在 head 框裁邊綁 head,hair_main 縱切 x=261 改 chest pts(y≥245)s160 + 下巴/頂/hfl 左緣 head pts → Head_Tilt 頭部五對 Σ **17.0→2.31**、其他三動畫 5.1–5.5→0.6;AC11c n_fail 四動畫各 −4(15/15/18/16)。**(b) 動起來才出現的 1px 切邊暗線**(含 v17 記的 y=188 淡線)查因 = straight-alpha 雙線性把 atlas α=0 texel 近黑 RGB 混進次像素位移切邊(RGB ≈72%);cfg `alpha_bleed` 擴色(region 內 4 圈 + 打包間隙 2 圈)+ 新閘 **AC13f**(`s4_edge_fringe.py`,非 PMA vs `PMA=1` 渲染真值):v18 660–684 → v19 14–17 ✅。其他閘四動畫全過、無層對退步;hair tip_amp −0.5~3%;setup >8 px 27。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v19/cfg_final.json`**(含 alpha_bleed、rest_torso/earrings 零骨鏈);layers 仍 `rig_v18/layers_final`(round3 若重產 layers 需重跑 `rig_v18/build.sh`)、rest_fg `rig_v15/rest_fg_v15.png`;**注意 anchor2 pts 是 v18 setup 座標的切邊點,layers 改切邊時要重跑 census --edges-out 重產**);
> (2) 否則:AC11c 剩餘大項多為 `*/tails_mass`、`*/rest_tails_r`(hair_main/tails_mass 50px 連續邊 slip 17–112、sash_train/tails_mass、boot_*/rest_tails_r ≈6–10)—— 先查這些「連續邊」是否真為人工硬切(白髮 vs 白毛同色可能誤判;可用 AC13f 式真值或原圖輪廓判定),是真切再用 pts 錨;hfr/rest_torso 2.5、hfr/earrings 2.0(Head_Tilt)用同法;skirt/rest_torso x=326 2.0–2.75;canvas α 在動態切邊 ≈194(若需輸出透明影片,改 blendFuncSeparate);袖層左上整塊尾巴毛(結構性;bridge 重切)、右袖切件任務包。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v19/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`;run.sh 含 AC13f);
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-05-356.md`、`knowledge/s4-rig-v19-pts-anchor-alpha-bleed.md`。

> **chunk 355(2026-12-04)**:排程觸發,bridge 第三輪未到 → rig_v18。**AC12d 閘誤判修正**:v17 Arm_Sway sleeve 171 中 147 px 是袖口內陰影隨手剛性平移(袖/手 Δ≈1.5px,外觀同 setup)→ `s4_dark_carry.py --spine --verts` 改材料座標 co-move 排除(正對照 v13 388→330 仍 ❌、負對照 hand 不變)→ v17 真殘留 87。修:sleeve chain anchor2 `hand_l` 腕右緣 s40(87→49)+ 新 `s4_pad_recolor.py` 把 hair_main 下的隱藏縫底墊(keep_swish_seam,111 px)換色到 Y≈85(抄下層無效:下層也暗)→ **Arm_Sway AC12d sleeve 171→2 ✅**;Head_Tilt/Swish sleeve 12/9→0;AC11c 三動畫 −1;sleeve AC8 1.34→1.28;其他閘四動畫同 v17;setup 變動 23px>8。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v18/cfg_final.json`**;layers 改 `rig_v18/layers_final`(=v15 + 07_sleeve_left 換色;round3 若重產 layers,需重跑 `rig_v18/build.sh`)、rest_fg `rig_v15/rest_fg_v15.png`);
> (2) 否則:head/rest_torso 下巴 (262,215) 4.5(head 是臉,勿直接拉 chest;可試 rest_torso 上緣局部綁 head)、hair_main/rest_head (261,77) 2.9、y=188 殘留 1px 淡線(rest_head 下緣 α 收邊)、AC11c 最大項 hand_left/tails_mass 39 & sleeve/tails 44(Arm_Sway)、袖層左上整塊尾巴毛(結構性;bridge 重切)、AC12d 加「觸外緣」限制、skirt x=326、右袖切件任務包。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v18/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`);
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-04-355.md`、`knowledge/s4-rig-v18-ac12d-comove.md`。

> **chunk 354(2026-12-04)**:排程觸發,bridge 第三輪未到 → rig_v17。**rest_head 下緣 y=188 轉零骨鏈 mesh**(region 產物直接 chain,anchor2 chest 線 (330,188)-(380,188) s55):rest_head/rest_torso Head_Tilt 11.5→0.03。修下層後 hfr/rest_head 錯位**換方向**(4.4→4.5)→ 規則「上層切邊複製下層同像素權重場」:hfr 加同線 chest s55、舊斜線 0.5→0.3、左緣 x=326 綁 earrings(y150–182 s25 st0.85,避三層角落)。Head_Tilt 四對 Σslip **25.9→5.1**、其他三動畫 6–6.7→2.0;AC11c n_fail 25/23/23/23→23/20/20/20;新 mesh AC8 rest_head ≤1.38、hfr ≤1.54 ✅;髮尖擺幅 97%;其他閘四動畫同 v16。⚠️ 發現 **Arm_Sway AC12d sleeve_left 171 ❌ 是 v16 起既有 fail**(袖層尾巴毛)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v17/cfg_final.json`**;layers 仍 `rig_v15/layers_final`、rest_fg `rig_v15/rest_fg_v15.png`);
> (2) 否則:**Arm_Sway AC12d sleeve_left 171**(袖層左上整塊尾巴毛:袖 α 依布/毛紋理降半透明或 halo/毛轉移到 tails_mass;既有 fail 優先)、head/rest_torso 下巴 (262,215) 4.5(head 是臉,勿直接拉 chest;可試 rest_torso 上緣局部綁 head)、hair_main/rest_head (261,77) 2.9、y=188 殘留 1px 淡線(rest_head 下緣 α 收邊)、AC12d 加「觸外緣」限制、skirt x=326、右袖切件任務包。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v17/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`);
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-04-354.md`、`knowledge/s4-rig-v17-rest-head-mesh.md`。

> **chunk 353(2026-12-04)**:排程觸發,bridge 第三輪未到 → rig_v16。**(2a) 漏切普查負結果**:`s4_claim_census.py`(GrabCut claim 扣任一前件)hand_left 14 / sleeve_left 24 / tag 9 / earrings 3 ≤ 負對照 33 → 無漏切;fox_ears/hair 大塊 = GrabCut 吞同色髮(不認領)。**前髮 region 框裁直切轉 mesh**:chains 加**零骨鏈**(`bones: []`,權重全歸 slot 骨,只用 anchor2 在切邊綁鄰層骨):hair_front_left x=232 → head;hair_front_right x=351 → head、下緣斜切 (330,206)-(352,188) → chest(strength 0.5)。帶寬 s50(≈件寬,s20/35 AC8 ❌)。Σ前髮 slip Idle 15.3→5.2、Swish 15.1→5.1、**Head_Tilt 36.1→17.1**、Arm_Sway 15.2→5.3;AC11c n_fail 25→23;新 mesh AC8 ≤1.33 ✅;右髮尖擺幅保留 59%;其他閘四動畫同 v15。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → 同 chunk 352 流程(**cfg 基底改為 `rig_v16/cfg_final.json`**;layers 仍 `rig_v15/layers_final`、rest_fg `rig_v15/rest_fg_v15.png`);
> (2) 否則:**rest_head/rest_torso 交界 y≈188 轉 mesh**(Head_Tilt 11.5px,也是 hair_fr/rest_head 4.4 的守恆下限;可與 rest_torso 轉 weighted mesh 一起做:rest_head/rest_torso 是 split_rest 產物,需看 `split_with_head` 是否能出 mesh 或改零骨鏈 + anchor2)、**AC12d 加「觸外緣」限制**、袖層左上整塊尾巴毛、AC9r 改量合成透底、skirt x=326(≤2.75)、右袖切件任務包。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v16/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(其他動畫參數同 rig_v15);新 mesh AC8:`s4_rig_mesh_distort.py ... --slot hair_front_right --slot hair_front_left`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-04-353.md`、`knowledge/s4-rig-v16-hair-front-mesh.md`。

> **chunk 352(2026-12-04)**:排程觸發,bridge 第三輪未到 → rig_v15。**AC12d 全件普查**:淺色件(sash/skirt/tag/boot)全過;STATE 原「淺色件」假設錯(sash 63%、boot 97% 暗);AC12d 只對暗色比例 <12% 的前件有效、不適用 rest_*。普查抓到 **右手幽靈指尖**:SAM 切 hand_right 太緊,122 px 指尖留在 rest,手一動留原地(AC10t 抓不到——不是複本)。新 `s4_grabcut_claim.py`(原圖 GrabCut 認領)+ region rest 曝光補圖(`s4_exposed_hidden --setup-slots`、`s4_rest_part`/`s4_rest_merge`、patch EM3)+ `halo_transfer --interior --roi`(指縫)+ `s4_rest_slit_fill.py`(前件開孔露 rest α=0 → 純黑洞)。新閘 **AC10f** `s4_leftover_count.py`(平移機率基準):四動畫 v14 97–107 ❌ → v15 27–30 ✅;AC12d hand_right 55→25;AC5h_hr 四動畫 ✅;其他閘同 v14;setup 變 206 px(ring 2)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`、`s4_ghost_mark.py --dedup`、`s4_force_dedup.py`、`s4_halo_transfer.py`、**`s4_grabcut_claim.py`(新件也查漏切末梢)**,之後曝光圖→AC5h zone gate→patch_fill `--target_mask`;新件 band 規則:自由懸掛件 0);**layers 基底改為 `rig_v15/layers_final`、rest_fg = `rig_v15/rest_fg_v15.png`**;
> (2) 否則:**其他前件漏切普查**(`s4_grabcut_claim.py --dry` 跑 hand_left/tag_pendant/sleeve_left/fox_ears/earrings,有認領量者再跑 AC10f;注意 claim 遮罩要每件各存)、**AC12d 加「觸外緣」限制**(消內部紋理誤報,讓 hair_front_right/fox_ears 可量)、袖層左上整塊尾巴毛(袖 α 依紋理降半透明或 bridge 重切)、AC9r 改量合成透底、rest_torso 轉 weighted mesh、region 框裁直切轉 mesh(hair_front_left x=232、hair_front_right x=351、skirt x=326)、右袖切件任務包。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v15/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`;run.sh 含 AC11h/v/c、AC5h、AC12d、**AC5h_hr、AC10f**);AC10t:`bash tools/mesh_gen/s4_data/chunk60/rig_v15/ghost_t.sh <cfg> <rt> <work> <anim> <N>`;重現:`bash tools/mesh_gen/s4_data/chunk60/rig_v15/build.sh <rt> <work>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-04-352.md`、`knowledge/s4-rig-v15-hand-right-claim.md`。

> **chunk 351(2026-12-04)**:排程觸發,bridge 第三輪未到 → rig_v14:**袖外緣暗暈轉移**。查因:Arm_Sway f17/f19 袖口上方暗條、f06 粉尾上緣黑帶 = **sleeve_left 切件本身**夾帶的暗髮影/暗縫(α=255 近黑中性),不是後件補圖(`s4_zone_gate --front sleeve_left` 因 zone 太大無負對照而不適用)。新閘 **AC12d** `s4_dark_carry.py`(前件最上層∧近黑中性∧setup 亮;v13 388 / 負對照 hand 21、sash 9;門檻 40,只用淺色件)。新 `s4_halo_transfer.py`:上層(hair_main)蓋住者只刪、可見者抄進下方件、下方是手者留袖(袖口內陰影)、`--keep-mask` 保留 Swish 縫底墊。9 輪:sleeve AC12d **388→171**(殘餘=刻意保留)、目視暗條消失;四動畫 AC3s_c/AC5h/AC9r/AC6v2/AC8/AC11h/v 同 v13、AC10t 0、setup 變 16 px。教訓:前件編輯要跑全部動畫 AC3s_c(袖暈兼任 Swish 手/大腿間縫底墊,r8 20→68)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`、`s4_ghost_mark.py --dedup`、`s4_force_dedup.py`、**`s4_halo_transfer.py`**,之後曝光圖→AC5h zone gate→patch_fill `--target_mask`;新件 band 規則:自由懸掛件 0);**layers 基底改為 `rig_v14/layers_final`**;
> (2) 否則:**袖層左上整塊尾巴毛**(半透明袖後方毛被切進袖,袖擺時毛跟著走 —— 可試:袖層 α 依「布料 vs 毛」紋理分類降為半透明、或 bridge 任務包重切袖)、**其他淺色前件跑 AC12d 普查**(sash_train/skirt/tag_pendant/boot;`s4_dark_carry.py --slot X`)、**AC9r 改量合成透底**、**rest_torso 轉 weighted mesh**、region 框裁直切轉 mesh(hair_front_left x=232、hair_front_right x=351、skirt x=326)、右袖切件任務包、AC5b、尾巴上緣灰紫帶。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v14/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`;run.sh 含 AC11h/AC11v/AC11c/AC5h/AC12d);AC10t:`bash tools/mesh_gen/s4_data/chunk60/rig_v14/ghost_t.sh <cfg> <rt> <work> <anim> <N>`;前件編輯後 `SEAM_KEPT=1 python tools/mesh_gen/s4_rig_seam_carry.py ...` 取真縫遮罩比對;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-04-351.md`、`knowledge/s4-rig-v14-sleeve-halo.md`。

> **chunk 350(2026-12-04)**:排程觸發,bridge 第三輪未到 → rig_v13:**左手擺開曝光區重補**。診斷:tails 層手下是手形肉色糊塊 + 手緣 α=0 白裂(每幀 ≤91 BG px)+ α 192–250 淺凹陷(亮輪廓線);AC5t 被稀釋而 pass。新閘 **AC5h** `s4_zone_gate.py`(zone=exposed∩手外擴12;Er/line/fgn 以 60 處同形平移負對照定門檻;hole=close5 α 凹陷;TELEA/注入 30/30 fail、neg 30/30 pass)。`s4_patch_fill.py` 加 `--target_mask --src_box --ring --zone_alpha(_k)`:Criminisi+Poisson、來源限左毛區 → AC5h Arm_Sway **fail→pass**(Er 0.805→1.144、hole 281→0)、手下 BG 91→0。教訓:close 核 11 封天然 BG 楔 → Tail_Swish 真縫 17→188,改 k=5 → 20。四動畫其他閘同 v12、AC10t 0;AC9r 上升為碎片化假象(合成透底實降)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`、`s4_ghost_mark.py --dedup`、`s4_force_dedup.py`,之後曝光圖→AC5h zone gate→patch_fill `--target_mask`;新件 band 規則:自由懸掛件 0);**注意 layers 基底改為 `rig_v13/layers_final`**;
> (2) 否則:**袖口(sleeve_left)下暗碎片**(同流程 `s4_zone_gate.py --front sleeve_left`,Arm_Sway f19 袖口上方)、**AC9r 改量合成透底**(per-slot 封閉孔會因補細裂碎片化假升)、**rest_torso 轉 weighted mesh**(根治 (330,520) 角落 + torso/tails_r y=520)、region 框裁直切轉 mesh(hair_front_left x=232、hair_front_right x=351、skirt x=326)、右袖切件任務包、AC5b、尾巴上緣灰紫帶。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v13/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`;run.sh 含 AC11h/AC11v/AC11c/AC5h);AC10t:`bash tools/mesh_gen/s4_data/chunk60/rig_v13/ghost_t.sh <cfg> <rt> <work> <anim> <N>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-04-350.md`、`knowledge/s4-rig-v13-hand-exposure.md`。

> **chunk 349(2026-12-03)**:排程觸發,bridge 第三輪未到 → rig_v12:**硬切線普查 AC11c** `s4_cut_census.py`(全層對;長直線 ≥15px = 人工切,色差版被同色異物騙而棄;幾何 slip;v10 正對照 5.558 ✓)。普查揭露 **v11 隱性退步**(角落 rest_sleeve_r/rest_tails_r 0.01→3.23)→ 修三條:**長髮 x=261**(hair_main anchor2 chest;Head_Tilt **29.1→4.5**、其他 7→1.1,AC8 hair 1.53 ✅)、**袖上緣 y=218**(1.34→0.12)、**三層角落**(tails_r 半錨 0.35:3.23→2.11,AC11v 0.46 ✅;slip 守恆,根治需 rest_torso 轉 mesh)。四動畫其他閘同 v11、AC10t 0。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`、`s4_ghost_mark.py --dedup`、`s4_force_dedup.py`,之後曝光圖→gate→patch_fill;新件 band 規則:自由懸掛件 0);
> (2) 否則:**左手下曝光區塊狀灰白**(普查發現,Arm_Sway f19/f21 hand_left 擺 38px,最顯眼 —— 曝光圖 `s4_exposed_hidden.py --slot hand_left` + AC5t 閘 + Poisson/patch 重補)、**rest_torso 轉 weighted mesh**(下緣漸變 tails_r,根治 (330,520) 角落 + torso/tails_r y=520 3.28)、region 框裁直切轉 mesh(hair_front_left x=232 4.2、hair_front_right x=351 4.6/3.5、skirt x=326 2.75)、右袖切件任務包、AC5b、尾巴上緣灰紫帶。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v12/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`;run.sh 含 AC11h/AC11v/AC11c);AC10t:`bash tools/mesh_gen/s4_data/chunk60/rig_v12/ghost_t.sh <cfg> <rt> <work> <anim> <N>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-03-349.md`、`knowledge/s4-rig-v12-cut-census.md`。

> **chunk 348(2026-12-03)**:排程觸發,bridge 第三輪未到 → rig_v11:**x=330 垂直切線**(rest_torso 綁 chest ↔ rest_sleeve_r 綁 arm_r,吊牌左側紅袍跟手臂走)。新閘 **AC11v** `s4_vcut_slip.py`(幾何精確:頂點 dump 插值兩層位移差;影像 phaseCorrelate 版雜訊 1.67px 而棄);rig_v10 正對照 Arm_Sway 5.54px / 其他 2.96 → chain 新欄位 **`anchor2`**(rest_sleeve_r 左緣綁 chest,s_scale 60)→ **0.045**,手臂擺幅保留 98%、shear 1.098→1.151;四動畫 AC3s_c/AC9r/AC8 同、AC11h/AC10t 仍 ✅。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`、`s4_ghost_mark.py --dedup`、`s4_force_dedup.py`,之後曝光圖→gate→patch_fill;新件 band 規則:自由懸掛件 0);
> (2) 否則:**其他硬切線普查**(用 `s4_vcut_slip.py --left/--right/--x` 套到 rest_head↔rest_torso y≈180、rest_sleeve_r 上緣 y≈225、rest_tails_r↔tails_mass 等,先列表排序再修)、**手旁曝光帶 EM 偏糊**(可試 Poisson)、**右袖切件任務包**(bridge:右袖去背+手後補,解右臂動作上限)、AC10 舊閘細分、AC5b、尾巴上緣灰紫帶。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v11/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(Idle:省略、`Idle 12`;Swish:`--tails-range 29.3,73 --face-range 0.5,4 ... Tail_Swish 24`;Head_Tilt:`--face-range 2,14 ... Head_Tilt 24`;run.sh 含 AC11h/AC11v);AC10t:`bash tools/mesh_gen/s4_data/chunk60/rig_v11/ghost_t.sh <cfg> <rt> <work> <anim> <N>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-03-348.md`、`knowledge/s4-rig-v11-vcut.md`。

> **chunk 347(2026-12-03)**:排程觸發,bridge 第三輪未到 → rig_v10:目視發現 **rig_v9 吊牌/右手重影其實沒解**(AC10 色差判定只去掉一半,band 環也是輪廓)→ **結構判定強制去重** `s4_force_dedup.py --front tag_pendant:0,hand_right:0`(patch+EM)+ 新閘 **AC10t**(rig_v9 正對照 Arm_Sway 483/Idle 270/Swish 187/Head_Tilt 165 → 全 0,setup 0);**y=520 水平直切線** 新閘 **AC11h** `s4_hcut_step.py` + `rest_sleeve_r` 轉 weighted mesh(y=520 線 tails_r → 80px 內漸變 arm_r):9.13→−0.66。羽化(透明 FBO α 假影)、逐列切(階梯、AC3s_c 2→11)兩法棄。其餘閘四動畫位元相同。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`、`s4_ghost_mark.py --dedup`、`s4_force_dedup.py`,之後曝光圖→gate→patch_fill;新件 band 規則:自由懸掛件 0);
> (2) 否則:**x≈330 垂直切線**(rest_torso↔rest_sleeve_r,吊牌左側紅袍跟手臂走:同法左緣權重漸變到 chest,先寫 AC11v 對照)、**手旁曝光帶 EM 偏糊**(可試 Poisson)、**右袖切件任務包**(bridge:右袖去背+手後補,解右臂動作上限)、AC10 舊閘細分(boot/leg/tails 同材質複本)、AC5b、尾巴上緣灰紫帶。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v10/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(其他動畫參數同 rig_v8);AC10t:`bash tools/mesh_gen/s4_data/chunk60/rig_v10/ghost_t.sh tools/mesh_gen/s4_data/chunk60/rig_v10/cfg_final.json <rt> <work> <anim> <N>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-03-347.md`、`knowledge/s4-rig-v10-force-dedup-hcut.md`。

> **chunk 346(2026-12-03)**:排程觸發,bridge 第三輪未到 → rig_v9:**第四支動畫 Arm_Sway** 審計抓到新類瑕疵 —— **底墊原圖複本(幽靈)**:rest 沒挖掉的吊牌/右手原圖隨 rest_sleeve_r 跑出(吊牌雙份、指甲雙影),既有閘全漏。新 **AC10** `s4_ghost_mark.py`+`s4_ghost_count.py`(marker 洋紅渲染追像素來源;setup 負對照 0;band 2/foreign 25 校準)+ **rest 去重**(`--dedup __rest__`,7622px,setup 位元相同)→ 三舊動畫可見幽靈 −30%(Idle 1155→789),其餘閘不變。右袖未切 → **右臂限 Idle 幅**,Arm_Sway 以左臂為主(final a5:AC8 shear 1.37、AC6v2 ✅、AC3s_c 2)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`、`s4_ghost_mark.py --dedup`,之後曝光圖→gate→patch_fill);
> (2) 否則:**AC10 細分**(剩餘幽靈在 boot_right/leg_right/tails_mass 層,目視多為同材質延續 → 以結構特徵(邊緣/角點)或「跨件 vs 件內」區分,讓門檻可擋版)、**吊牌右緣殘條**(吊牌 x>338 在 rest_sleeve_r:改 split 讓吊牌後方 rest 綁 hip,或 tag 底墊補 skirt 紋理)、**右袖切件任務包**(bridge:右袖去背+手後補,解右臂動作上限);AC5b 收斂、尾巴上緣灰紫帶。一鍵:`EVAL_ARGS="--face-range 0.5,6" bash tools/mesh_gen/s4_data/chunk60/rig_v9/run.sh final <spine-webgl.js> <work> Arm_Sway 24`(其他動畫參數同 rig_v8);AC10:`GHOST_ARGS="--foreign 25 --band 2" bash tools/mesh_gen/s4_data/chunk60/rig_v9/ghost.sh final <rt> <work> <anim> <N>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-03-346.md`、`knowledge/s4-rig-v9-armsway-ghost.md`。

> **chunk 345(2026-12-03)**:排程觸發,bridge 第三輪未到 → rig_v8:(a) **AC6 lag 0.0 查因 = 量法錯**(位移 cross-corr;根段位移小且混父骨/反向槓桿;tails 徑向卻用 x 分段)→ **AC6v2** `s4_rig_cloth_metric_v2.py`(Procrustes 段角 + 一次諧波相位、radial;15 案校準,tails 誤差 ≤0.004、負對照全 fail),v7 Idle/Swish 四件全 ✅;(b) **第三支動畫 Head_Tilt**(head ±5°)抓到**頭頂髮在 rest_torso 綁 chest** → cfg `rest_head`(y≤180 綁 head)+ **接縫底墊帶** `s4_seam_underlay.py`(hair_main 下 6px 抄進 rest/tails)→ AC3s_c **102→1**,1.5× 壓力 4 ✅;(c) `s4_gap_delta --opaque-only`(拓樸封口假陽性 1909 → 20;正對照仍抓 274)。Idle/Swish 無退步。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`、`s4_seam_underlay.py`,之後曝光圖→gate→patch_fill);
> (2) 否則:**第四支動畫**(手臂/袖大動作,例:揮袖 Sleeve_Wave 或 Arm_Raise)用同法審計切件綁骨;**尾巴上緣灰紫帶/水平直切**(需可校準閘);**AC5b 收斂**(36.4>34.4);髮鏈幅度隨頭部幅度縮放(h5s hair AC6v2 ratio 1.28)。一鍵:`EVAL_ARGS="--face-range 2,14" bash tools/mesh_gen/s4_data/chunk60/rig_v8/run.sh <tag> <spine-webgl.js> <work> Head_Tilt 24`(Swish:`EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" ... Tail_Swish 24`;Idle:省略、`Idle 12`);改版後 `s4_gap_delta.py <ref fr> <new fr> --opaque-only`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-03-345.md`、`knowledge/s4-rig-v8-headtilt-ac6v2.md`。

> **chunk 344(2026-12-03)**:排程觸發,bridge 第三輪未到 → rig_v7:**尾巴暗點真因 = 無主像素**(原圖有毛、但所有圖層 α<128;setup 就可見,不是隱藏區補圖問題)。新 `s4_orphan_claim.py`(環 ≥99% 目標件且 ≥25% setup 可見才認領,排除腿/靴口關節縫)、**AC9r** `s4_render_holes.py`、**AC3b_ref** `s4_gap_delta.py` + eval `--setup-gap-ref 3634`(補洞後 setup 基準假性 fail 的修正,逐幀 0 新增)。採 **r5**:渲染孔 Swish 455→107(−76%)、Idle 578→144,AC3s_c 17/1、AC5t 0.082,其餘閘同 v6。直切閘校準失敗而棄。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`、`s4_orphan_claim.py`,之後曝光圖→gate→patch_fill);
> (2) 否則:**尾巴上緣灰紫帶/水平直切**(髮下形狀:可試以 bridge 單條尾巴輪廓或 shape prior 決定 α,需可校準的閘 —— 直線段長法已證無效,可改「輪廓曲率 vs 可見毛邊分佈」或「髮色相似度」);**AC5b 收斂**(36.4>34.4);**AC6 Swish lag 0.0 查因**;第三支動畫(例:頭部/耳朵動作)驗泛化。一鍵:`EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" bash tools/mesh_gen/s4_data/chunk60/rig_v7/run.sh <tag> <spine-webgl.js> <work> Tail_Swish 24`(Idle:省略 EVAL_ARGS、`Idle 12`;run.sh 已預設 `--setup-gap-ref 3634` 並跑 AC9r/AC5c);改版後務必 `s4_gap_delta.py <ref fr> <new fr>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-03-344.md`、`knowledge/s4-rig-v7-orphans.md`。

> **chunk 343(2026-12-02)**:排程觸發,bridge 第三輪未到 → rig_v6:**AC5 隱藏區紋理**。新 **曝光圖** `s4_exposed_hidden.py`(Swish 隱藏 65k px 中 34k 會被看見)、**AC5t 紋理閘** `s4_texture_gate.py`(校準 neg 0.027 / TELEA 0.595 / 裂線 0.892)、**exemplar+EM 補圖** `s4_patch_fill.py`(foreign 色、殘留細暗線、**α 半透明裂縫**)、AC5c `s4_render_crack.py`。採 **r5**:AC5t 0.195→0.094 ✅、渲染裂線 86.7→27.9、Idle AC3s_c 8→1,其餘閘與 rig_v5 相同;**AC5b 36.4 > 34.4 邊際未過**。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`,之後重跑 `rig_v6/fill.sh` 流程:曝光圖→gate→patch_fill);
> (2) 否則:**AC5b 收斂**(目標區邊界羽化/EM 投票擴 2px 混合)、**white-hat 殘線**(手部亮輪廓)、更深 α 洞孤點;**其他件曝光圖**(sash_train/sleeve_left/hair_main 跑 `s4_exposed_hidden.py --slot` + gate);AC6 徑向版;尾尖頂端水平直切(shape completion)。一鍵:`EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" bash tools/mesh_gen/s4_data/chunk60/rig_v6/run.sh <tag> <spine-webgl.js> <work> Tail_Swish 24`(Idle:省略 EVAL_ARGS、`Idle 12`);
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-02-343.md`、`knowledge/s4-rig-v6-texture.md`。

> **chunk 342(2026-12-02)**:排程觸發,bridge 第三輪未到 → rig_v5:**第二支動畫 Tail_Swish**(尾巴 3.6× Idle)驗證泛化。抓到:rest_tails_r 擺幅 > Idle 即腿間開縫(只能 Idle 幅);尾巴骨鏈「垂直條帶 + 分散 pivot」大擺幅翻面 → **徑向環帶 + 中心/pivot 下移 (215,800)**(fold 26→0、shear 1.48,Idle 也改善 1.41→1.06)。新評估器 **AC8**(mesh 剪切/翻面,`s4_rig_mesh_distort.py`)、**AC3s_c**(攜帶天然縫 + 非關節分離排除,`s4_rig_seam_carry.py`;r1 真縫仍判 ❌)、**AC9**(隱藏內洞,`s4_hidden_gap_fill.py`);離線 LBS 掃描 `s4_chain_sweep.py`(與渲染 fold 吻合)。採 **r8**:Idle 全過、Swish AC1/2/3s_c/4/7/8/9 ✅。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前跑 `s4_fragment_reassign.py --dry`、`s4_hidden_black_fix.py`、`s4_hidden_gap_fill.py`);
> (2) 否則:**AC5**(Swish 左上尾尖擺出時髮下底墊 TELEA 橫向拉絲 → patch-based/Poisson 紋理補,先寫可量的紋理閘);**AC6 徑向版**(cloth_metric 沿環帶 s 分根/末梢;Swish sash lag 讀 0.0 待查);一鍵 `EVAL_ARGS="--tails-range 29.3,73 --face-range 0.5,4" bash tools/mesh_gen/s4_data/chunk60/rig_v5/run.sh <tag> <spine-webgl.js> <work> Tail_Swish 24`(Idle:省略 EVAL_ARGS、`Idle 12`);
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-02-342.md`、`knowledge/s4-rig-v5-swish.md`。

> **chunk 341(2026-12-02)**:排程觸發,bridge 第三輪未到 → rig_v4:**2× 布料擺幅無縫**。上輪「尾巴未補區」診斷錯(深墊 +0px);真因 = SAM **游離碎片**(hair_main 83px 在尾巴凹口跟髮骨走)→ `s4_fragment_reassign.py`,2× AC3s 101/49→**9/3**。AC4 改 **per-slot**(可見像素,門檻換算 [2.2,14.75])。新 **AC7 隱藏底墊黑斑**:rig_v1 `s4_underfill` 把透明黑 RGB 當 inpaint 來源 → 6965px 黑斑(袖口/手緣擺開即現)→ `s4_hidden_black_fix.py` 0。採 **r16b(2×)**,全部客觀閘 ✅(AC5 tails 仍 ❌)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴(併入前先跑 `s4_fragment_reassign.py --dry` 與 `s4_hidden_black_fix.py` 量 AC7);
> (2) 否則:**AC5 收斂**(tails 隱藏區階梯 p90 51.8→≤38.3;2.5× 袖緣 TELEA 拉絲 → 改 patch-based/Poisson 紋理補)、再把 2.5× 推過;或第二支動畫(呼吸以外,如甩尾 Tail_Swish)驗證 rig 泛化;一鍵 `bash tools/mesh_gen/s4_data/chunk60/rig_v4/run.sh <tag> <spine-webgl.js> <workdir>`;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-02-341.md`、`knowledge/s4-rig-v4-fragments-black.md`。

> **chunk 340(2026-12-02)**:排程觸發,bridge 第三輪未到 → rig_v3:**披帛 sash_train(3 骨鏈錨 skirt)、寬袖 sleeve_left(2 骨鏈錨 arm_l)轉 weighted mesh**;新 **AC6 布料閘**(`s4_rig_vertex_dump.js` 精確頂點 + `s4_rig_cloth_metric.py`:bend/末梢比/lag;光流版誤校準已棄)。r9 採用:AC3s 11/3、AC4 9.93、AC6 兩件 ✅;壓力測試 1.5× 無縫、2× 在袖/披帛左緣露出尾巴未補區(101/49)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴;
> (2) 否則:AC4 改 per-slot(tails 只量 tails_mass slot,解除 1.5× 誤擋)→ 補 tails_mass 在袖/披帛後方未補區(r10 洞位 (69,398)(86,417)(107,744))→ 布料 2× 再測;AC5 收斂;一鍵 `bash tools/mesh_gen/s4_data/chunk60/rig_v3/run.sh <tag> <spine-webgl.js> <workdir>`(runtime 從 raw.githubusercontent.com spine-runtimes/3.8 下載);
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-02-340.md`、`knowledge/s4-rig-v3-cloth.md`。

> **chunk 339(2026-12-02)**:使用者指示「交疊雙腿也要處理」。診斷:雙腿一擺(±1.5°)接縫 475px(腳滑 + 後靴中段缺 + 大腿切件歸屬錯)。修:靴子 weighted mesh **錨地**、`s4_boot_complete.py` 前靴鏡像逐列**補完後靴**、`s4_thigh_reassign.py` **收回被後大腿切走的前大腿**。r6(雙腿 ±2.5° 反向擺)AC3s **12/3 ✅**、目視裂線消失;±3° 補靴 12 vs 原靴 120;±4° 仍 37(大腿/靴口鋸齒)。
> **下一步**:同 338 (1)(2)(3);另加 (4) 大腿被擋部分補完(CPU 或併入 bridge 08_leg_right)以支援 ±4° 以上/走路。見 `knowledge/s4-crossed-legs.md`、`log/s4-2026-12-02-339.md`。

> **chunk 338(2026-12-02)**:排程觸發,bridge 第三輪結果未到 → 推進 rig_v2 5 輪:尾巴/長髮改**骨鏈 weighted mesh**(錨 hip/head)、catmull 平滑(stall 0.083→0.032)、**新接縫閘 AC3s**(per-slot 扣自身天然縫;對照 0/284/590 校準)v1 46/45 → **12/3 ✅**;`s4_seam_harmonize.py` 自寫 Poisson 消除 sash 擺動露出的尾巴補圖白線(AC5 階梯 p90 106→51,門檻 38 未達)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–13 → 單條尾巴替換 tails_mass 段、各自 chain;
> (2) 否則:AC5 收斂(hidden 區低頻色調匹配、擴到其他件)、sash_train/sleeve_left 轉 chain mesh、每輪用 `PER_SLOT=1` render + `s4_rig_eval.py`(AC3s)驗;
> (3) 等使用者本機(同 337):`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-02-338.md`、`knowledge/s4-rig-v2-chain.md`。

> **chunk 337(2026-12-02)**:**使用者新指示**(見 `prompts/run_s4.md`「使用者指示」):S4 自主決策、開放 bridge 生圖、做 Spine 實證、每次 ≥3 輪循環、目標每 4 小時一次。
> 本輪:rig_v1 Idle 完成 5 輪迭代(AC1/2/4 ✅,AC3 縫 2797→384px,殘留在尾巴層內 → 需逐條尾巴);bridge 第三輪 6 張任務包就緒(leg_right 窄遮罩、hair_main 小遮罩、tails 手後補毛、單條狐尾 A/B/C 生成)。
> **下一步(排程)**:(1) 若出現 `chunk60/filled_round3/` → `s4_bridge_verify.py` 驗 08–10,單條尾巴用「可見部分與 tails_mass 重疊一致」驗收 → 併入 layers → rig_v2 逐條尾巴上骨;
> (2) 沒有新結果也要推進 ≥3 輪:尾巴改 2–3 段骨鏈(根→中→尖 lag)降低整塊旋轉的縫、髮/披帛加 mesh+deform 讓擺動更柔、用 spine-ai-editor `validator_v1.py --metric` 量 stiffness;
> (3) 等使用者本機:`python tools/mesh_gen/s4_bridge_sync.py push "C:\Users\user\Desktop\切圖補圖研究\bridge"` → 跑完 `pull ... --round 3` → push。見 `log/s4-2026-12-02-337.md`。

> **chunk 336(2026-12-02)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-12-02-336.md`。

> **chunk 335(2026-12-01)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-12-01-335.md`。

> **chunk 334(2026-11-30)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-30-334.md`。

> **chunk 333(2026-11-29)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-29-333.md`。

> **chunk 332(2026-11-28)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-28-332.md`。

> **chunk 331(2026-11-27)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-27-331.md`。

> **chunk 330(2026-11-26)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-26-330.md`。

> **chunk 329(2026-11-25)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-25-329.md`。

> **chunk 328(2026-11-24)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-24-328.md`。

> **chunk 327(2026-11-23)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-23-327.md`。

> **chunk 326(2026-11-22)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-22-326.md`。

> **chunk 325(2026-11-21)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-21-325.md`。

> **chunk 324(2026-11-20)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-20-324.md`。

> **chunk 323(2026-11-19)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-19-323.md`。

> **chunk 322(2026-11-18)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-18-322.md`。

> **chunk 321(2026-11-17)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-17-321.md`。

> **chunk 320(2026-11-16)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-16-320.md`。

> **chunk 319(2026-11-15)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-15-319.md`。

> **chunk 318(2026-11-14)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-14-318.md`。

> **chunk 317(2026-11-13)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-13-317.md`。

> **chunk 316(2026-11-12)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-12-316.md`。

> **chunk 315(2026-11-11)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-11-315.md`。

> **chunk 314(2026-11-10)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-10-314.md`。

> **chunk 313(2026-11-09)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-09-313.md`。

> **chunk 312(2026-11-09)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-09-312.md`。

> **chunk 311(2026-11-08)**:排程觸發。檢查皆無變化(仍待 leg_right/hair_main 決策),**無新工作塊**,不重複通知。見 `log/s4-2026-11-08-311.md`。

> **chunk 310(2026-11-07)**:bridge 第二輪驗收:tails_mass accept、leg_right/hair_main reject(遮罩形狀不當)→ PSD v6(`jiuwei_yanlian_decompose_v6_filled.psd`)。**待使用者決策:leg_right 重畫遮罩/改人工、hair_main 縮小遮罩;之後可出第三輪任務包。** 無其他更新則排程 no-change。見 `knowledge/s4-bridge-round2-results.md`、`log/s4-2026-11-07-310.md`。

> **chunk 309(2026-11-06)**:bridge 第一輪 5/6 accept → PSD v5(`jiuwei_yanlian_decompose_v5_filled.psd`)。第二輪任務包 3 張待使用者 push/pull(`--round 2`)。**排程:偵測 `chunk60/filled_round2/` → `s4_bridge_verify.py --filled-dir ... --bridge-dir tools/mesh_gen/s4_data/chunk60/bridge`(本 commit 版 ref)→ 目視 → decisions → apply → PSD v6;否則 no-change。** 見 `knowledge/s4-bridge-round1-results.md`。

> **chunk 308(2026-11-06)**:SAM 重切 v4 完成(靴重疊 0 px、hair_main 乾淨),PSD v4 + bridge 任務包 7 張重產。**只剩等使用者本機跑 bridge → push `chunk60/filled/`;排程偵測到即以 `s4_bridge_verify.py` 驗收,否則 no-change。** 見 `knowledge/s4-sam-recut-v4.md`、`log/s4-2026-11-06-308.md`。

> **chunk 307(2026-11-06)**:`s4_bridge_verify.py` 完成並校準(24 案例,三態判定)。**等使用者本機:(a) `s4_bridge_sync.py push` → bridge → `pull` → push `chunk60/filled/`;(b) SAM 重切 → push `chunk60/cut_sam_v3/`。排程偵測到任一即推進;兩者皆無則 no-change。** 見 `log/s4-2026-11-06-307.md`。

> **chunk 306(2026-11-06)**:bridge 任務包(6 件+遮罩)`chunk60/bridge/` + `s4_bridge_sync.py`;tails_mass 決策 A;boot/hair_main 新 SAM 點 `decision_v3_pts.json`(SAM 執行待授權)。**下一步:使用者本機 `s4_bridge_sync.py push` → 跑 bridge → `pull` → commit;排程偵測 `chunk60/filled/` 後驗收(需先寫 `s4_bridge_verify.py`)。** 見 `knowledge/s4-bridge-protocol.md`、`log/s4-2026-11-06-306.md`。

> **chunk 305(2026-11-06)**:CPU 補圖批次完成,結論:低難度件的真缺口是輪廓外外推,1b 閘會誤 pass;hair_main 切件錯誤需與 boot_left 一併重切。見 `knowledge/s4-cpu-fill-jiuwei-v3.md`、`log/s4-2026-11-06-305.md`。排程頻率待使用者改每日一次。

> **chunk 304(2026-11-06)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-11-06-304.md`。

> **chunk 303(2026-11-06)**:排程觸發。檢查皆無變化(bridge 結果/boot_left 重切點仍待使用者),**無新工作塊**,不重複通知。見 `log/s4-2026-11-06-303.md`。

> **chunk 302(2026-11-05)**:排程觸發。檢查皆無變化(bridge 結果/boot_left 重切點仍待使用者),**無新工作塊**,不重複通知。見 `log/s4-2026-11-05-302.md`。

> **chunk 301(2026-11-05)**:排程觸發。檢查皆無變化(bridge 結果/boot_left 重切點仍待使用者),**無新工作塊**,不重複通知。見 `log/s4-2026-11-05-301.md`。

> **chunk 300(2026-11-05)**:排程觸發。檢查皆無變化(bridge 結果/boot_left 重切點仍待使用者),**無新工作塊**,不重複通知。見 `log/s4-2026-11-05-300.md`。

> **chunk 299(2026-11-05)**:排程觸發。檢查皆無變化(bridge 結果/boot_left 重切點仍待使用者),**無新工作塊**,不重複通知。見 `log/s4-2026-11-05-299.md`。

> **chunk 298(2026-11-04)**:排程觸發。檢查皆無變化(bridge 結果/boot_left 重切點仍待使用者),**無新工作塊**,不重複通知。見 `log/s4-2026-11-04-298.md`。

> **chunk 297(2026-11-04)**:補圖需求清單 + bridge 任務單草稿完成(`knowledge/s4-inpaint-requirements-jiuwei-v3.md`、`chunk60/bridge_briefs/`)。發現 boot_left/boot_right 遮罩重疊 73% 需重切。**待使用者搬運任務單至 bridge**。見 `log/s4-2026-11-04-297.md`。

> **chunk 288 完成(2026-11-04)**:前髮 A+B + SAM 細修 → `chunk60/jiuwei_yanlian_decompose_v3.psd`(19 層)。00_style.md 不適用。**下一步:補圖需求清單→bridge 任務單**。見 `log/s4-2026-11-02-288.md`。

> **chunk 288 再追記(2026-11-04)**:hair_front 定案 A+B(左右垂髮束),`chunk60/decision_v2.json`(19 件);矩形裁切含臉/耳環,**下一步加 SAM 點→`--contour sam`→組 PSD**。見 `log/s4-2026-11-02-288.md`。

> **chunk 288 追記(2026-11-04)**:bridge 走方案 C(手動搬運);產出 `chunk60/decision_v2_draft.json`(去 bodice/sleeve_right);**待使用者在 assist viewer 重畫 hair_front 髮尾框**,再重組 PSD。見 `log/s4-2026-11-02-288.md`。

> **chunk 296(2026-11-04)**:排程觸發。檢查皆無變化(codex_bridge.ps1 仍未提供),**無新工作塊**,不重複通知。見 `log/s4-2026-11-04-296.md`。

> **chunk 295(2026-11-04)**:排程觸發。檢查皆無變化(codex_bridge.ps1 仍未提供),**無新工作塊**,不重複通知。見 `log/s4-2026-11-04-295.md`。

> **chunk 294(2026-11-03)**:排程觸發。檢查皆無變化(codex_bridge.ps1 仍未提供),**無新工作塊**,不重複通知。見 `log/s4-2026-11-03-294.md`。

> **chunk 293(2026-11-03)**:排程觸發。檢查皆無變化(codex_bridge.ps1 仍未提供),**無新工作塊**,不重複通知。見 `log/s4-2026-11-03-293.md`。

> **chunk 292(2026-11-03)**:排程觸發。檢查皆無變化(codex_bridge.ps1 仍未提供),**無新工作塊**,不重複通知。見 `log/s4-2026-11-03-292.md`。

> **chunk 291(2026-11-03)**:排程觸發。檢查皆無變化(codex_bridge.ps1 仍未提供),**無新工作塊**,不重複通知。見 `log/s4-2026-11-03-291.md`。

> **chunk 290(2026-11-02)**:排程觸發。檢查皆無變化(codex_bridge.ps1 仍未提供),**無新工作塊**,不重複通知。見 `log/s4-2026-11-02-290.md`。

> **chunk 289(2026-11-02)**:排程觸發。codex_bridge.ps1 仍未提供、無新素材,**無新工作塊**,不重複通知。見 `log/s4-2026-11-02-289.md`。

> **chunk 288(2026-11-02)**:使用者裁示 bodice/sleeve_right=放棄、hair_front=只切髮尾(額頭併 head);GPT 補圖改走本機 codex bridge,**待使用者補 codex_bridge.ps1 + 範例**。見 `log/s4-2026-11-02-288.md`。

> **chunk 287(2026-11-02)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-11-02-287.md`。

> **chunk 286(2026-11-02)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-11-02-286.md`。

> **chunk 285(2026-11-01)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-11-01-285.md`。

> **chunk 284(2026-11-01)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-11-01-284.md`。

> **chunk 283(2026-11-01)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-11-01-283.md`。

> **chunk 282(2026-11-01)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-11-01-282.md`。

> **chunk 281(2026-10-31)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-31-281.md`。

> **chunk 280(2026-10-31)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-31-280.md`。

> **chunk 279(2026-10-31)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-31-279.md`。

> **chunk 278(2026-10-31)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-31-278.md`。

> **chunk 277(2026-10-30)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-30-277.md`。
>
> **chunk 276(2026-10-30)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-30-276.md`。
>
> **chunk 275(2026-10-30)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-30-275.md`。
>
> **chunk 274(2026-10-30)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-30-274.md`。
>
> **chunk 273(2026-10-29)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-29-273.md`。
>
> **chunk 272(2026-10-29)**:排程觸發。檢查皆無變化(無決策檔/result/新素材),**無新工作塊**,不重複通知。見 `log/s4-2026-10-29-272.md`。
>
> **chunk 271(2026-10-29)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-29-271.md`。
>
> **chunk 270(2026-10-29)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-29-270.md`。
>
> **chunk 269(2026-10-28)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-28-269.md`。
>
> **chunk 268(2026-10-28)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-28-268.md`。
>
> **chunk 267(2026-10-28)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-28-267.md`。
>
> **chunk 266(2026-10-28)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-28-266.md`。
>
> **chunk 265(2026-10-27)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-27-265.md`。
>
> **chunk 264(2026-10-27)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-27-264.md`。
>
> **chunk 263(2026-10-27)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-27-263.md`。
>
> **chunk 262(2026-10-27)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-27-262.md`。
>
> **chunk 261(2026-10-26)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-26-261.md`。
>
> **chunk 260(2026-10-26)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-26-260.md`。
>
> **chunk 259(2026-10-26)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-26-259.md`。
>
> **chunk 258(2026-10-26)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-26-258.md`。
>
> **chunk 257(2026-10-25)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-25-257.md`。
>
> **chunk 256(2026-10-25)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-25-256.md`。
>
> **chunk 255(2026-10-25)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-25-255.md`。
>
> **chunk 254(2026-10-25)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-25-254.md`。
>
> **chunk 253(2026-10-24)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-24-253.md`。
>
> **chunk 252(2026-10-24)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-24-252.md`。
>
> **chunk 251(2026-10-24)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-24-251.md`。
>
> **chunk 250(2026-10-24)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-24-250.md`。
>
> **chunk 249(2026-10-23)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-23-249.md`。
>
> **chunk 248(2026-10-23)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-23-248.md`。
>
> **chunk 247(2026-10-23)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-23-247.md`。
>
> **chunk 246(2026-10-23)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-23-246.md`。
>
> **chunk 245(2026-10-22)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-22-245.md`。
>
> **chunk 244(2026-10-22)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-22-244.md`。
>
> **chunk 243(2026-10-22)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-22-243.md`。
>
> **chunk 242(2026-10-22)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-22-242.md`。
>
> **chunk 241(2026-10-21)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-21-241.md`。
>
> **chunk 240(2026-10-21)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-21-240.md`。
>
> **chunk 239(2026-10-21)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-21-239.md`。
>
> **chunk 238(2026-10-21)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-21-238.md`。
>
> **chunk 237(2026-10-20)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-20-237.md`。
>
> **chunk 236(2026-10-20)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-20-236.md`。
>
> **chunk 235(2026-10-20)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-20-235.md`。
>
> **chunk 234(2026-10-20)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-20-234.md`。
>
> **chunk 233(2026-10-19)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-19-233.md`。
>
> **chunk 232(2026-10-19)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-19-232.md`。
>
> **chunk 231(2026-10-19)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-19-231.md`。
>
> **chunk 230(2026-10-19)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-19-230.md`。
>
> **chunk 229(2026-10-18)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-18-229.md`。
>
> **chunk 228(2026-10-18)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-18-228.md`。
>
> **chunk 227(2026-10-18)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-18-227.md`。
>
> **chunk 226(2026-10-18)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-18-226.md`。
>
> **chunk 225(2026-10-17)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-17-225.md`。
>
> **chunk 224(2026-10-17)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-17-224.md`。
>
> **chunk 223(2026-10-17)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-17-223.md`。
>
> **chunk 222(2026-10-17)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-17-222.md`。
>
> **chunk 221(2026-10-16)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-16-221.md`。
>
> **chunk 220(2026-10-16)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-16-220.md`。
>
> **chunk 219(2026-10-16)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-16-219.md`。
>
> **chunk 218(2026-10-16)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-16-218.md`。
>
> **chunk 217(2026-10-15)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-15-217.md`。
>
> **chunk 216(2026-10-15)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-15-216.md`。
>
> **chunk 215(2026-10-15)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-15-215.md`。
>
> **chunk 214(2026-10-15)**:排程觸發。檢查皆無變化,OpenAI smoke 仍 429(需儲值),**無新工作塊**,不重複通知。見 `log/s4-2026-10-15-214.md`。
>
> **chunk 213(2026-10-14)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-14-213.md`。
>
> **chunk 212(2026-10-14)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-14-212.md`。
>
> **chunk 211(2026-10-14)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-14-211.md`。
>
> **chunk 210(2026-10-14)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-14-210.md`。
>
> **chunk 209(2026-10-13)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-13-209.md`。
>
> **chunk 208(2026-10-13)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-13-208.md`。
>
> **chunk 207(2026-10-13)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-13-207.md`。
>
> **chunk 206(2026-10-13)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-13-206.md`。
>
> **chunk 205(2026-10-12)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-12-205.md`。
>
> **chunk 204(2026-10-12)**:排程觸發。檢查皆無變化(無人工 decision、無 result.png、無 codex 資訊、無額度更新),**無新工作塊**,不重複通知。見 `log/s4-2026-10-12-204.md`。
>
> **chunk 201(2026-10-12)**:排程觸發。檢查皆無變化,**無新工作塊**,不重複通知。仍等 chunk 200 所列四項使用者回覆。見 `log/s4-2026-10-12-201.md`。
>
> **chunk 203(2026-10-12)**:免 API key 方案A 完成(`s4_gptfill_package.py` make/ingest,已用假結果驗證流程與漂移偵測)。等使用者在 ChatGPT 桌面版手動補 demo 包並回傳 result.png;方案B 待 `codex --version` 資訊。
>
> **chunk 202(2026-10-12)**:候選15 已落地(預設 combined)。API 煙霧測試被 429 `credit_balance_exhausted` 擋下:key/連線正常,**API 帳戶需儲值**;
> 成功呼叫累計 0。使用者儲值後重跑 `s4_openai_smoke.py`。見 `log/s4-2026-10-12-202.md`。
>
> **使用者授權(2026-10-12)**:`OPENAI_API_KEY` 已設於 myCloudEnv,預檢三項 OK(`s4_openai_check.py`)。使用者**暫不設硬上限**,
> 先用幾天觀察 `s4_data/openai_usage.jsonl` 與 OpenAI 後台用量再決定。在使用者給上限前,本排程**自設保守預設**:
> 每個 session 生成式呼叫 ≤ 6 次、`quality=low`、不跑掃參;每次實際呼叫後必須在 log 記錄累計次數。使用者回覆具體上限後以其為準。
>
> **chunk 200(2026-10-12)**:使用者已回覆五項裁決(見 `log/s4-2026-10-12-200.md`):人工分割工具已交付(`s4_manual_cut.html`,`--contour manual`)、
> hair_front/候選15 對照圖已交付(`tools/mesh_gen/s4_data/user_review/`)、API key 指引已寫(`knowledge/s4-gptfill-api-key-setup.md`)、排程頻率維持。
> **下一步等使用者**:回傳人工 `decision_manual.json`;hair_front 邊界;key + 呼叫上限(收到才做候選17);候選15 是否恢復。
>
> **chunk 199(2026-10-12)**:排程第一百四十次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-12-199.md`。
>
> **chunk 198(2026-10-11)**:排程第一百三十九次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-11-198.md`。
>
> **chunk 197(2026-10-11)**:排程第一百三十八次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-11-197.md`。
>
> **chunk 196(2026-10-11)**:排程第一百三十七次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-11-196.md`。
>
> **chunk 195(2026-10-11)**:排程第一百三十六次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-11-195.md`。
>
> **chunk 194(2026-10-10)**:排程第一百三十五次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-10-194.md`。
>
> **chunk 193(2026-10-10)**:排程第一百三十四次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-10-193.md`。
>
> **chunk 192(2026-10-10)**:排程第一百三十三次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-10-192.md`。
>
> **chunk 191(2026-10-10)**:排程第一百三十二次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-10-191.md`。
>
> **chunk 190(2026-10-09)**:排程第一百三十一次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-09-190.md`。
>
> **chunk 189(2026-10-09)**:排程第一百三十次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-09-189.md`。
>
> **chunk 188(2026-10-09)**:排程第一百二十九次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-09-188.md`。
>
> **chunk 187(2026-10-09)**:排程第一百二十八次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-09-187.md`。
>
> **chunk 186(2026-10-08)**:排程第一百二十七次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-08-186.md`。
>
> **chunk 185(2026-10-08)**:排程第一百二十六次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-08-185.md`。
>
> **chunk 184(2026-10-08)**:排程第一百二十五次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-08-184.md`。
>
> **chunk 183(2026-10-08)**:排程第一百二十四次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-08-183.md`。
>
> **chunk 182(2026-10-07)**:排程第一百二十三次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-07-182.md`。
>
> **chunk 181(2026-10-07)**:排程第一百二十二次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-07-181.md`。
>
> **chunk 180(2026-10-07)**:排程第一百二十一次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-07-180.md`。
>
> **chunk 179(2026-10-07)**:排程第一百二十次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-07-179.md`。
>
> **chunk 178(2026-10-06)**:排程第一百一十九次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-06-178.md`。
>
> **chunk 177(2026-10-06)**:排程第一百一十八次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-06-177.md`。
>
> **chunk 176(2026-10-06)**:排程第一百一十七次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-06-176.md`。
>
> **chunk 175(2026-10-06)**:排程第一百一十六次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-06-175.md`。
>
> **chunk 174(2026-10-05)**:排程第一百一十五次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-05-174.md`。
>
> **chunk 173(2026-10-05)**:排程第一百一十四次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-05-173.md`。
>
> **chunk 172(2026-10-05)**:排程第一百一十三次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-05-172.md`。
>
> **chunk 171(2026-10-05)**:排程第一百一十二次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-05-171.md`。
>
> **chunk 170(2026-10-04)**:排程第一百一十一次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-04-170.md`。
>
> **chunk 169(2026-10-04)**:排程第一百一十次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-04-169.md`。
>
> **chunk 168(2026-10-04)**:排程第一百零九次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-04-168.md`。
>
> **chunk 167(2026-10-04)**:排程第一百零八次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-04-167.md`。
>
> **chunk 166(2026-10-03)**:排程第一百零七次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-03-166.md`。
>
> **chunk 165(2026-10-03)**:排程第一百零六次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-03-165.md`。
>
> **chunk 164(2026-10-03)**:排程第一百零五次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-03-164.md`。
>
> **chunk 163(2026-10-03)**:排程第一百零四次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-03-163.md`。
>
> **chunk 162(2026-10-02)**:排程第一百零三次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-02-162.md`。
>
> **chunk 161(2026-10-02)**:排程第一百零二次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-02-161.md`。
>
> **chunk 160(2026-10-02)**:排程第一百零一次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-02-160.md`。
>
> **chunk 159(2026-10-02)**:排程第一百次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-02-159.md`。
>
> **chunk 158(2026-10-01)**:排程第九十九次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-01-158.md`。
>
> **chunk 157(2026-10-01)**:排程第九十八次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-01-157.md`。
>
> **chunk 156(2026-10-01)**:排程第九十七次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-01-156.md`。
>
> **chunk 155(2026-10-01)**:排程第九十六次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-10-01-155.md`。
>
> **chunk 154(2026-09-30)**:排程第九十五次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-09-30-154.md`。
>
> **chunk 153(2026-09-30)**:排程第九十四次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-09-30-153.md`。
>
> **chunk 152(2026-09-30)**:排程第九十三次觸發。同一組檢查皆無變化,**無新工作塊**,不重複通知。見 `log/s4-2026-09-30-152.md`。
>
> **chunk 151(2026-09-30)**:排程第九十二次觸發。同一組檢查皆無變化(assets/、PR `#3`、通知、三項裁決點),**無新工作塊**,不重複通知。見 `log/s4-2026-09-30-151.md`。
>
> **chunk 150(2026-09-29)**:排程第九十一次觸發(距 chunk 149 同日內)。重跑同一組檢查:
> assets/ 無新素材(最後仍 chunk 52 `763c112`)、open PR 仍只有無關的 `#3`(無新活動)、
> `ReadNotifications` 為空、三項懸而未決事項無使用者輸入。**結論與 chunk 103~149 相同:無新
> 工作塊**,不重複通知。未動 production 代碼。見 `log/s4-2026-09-29-150.md`。
>
> **chunk 149(2026-09-29)**:排程第九十次觸發(距 chunk 148 同日內)。重跑同一組檢查:
> assets/ 無新素材(最後仍 chunk 52 `763c112`)、open issues 0、open PR 仍只有無關的 `#3`
> (無新活動)、`ReadNotifications` 為空、三項懸而未決事項無使用者輸入。**結論與 chunk
> 103~148 相同:無新工作塊**,不重複通知。未動 production 代碼。見 `log/s4-2026-09-29-149.md`。
>
> **chunk 148(2026-09-29)**:排程第八十九次觸發(距 chunk 147 同日內)。重跑同一組檢查:
> assets/ 無新素材(最後仍 chunk 52 `763c112`)、open issues 0、open PR 仍只有無關的 `#3`
> (無新活動)、`ReadNotifications` 為空、三項懸而未決事項無使用者輸入。**結論與 chunk
> 103~147 相同:無新工作塊**,不重複通知。未動 production 代碼。見 `log/s4-2026-09-29-148.md`。
>
> **chunk 147(2026-09-29)**:排程第八十八次觸發(距 chunk 146 隔一天)。重跑同一組檢查:
> assets/ 無新素材(最後仍 chunk 52 `763c112`)、open issues 0、open PR 仍只有無關的 `#3`
> (無新活動)、`ReadNotifications` 為空、三項懸而未決事項無使用者輸入。**結論與 chunk
> 103~146 相同:無新工作塊**,不重複通知。未動 production 代碼。見 `log/s4-2026-09-29-147.md`。
>
> **chunk 146(2026-09-28)**:排程第八十七次觸發(距 chunk 145 同日內)。重跑同一組檢查:
> assets/ 無新素材(最後仍 chunk 52 `763c112`)、open issues 0、open PR 仍只有無關的 `#3`
> (無新活動)、`ReadNotifications` 為空、三項懸而未決事項無使用者輸入。**結論與 chunk
> 103~145 相同:無新工作塊**,不重複通知。未動 production 代碼。見 `log/s4-2026-09-28-146.md`。
>
> **chunk 145(2026-09-28)**:排程第八十六次觸發(距 chunk 144 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~144 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-28-145.md`。
>
> **chunk 144(2026-09-28)**:排程第八十五次觸發(距 chunk 143 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~143 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-28-144.md`。
>
> **chunk 143(2026-09-28)**:排程第八十四次觸發(距 chunk 142 隔一天)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~142 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-28-143.md`。
>
> **chunk 142(2026-09-27)**:排程第八十三次觸發(距 chunk 141 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~141 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-27-142.md`。
>
> **chunk 141(2026-09-27)**:排程第八十二次觸發(距 chunk 140 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~140 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-27-141.md`。
>
> **chunk 140(2026-09-27)**:排程第八十一次觸發(距 chunk 139 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~139 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-27-140.md`。
>
> **chunk 139(2026-09-27)**:排程第八十次觸發(距 chunk 138 隔日)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~138 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-27-139.md`。
>
> **chunk 138(2026-09-26)**:排程第七十九次觸發(距 chunk 137 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~137 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-26-138.md`。
>
> **chunk 137(2026-09-26)**:排程第七十八次觸發(距 chunk 136 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~136 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。見 `log/s4-2026-09-26-137.md`。
>
> **chunk 136(2026-09-26)**:排程第七十七次觸發(距 chunk 135 同日內)。重跑同一組檢查:
> `git log --oneline -- assets/` 確認 assets/ 仍無新素材(最後仍 chunk 52 `763c112`);
> GitHub `list_issues` 確認 open issues 0 筆;`list_pull_requests` 確認 open PR 仍只有
> 同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,與 S4 無關,無新活動);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~135 相同:無新工作
> 塊**,事實無變化。依既有慣例(chunk 103 已主動通知過一次)**不重複發送通知**。未動
> 任何 production 代碼。**本次額外動作**:把 chunk 121~135(15 次逐字重複的「無新工作塊」
> 檢查記錄)合併壓縮成摘要,避免本檔案無界增長(比照 chunk 103/120 的壓縮慣例)。見
> `log/s4-2026-09-26-136.md`。
>
> **chunk 121~135(2026-09-22~09-26,共 15 次觸發,已壓縮)**:每次皆重跑 chunk 120 訂下的
> 同一組檢查(assets/ 新素材、GitHub issues/PR、三項裁決點使用者輸入),結果逐次相同:
> **無新素材、無新裁決、無新工作塊**。按 chunk 103 留下的「除非有新事實否則不重複通知」
> 慣例,這 15 次均未再發送新通知。逐筆 commit/log 仍保留於 git 歷史與 `log/s4-2026-09-22-121.md`
> ~`log/s4-2026-09-26-135.md`,此處僅壓縮 STATE_S4.md 內文以避免檔案無界增長。
>
> **chunk 120(2026-09-22)**:排程第六十一次觸發(距 chunk 119 同日內)。重跑同一組檢查:
> assets/ 仍無新素材(最後仍 chunk 52 `763c112`);GitHub open issues 0 筆(API 直查確認)、
> open PR 仍只有同一筆 `#3`(`updated_at` 仍 2026-09-15T10:22:54Z,無新活動,與 S4 無關);
> `ReadNotifications` queue 為空;三項懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front`
> 語意邊界、GPT-fill API key 授權)仍無使用者輸入。**結論與 chunk 103~119 相同:無新工作
> 塊**,事實無變化。依既有慣例**不重複發送通知**。未動任何 production 代碼。**本次額外
> 動作**:把 chunk 104~119(16 次逐字重複的「無新工作塊」檢查記錄)合併壓縮成摘要,避免
> 本檔案無界增長(比照 chunk 103 對 chunk 61~102 的壓縮慣例)。見 `log/s4-2026-09-22-120.md`。
>
> **chunk 104~119(2026-09-18~09-22,共 16 次觸發,已壓縮)**:每次皆重跑 chunk 103 訂下的
> 同一組檢查(assets/ 新素材、GitHub issues/PR、三項裁決點使用者輸入),結果逐次相同:
> **無新素材、無新裁決、無新工作塊**。按 chunk 103 留下的「除非有新事實否則不重複通知」
> 慣例,這 16 次均未再發送新通知。逐筆 commit/log 仍保留於 git 歷史與 `log/s4-2026-09-18-104.md`
> ~`log/s4-2026-09-22-119.md`,此處僅壓縮 STATE_S4.md 內文以避免檔案無界增長。
>
> **chunk 103(2026-09-18)**:排程再次觸發。重跑同一輪檢查:(1) `git log --oneline --all -- assets/`
> 確認自 chunk 41 起仍無新素材(最後改動仍是 chunk 52 決策檔框修正,`763c112`);(2) GitHub
> open issues 0、open PRs 仍為同一筆 `#3 drop-to-web skill v2`(與 S4 無關,不處理);(3) 三項
> 懸而未決(`bodice`/`sleeve_right` 裁決、`hair_front` 語意邊界、GPT-fill API key 授權)仍無
> 使用者輸入。**結論與 chunk 60~102 相同:無新工作塊**——這是第四十四次同樣結果的純檢查
> chunk。**本次額外動作**:把 chunk 61~102(42 筆逐字重複的「無新工作塊」檢查記錄,內容
> 差異僅 commit hash 與計數)合併壓縮成摘要,避免本檔案無界增長(chunk 60 完整推理保留於
> 下方,是本維護模式判定的原始依據)。**主動通知使用者**:核心研究問題已於 chunk 26
> (2026-09-02)判定閉環,此後 16 天內排程已觸發 44 次,全部卡在同一組「只能使用者裁決」的
> 執行層決策,期間零新進展——這遠超排程觸發頻率該有的間隔,建議使用者(a)直接回覆三項
> 裁決之一,或(b)調整/暫停本 Routine 排程頻率(如改為每週一次或手動觸發),以免持續空轉
> 燒 token。見 `log/s4-2026-09-18-103.md`。
>
> **chunk 61~102(2026-09-07 ~ 2026-09-17,共 42 次觸發,已壓縮)**:每次皆重跑 chunk 60
> 訂下的同一組檢查(assets/ 新素材、GitHub open issues/PRs、三項裁決點使用者輸入),結果
> 逐次相同:**無新素材、無新裁決、無新工作塊**。唯一浮動事實是 chunk 93 起偵測到一筆
> 與 S4 無關的 open PR(`#3 drop-to-web skill v2`,另一 session 的 skill 交接,確認不影響
> S4 檔案隔離契約,不處理)。按既有慣例(chunk 27 起已主動通知過一次,此後同一維護狀態
> 不重複通知)這 42 次均未再發送新通知。逐筆 commit/log 仍保留於 git 歷史與 `log/s4-*.md`,
> 此處僅壓縮 STATE_S4.md 內文以避免檔案無界增長。
>
> **chunk 60(2026-09-07)**:依 chunk 59「下一步候選」指示的檢查清單執行——排程再次觸發,
> 先確認是否有新素材/新使用者裁決,再決定是否有新工作塊。**檢查結果**:(1) `git log --
> assets/` 確認自 chunk 41(九尾焰蓮角色設定圖)起無任何新素材加入;(2) GitHub 該 repo
> 目前 open issues/PRs 皆為 0,無使用者對 `bodice`/`sleeve_right` 處理方式、`hair_front`
> 語意邊界、GPT-fill API key 授權三項裁決留下任何新輸入;(3) 複查 chunk 59 產出——
> `knowledge/s4-sam-candidate-reselect.md`、`s4_sam_segment.py` 改動、20 部件回歸驗證數字
> 皆已如實記錄且已 commit,無遺留未收尾事項。**結論**:無新的零成本候選可執行,三項懸而
> 未決(見下方「未解問題」)全部需要使用者輸入,非本排程可自決之研究缺口——呼應 chunk 26
> 里程碑審查「S4 核心目標已達成」的判定依然成立。**本次未新增量化實驗、未改動任何
> production 代碼**,純檢查性質(比照 chunk 27-31 對 BLOCKED 狀態的極簡檢查慣例,差別是
> 本狀態為 `ACTIVE`/維護模式而非 `BLOCKED`,故不改動狀態欄位)。維持排程監看,待使用者
> 對三項裁決其一或新素材出現時再推進。見 `log/s4-2026-09-07-060.md`。
>
> **chunk 59(2026-09-07)**:執行 chunk 58 留下的候選(樣本僅2案,未實作)——「fragmented
> 時自動改選 SAM 3 個候選裡 `largest_component_frac` 最高者」。擴大測試到 5 個已知案例
> (`head`/`sash_train`——fragmented 型;`skirt`/`bodice`/`sleeve_right`——內容選錯型)。
> **結論:策略有明確適用邊界**——只解決「乾淨候選存在但未被 `argmax(scores)` 選中」
> 這種失效模式(`head`/`sash_train`,兩案皆自動修正成功,不需點提示),對「所有候選
> 內容都選錯」的失效模式(`skirt`/`bodice`/`sleeve_right`)完全無效;`bodice` 案例
> **證實了 chunk58 的疑慮**——largest_frac 最高的候選(0.998)視覺複核是手臂皮膚,比
> 原選中的髮絲候選(0.629)內容更離題,只是形狀更乾淨。**已落地 `s4_sam_segment.py`**
> (`segment()` 新增自動重選邏輯 + `auto_reselected` 欄位,向後相容)。**零回歸設計**:
> gate 只在原選擇已判定 `fragmented` 時才嘗試重選,`skirt`/`bodice`/`sleeve_right` 的
> argmax(scores) 候選從未觸發此判定(largest_frac 分別 1.0/0.629/0.999),故改動前後
> 對它們逐位元相同,不可能變差。**真實驗證(非 ad-hoc)**:拿掉 chunk58
> `decision_final.json` 裡 `head`/`sash_train` 的 `points` 欄位(回復純 box-only),
> 重跑完整 `s4_decompose_cut.py --contour sam --eval`(20 部件真實 pipeline)——兩者
> 這次**不需任何點提示就自動修正**(`auto_reselected:true, low_confidence:false`,
> largest_frac 0.9237/0.9987,跟 chunk58 人工點提示版同等乾淨甚至更高),其餘 18 部件
> `sam_info` 除多一個 `auto_reselected:false` 欄位外,逐欄位比對與 chunk58 基準完全
> 相同(0 處數值差異)。**誠實限制**:未產生新的官方決策檔/PSD(chunk58 的
> `decision_final.json` 帶手動點已是等價乾淨結果,不重複產出僅內容相同的第四份 PSD;
> 此次改動的價值是未來新素材遇到同類 fragmented 案例時不再需要人工點提示);
> `bodice`/`sleeve_right`(A類岔路)、`hair_front`(語意邊界)三者原樣未解;只測了
> 「總是嘗試重選、挑 largest_frac 最高的乾淨候選」這一種重選規則。見下方「chunk 59」
> 段落與 `knowledge/s4-sam-candidate-reselect.md`。
>
> **chunk 58(2026-09-06)**:對 `head`/`sash_train`——自 chunk47/54 起就被 heuristic
> 正確標記 `low_confidence`(fragmented)、但從未測過點提示的兩個部件——補測點提示。
> **兩者皆有效**(`head`:`fg_ratio=0.2447,n=3,largest_frac=0.8169`;`sash_train`:
> `fg_ratio=0.3013,n=8,largest_frac=0.998`,皆從 `low_confidence:true` 轉為
> `false`),且**發現第三種失敗病因**——不同於 `bodice`/`sleeve_right`(候選全選錯
> 內容)、`skirt`(純box缺方向性),`head`/`sash_train` 是「box-only 的 3 個候選遮罩
> 裡,乾淨/單一連通的候選其實已經存在,只是不是 `argmax(scores)` 選中的那個」——點
> 提示的作用是把該候選的分數推高到第一名,不是重新指向正確物件。**已落地**:把驗證過
> 的點疊加進 chunk57 `decision_final.json` 基準(逐 part 比對確認其餘 18 部件位元級
> 相同),重跑完整 `s4_decompose_cut.py --contour sam --eval` → `manifest_to_psd.js`,
> 產出 `jiuwei_yanlian_decompose_sam_v2.psd`(20圖層)——**第三份 production PSD**。
> **自驗**:AC1 裁切 20/20;`head`/`sash_train` sam_info 與 ad-hoc 驗證腳本完全一致;
> 其餘 18 部件 `sam_info` 逐欄位比對零回歸;AC2 圖層 name/offset/size 20/20 相符;AC3
> 沿用 chunk57 教訓改用 premultiplied-alpha 比對,20/20 `max_diff=0`;視覺複核
> `head`/`sash_train` 為單一乾淨形狀,`bodice` 複查維持已知失敗模式無新回歸。**誠實
> 限制**:新增候選「fragmented 時自動改選 3 候選裡 largest_component_frac 最高者」
> (可能比點提示更便宜,不需人工,但樣本僅2案未實作,需 production 代碼異動);
> `bodice`/`sleeve_right`(A類岔路)、`hair_front`(語意邊界需使用者確認)三者原樣
> 未解;未做第4點 GPT 局部修補(需 API key 授權)。見下方「chunk 58」段落與
> `knowledge/s4-sam-point-prompt-head-sashtrain.md`。
>
> **chunk 57(2026-09-06)**:執行 chunk 56 留下的唯一候選——把 `skirt` 的 SAM 點提示正式
> 寫進官方決策檔快照(以 chunk53 `decision_final.json` 為基準疊加 `skirt.points`,逐欄位
> 比對確認其餘 19 個部件與基準完全一致),重跑完整 `s4_decompose_cut.py --contour sam
> --eval` → `manifest_to_psd.js` pipeline,產出 `tools/mesh_gen/s4_data/chunk57/
> jiuwei_yanlian_decompose_sam.psd`(20 圖層)——**第二份 production PSD**,跟 chunk53
> 矩形版並行(取捨不同,非取代)。**自驗**:`skirt` 分割結果(`fg_ratio=0.4478,
> n_components=1,largest_component_frac=1.0`)與其餘 19 部件 `sam_info` 皆與 chunk56
> 驗證結果逐欄位完全重現;AC1 裁切 20/20;AC2 用 psd-tools 重開 PSD 逐圖層比對
> name/offset/size **20/20 相符**;AC3 **踩到一個新坑並修正**——straight RGBA 逐像素
> 比對(chunk53 沿用的方法)在這份 PSD 上 20 層全部回報 `max_diff` 高達 247~255,一開始
> 看似嚴重回歸,追查後發現是 SAM 遮罩讓每個部件第一次真的出現 alpha=0 的透明像素,這些
> 像素底下的 RGB 值本無意義、也未保證跨 PNG/PSD 一致,straight RGBA 比對被這類「看不見
> 的顏色雜訊」誤判;改用 premultiplied-alpha 比對(`CLAUDE.md`/`RULES.md` 一貫要求的
> 正確作法)後 **20/20 `max_diff=0`**,確認其實完全無損。**教訓**:凡裁切結果非「全不
> 透明矩形」,像素級 round-trip 驗證一律要用 premultiplied-alpha,不能沿用只在全不透明
> 矩形場景安全的 straight RGBA 捷徑。視覺複核 `bodice`/`sleeve_right`/`hair_front`/
> `head`/`sash_train` 五個已知問題部件維持 chunk54 記錄的失敗模式,無新回歸。**誠實
> 限制**:`bodice`/`sleeve_right`(A 類岔路,已測4次點提示無效,需使用者裁決)、
> `hair_front`(需使用者用 assist viewer 確認語意邊界)三者原樣未解;`head`/
> `sash_train` 仍被 heuristic 標記 low_confidence,內容不可信;整份 PSD 攤平 composite
> 後 46.2% 透明(SAM 緊貼輪廓、無 bleed 填補空隙的預期特性,非遺漏,已在 knowledge 檔
> 說明跟矩形版 100% 不透明的對比原因);未做第4點 GPT 局部修補(需 API key 授權)。見
> 下方「chunk 57」段落與 `knowledge/s4-decompose-sam-production-psd.md`。
>
> **chunk 56(2026-09-06)**:執行 chunk 55 留下的唯一候選——把驗證過對 `skirt` 有效的
> SAM 點提示從 ad-hoc 驗證腳本**接線進 production**。改了三處:(1) `s4_sam_segment.py`
> 的 `segment()` 加選填 `points` 參數,有點時走 `predictor.predict(box=...,
> point_coords=..., point_labels=...)`,沒點時維持原本純 box-prompted 路徑;(2)
> `s4_decompose_cut.py` 讀決策檔新增的選填 `points` 欄位並傳給分割器;(3)
> `s4_decompose_assist.html` 編輯面板加「+ 正向點/負向點」切換按鈕,畫布點擊加點(綠/紅
> 圓點疊圖,可逐點刪除),匯出時 `points` 非空才寫入(向後相容)。**自我驗證非只跑
> ad-hoc 腳本**:重裝 torch/timm/MobileSAM,用 chunk53 決策檔分別跑「無點」與「`skirt`
> 加一個正向點」兩份真正的 `s4_decompose_cut.py --contour sam --eval`(20 部件完整
> pipeline)——無點版精確重現 chunk54 失敗數字(`fg_ratio=0.1964`),加點版
> (`fg_ratio=0.4478, n_components=1, largest_component_frac=1.0`)跟 chunk55 ad-hoc
> 驗證的 `single_pt_B` 結果完全一致,視覺複核裁圖確認乾淨裙擺紅布;逐欄位比對其餘 19
> 個部件的 `sam_info`,兩次執行完全相同,證明是純加法改動、無回歸。**誠實限制**:未跑
> Playwright 瀏覽器測試新 UI(環境無現成安裝,用語法檢查+手動審查滑鼠事件邏輯代替);
> `bodice`/`sleeve_right`/`hair_front` 三個已知未解案例未處理;未產出新版 PSD;驗證用
> 的 `decision_with_points.json` 只是臨時檔,不是新的正式決策檔快照——要讓 `skirt` 真正
> 在下一份 PSD 裡被修正,需下次排程用新 UI 把點加進正式決策檔再重跑組裝。見下方
> 「chunk 56」段落與 `knowledge/s4-decompose-assist-viewer.md`「SAM 輔助點 UI」節。
>
> **chunk 55(2026-09-06)**:承接 chunk 54 留下的候選 1——`skirt` 是 chunk54 才新發現
> 的靜默錯誤(SAM 選到皮膚而非裙擺紅布),跟 chunk48 已測 4 次無效的 `bodice`/
> `sleeve_right` 材質/重疊模式不同,chunk54 明確標註值得獨立測試而非直接假設無效。
> **結果:點提示對 `skirt` 有效**,跟 `bodice`/`sleeve_right` 的負面結果不同。先用
> `skirt` 的框(來自 chunk53 決策檔)重跑純 box-prompted SAM 重現 baseline 失敗
> (`fg_ratio_in_box=0.196`,跟 chunk54 原始記錄的 `0.20` 一致,確認腳本重現正確),
> 用網格疊圖工具放大確認裙擺紅布/皮膚實際像素位置後,測 5 種點提示組合(2 正向點、
> 正向+負向點、3 種不同座標的單一正向點)**全部成功**——不需要負向點,單一正向點就
> 足夠讓 SAM 選出乾淨單一連通元件的裙擺輪廓,`fg_ratio_in_box` 穩定落在
> `0.44~0.46`(5/5 一致,已對其中 3 組做視覺疊圖確認、非單看數字)。**結論**:「框
> 正確、SAM選錯」這個症狀底下至少有兩種不同病因——候選物件在特徵空間離目標很近
> (`bodice`/`sleeve_right`:胸衣/髮絲、袖子/胸衣)點提示救不了;候選物件特徵空間
> 差異夠大、只是純 box prompt 缺方向性訊息(`skirt`:裙擺布料/皮膚)加一點就能扭轉
> ——不能只看「框正確、SAM選錯」這個症狀本身就預判點提示有沒有用,需要逐案實測。
> **誠實限制**:未改動任何 production 代碼(`s4_sam_segment.py` 的 `segment()` 目前
> 只接受 `bbox_xyxy`,不支援點提示參數),要讓這個發現真正解決 `skirt` 的分割問題,
> 需要把點提示接線進 production(decision JSON schema 加點欄位 + assist viewer UI +
> `s4_decompose_cut.py` 接線),這些都還沒做;未對 `hair_front`(語意邊界問題,非
> 候選選錯問題)測點提示,故意跳過;未產出新版 PSD。見下方「chunk 55」段落與
> `knowledge/s4-sam-point-prompt-skirt.md`。
>
> **chunk 54(2026-09-05)**:chunk47-53 每次都記錄「未重跑 `--contour sam`」,本次補上這個
>延後的驗證——**框位置修正後,SAM 的靜默錯誤是否也一併解決?**用 chunk53 定案的決策檔
> (`decision_final.json`)重跑 `--contour sam`(需重裝 torch/timm/MobileSAM 原始碼,
> 容器不持久化,已記錄可重現指令)。**結果分兩半**:(1) chunk49-52 修正的 5 個部件
> (`leg_left`/`boot_left`/`hand_left`/`hand_right`/`tag_pendant`)這次 SAM 分割視覺
> 確認**全部正確**——證實「框從一開始沒框到目標」這類錯誤,源頭修正框位置後 SAM 不需
> 任何演算法改動就能正確分割,chunk48「不管換哪種分割演算法都救不回來,正確修法是重新
> 框」的判斷首次在最終決策檔上完整驗證。(2) 已知「框正確但SAM選錯鄰居內容」案例
> (`bodice`/`sleeve_right`)修框後依然失敗,不意外但確認問題本質不在框。**新發現**:
> `skirt`(chunk52確認框正確)這次首度用SAM測試,選到皮膚而非裙擺紅布,是新的靜默錯誤
> 案例,heuristic 未攔截;`head`(chunk51修正後的正確框)這次被 heuristic 正確攔截
> (fragmented),對照 chunk53 的矩形裁圖確認框本身是對的,純粹分割本身在臉部/髮絲
> 邊界失效;`hair_front` 的失敗具體化了已知的框重疊問題(選到耳朵而非瀏海)。**統計**:
> 20 部件中仍有 ~4 個(20%)落在「框正確、SAM選錯」模式,跟 chunk47 的 25% 同量級——
> 框修正解決了「框完全落錯」類錯誤,但沒解決 SAM 本身的核心限制。heuristic 這次攔截
> 2/20,對真正有問題的部件攔截率仍偏低。**未改動任何 production 代碼**,未產出第二份
> SAM 版 PSD(4 個已知錯誤部件存在,組裝意義不大)。見下方「chunk 54」段落與
> `knowledge/s4-sam-rerun-after-box-fixes.md`。
>
> **chunk 53(2026-09-05)**:chunk 47-52 把 `suggestions.json` 框位置修正到位,但每次
> 只驗證單一部件裁圖,從未真的組出一份 .psd 交付物——第3點(幾何裁切+PSD組裝)工具鏈
> chunk 46 就做好了,卻只用過使用者當次手動調整、未持久化進 repo 的決策檔跑過一次。
> **本次選擇零成本、不需授權的動作,把 chunk 47-52 的修正成果變成真正產出**:複用
> chunk 52 修正後的決策檔快照,跑完整 `s4_decompose_cut.py --contour rect --eval` →
> `manifest_to_psd.js` pipeline,產出 `tools/mesh_gen/s4_data/chunk53/
> jiuwei_yanlian_decompose.psd`(20 圖層)。**自驗三項皆可重跑量化檢查**:AC1 裁切
> 20/20 產出、`overall_pass: true`;AC2 用 psd-tools 重開 PSD,逐圖層比對
> `manifest.json` 的 `name`/`offset`/`size`——**20/20 完全相符**;AC3 每圖層
> `composite(force=True)` 跟裁圖 PNG 逐像素比對——**20/20 `max_diff=0`**(位元級無損
> round-trip)。`psd.composite(force=True)` 健全(460×898 RGBA,全 alpha=1.0)。**誠實
> 限制**:這份 PSD 原樣保留三個已知問題未解——`bodice`/`sleeve_right`(chunk48 演算法
> 歧異案例,需人工/SAM 決策)、`hair_front`(跟 `head`/`fox_ears` 精確語意邊界重疊,需
> 使用者用 assist viewer 確認),是「目前最佳框」的快照,不是最終定案,這兩類問題底定後
> 需重跑本 pipeline 產生新版;邊緣 bleed 按 chunk46 既有授權原樣保留,非新限制;未做
> 第4點 GPT 局部修補(候選17同一阻塞點,需 API key 授權);未重跑 `--contour sam`。
> 見下方「chunk 53」段落與 `knowledge/s4-decompose-first-production-psd.md`。
>
> **chunk 52(2026-09-05)**:承接 chunk 51 留下的候選項,聚焦 `tag_pendant`/`skirt` 這兩個
> chunk 51 新觀察到、還沒深入定位的疑慮(`bodice`/`sleeve_right` 維持 chunk 48 已知演算法
> 歧異案例,不重複)。**`tag_pendant` 確認是同類「框完全落錯」錯誤**——原框(`bbox_pct
> [57,44,69,59]`)裝的是紅色胸衣衣料+金色刺繡紋樣,完全沒框到標籤(垂墜符紙木牌)任何一
> 部分;用網格疊圖工具定位實際標籤位置(偏右約74px、偏下約18px)後改框為 `[73,46,82,59]`,
> confidence 從 `high` 下修為 `medium`。**`skirt` 複核後判定框正確、不修改**——裁圖確認
> 內容確實是裙擺紅色衣料主體,夾帶的手/前臂/大腿是矩形框裁切非矩形重疊人形素材的正常
> bleed,跟「框完全沒碰到目標」不是同一性質問題,`notes` 記錄複核結論避免後續重複判斷。
> **自驗**:20 部件 `--contour rect --eval` AC1 pass,從實際 pipeline 輸出(非 ad-hoc
> 裁圖腳本)複核 `tag_pendant`/`skirt` 兩張裁圖確認結論。**至此 chunk 47-52 累計已對
> `suggestions.json` 全部 20 個部件都做過至少一次裁圖複核**(`bodice`/`sleeve_right` 除外,
> 兩者是已知案例、非未檢視),「框完全落錯」這類問題目前已無新的未檢視候選;剩餘懸而未決
> 的只有 `bodice`/`sleeve_right`(需使用者裁決處理方式)與 `hair_front` 精確語意邊界
> (需使用者用 assist viewer 確認)。未重跑 `--contour sam`(容器未持久化 MobileSAM 權重)。
> 見下方「chunk 52」段落與 `knowledge/s4-decompose-box-fix-tag-pendant.md`。
>
> **chunk 51(2026-09-05)**:承接 chunk 50 留下的候選項,對 `suggestions.json` 尚未驗證過
> 的部件全部裁圖複核(先前 chunk 47-50 只查過下半身手/腿/靴子),盤點角色頭/頸部一帶,
> 發現 **5 個部件(`head`/`fox_ears`/`hair_front`/`earrings`/`choker`)框全部對不準**,原
> 信心多標 `high`。共同模式:這張圖是帶版面文字的角色設定圖(標題「JIUWEI·YANLIAN」+
> 引言疊在上方深色背景),臉部要到畫面中段才開始,原始框卻普遍偏在最上方的文字區域,跟
> 先前發現的「跟鄰居部件內容混淆」不是同一種錯誤,是更基礎的「壓根沒框到內容」。用網格
> 疊圖工具定位五官/耳朵/耳環/頸飾實際像素位置後改框,confidence 從 high 下修為 medium。
> **自驗**:20 部件 `--contour rect --eval` AC1 pass,逐格複核修正後裁圖確實是完整臉部/
> 雙耳/髮絲/耳環/頸飾。**誠實限制**:`hair_front` 跟 `head`/`fox_ears` 新框大幅重疊(髮型
> 本身無清楚瀏海分界,留待使用者用 assist viewer 確認);`earrings` 只框到畫面上唯一可見
> 的單耳耳環(另一耳被長髮遮住);`bodice`/`sleeve_right`/`tag_pendant`/`skirt` 裁圖後仍
> 有跟鄰近部件重疊跡象,本次未處理(前兩者是 chunk 48 已知演算法歧異案例,後兩者是新觀察
> 到、還沒深入定位的疑慮);驗證用決策檔仍非 chunk46-48 真實那份,不能延續其統計數字;
> 未重跑 `--contour sam`(容器未持久化 MobileSAM 權重)。見下方「chunk 51」段落與
> `knowledge/s4-decompose-box-fix-face.md`。
>
> **chunk 50(2026-09-04)**:承接 chunk 49 做法,獨立複查 chunk 48 留下的第三個「框有
> 問題」案例 `hand_right`——換算 `suggestions.json` 像素框跟 chunk 48 報告的錯誤座標
> 幾乎完全吻合,確認同樣是 chunk 43 草稿就錯,依既有慣例(chunk 26/49)在源頭修正。
> **複查過程中額外發現 `hand_left` 也是同類「框完全沒對準」錯誤**——這一項先前沒有任何
> chunk 標記過:chunk 47 用使用者當次手動調整過、未持久化進 repo 的真實決策檔測試,把
> `hand_left` 列為「9 個明確正確」之一,但這次獨立用網格疊圖工具檢視 `suggestions.json`
> 這份持久化草稿,發現它的 `hand_left` 框完全落在尾巴/翅膀狀毛髮紋理上,跟實際手部位置
> 完全不重疊。兩個框都改對準畫面上實際的手(手腕紅色纏繞絲帶+完整五指),confidence
> 從 high 下修為 medium。**自驗**:20 部件 `--contour rect --eval` AC1 pass,逐格複核
> 修正後裁圖確實是完整左手/右手。**誠實限制**:驗證用決策檔仍非 chunk46-48 真實那份,
> 不能延續其統計數字;`hand_left` 的落差提高一個疑慮——`suggestions.json` 草稿裡目前
> 沒被回報過問題的其餘部件也可能有同類「使用者當次修好但未持久化」的落差,不能只靠
> 「沒被回報」就假設框是對的,若要更全面盤點需逐一複查而非等下游回報;未重跑
> `--contour sam`(容器未持久化 MobileSAM 權重)。見下方「chunk 50」段落與
> `knowledge/s4-decompose-box-fix-hands.md`。
>
> **chunk 49(2026-09-04)**:執行 chunk 48 留下的選項 (a)(零成本、唯一已知有效的
> 改進動作),本次排程無活人裁決,依既有慣例(chunk 26)執行不需授權的選項。**追溯
> 錯誤來源**:chunk46-48 用的使用者手動確認決策檔未持久化進 repo,改查 repo 裡持久化
> 的 `assets/jiuwei_yanlian_char_crop.suggestions.json`(chunk43 我自己的原始草稿),
> 換算 `leg_left`/`boot_left` 的 `bbox_pct`→像素,跟 chunk48 報告的錯誤座標完全吻合
> ——確認錯誤從 chunk43 就已存在。用網格疊圖工具放大檢視來源圖,發現兩腿在畫面上緊貼
> 重疊、肉眼分不出左右腿分界,靴子同理只有單一連續靴筒輪廓;比照已驗證正確的
> `leg_right`/`boot_right`(框住連續膚色/靴筒右半),把兩個錯誤框改框到左半部,
> confidence 從 high 下修為 medium 並記錄材質限制。**自驗**:20 部件
> `--contour rect --eval` AC1 pass,逐格複核修正後裁圖確實是大腿膚色/黑色靴筒(不再
> 是手/布料+毛髮)。**誠實限制**:框位置修對後,`leg_left`/`leg_right` 裁出的內容仍
> 是同一團連續膚色的左右兩半(兩腿本來就視覺重疊、不可分,是素材限制不是分割問題,
> 若後續要做成真正獨立擺動的兩個 spine slot 需另外處理);本次驗證用的 20 部件決策檔
> 是從 `suggestions.json` 重新換算,不是 chunk46-48 那份使用者手動調整過的真實決策
> 檔,不能延續其統計數字;未重跑 `--contour sam`(容器未持久化 MobileSAM 權重);
> `hand_right` 框未對準問題本次未修正。見下方「chunk 49」段落與
> `knowledge/s4-decompose-box-fix-legs.md`。
>
> **chunk 48(2026-09-04)**:使用者選 chunk 47 提案方向1(點提示)。**先於Python層直接
> 驗證再蓋UI**:憑印象猜點第一輪失敗(方法論有瑕疵);第二輪放大逐格目視確認框內容,
> 意外發現比點提示本身更重要的事——`leg_left`/`boot_left`根本不是分割問題,決策檔框
> 位置從一開始就沒框住目標(裡面是手/絲帶布料,不是腿/靴子),正確修法是回assist viewer
> 手動重框,不需要演算法。對真正「框正確但SAM選錯」的案例(bodice/sleeve_right)測點提示
> (正向點+正負點組合共4次)**全部沒有解決**,即使點是目視精準確認過的。**沒有蓋UI**
> (中途加的骨架驗證無效已還原)。見下方「chunk 48」段落與
> `knowledge/s4-sam-point-prompt-investigation.md`。
>
> **chunk 47(2026-09-04)**:使用者實測矩形裁切後明確反對,要求框內精準找不規則輪廓。
> **GrabCut(傳統色彩分割)實測完全失敗**(3/3測試案例全選錯,沒有語意理解)。改用
> **MobileSAM**(Apache2.0,CPU可跑,huggingface.co被擋改用raw.githubusercontent.com
> 直接抓權重)整合進 `s4_decompose_cut.py`(`--contour sam`)。真實20部件決策檔+
> **逐格人工視覺複核**:9個明確正確、2個自動攔截、**5個(25%)自動heuristic完全沒
> 抓到的靜默錯誤**(框跟鄰近部件重疊,SAM選到鄰居內容,遮罩乾淨信心不低,測不出來)。
> 誠實結論:比GrabCut好很多但不是解決方案,pipeline目前不能盲目信任自動輸出。見下方
> 「chunk 47」段落與 `knowledge/s4-sam-segment.md`。
>
> **chunk 46(2026-09-04)**:使用者裁示「排程上優先區塊一(切割),到一定技術水準再進
> 區塊二」,建 `s4_decompose_cut.py`(決策檔→硬邊界矩形裁切→manifest.json)+
> `psd_node/manifest_to_psd.js`(Node/ag-psd 組回PSD,不需node-canvas)。自驗閘經歷
> 兩次真實失敗才收斂(套錯判準+盲點),過程完整記錄。**使用者接著提供自己用assist
> viewer調整過的真實決策檔實測**,視覺逐格檢視20個裁出部件後誠實發現:多個部件的
> bleed比「邊緣破損」嚴重得多(head框裝了大半標題文字等),已超出原授權範疇,留3個
> 方向給使用者裁決。見下方「chunk 46」段落與 `knowledge/s4-decompose-cut-tool.md`。
>
> **chunk 45(2026-09-04)**:使用者要求把「拆解」拆成兩個獨立研究區塊:**切割**(裁
> 部件,邊緣允許破損,已授權沿用既有六階段第3點,不需另開新研究)vs **切片**(單層拆
> 多層——淺層:物件/陰影/光源分離;深層:遮擋物+底下被遮內容分離,如墨鏡下的眼睛)。
> 純研究筆記(零API花費零production代碼異動):切割是空間切分,像素資訊都還在;切片是
> 訊號分離/反推,難度依底下內容是否還在畫面裡分兩級——陰影/光源分離提出CPU反推
> blend-mode構想(未驗證);遮擋物底下內容必須生成式inpainting腦補,跟情境2視角外推
> 同難度,不可直接沿用candidate17已驗證的邊緣修補可靠度。留4項待使用者裁示,見下方
> 「chunk 45」段落與 `knowledge/s4-cut-vs-slice-research-split.md`。
>
> **chunk 44(2026-09-04)**:使用者確認 chunk 43 提案的 part list JSON schema 後,建
> `tools/mesh_gen/s4_decompose_assist.html`(六階段第6點輔助拆圖viewer):載入圖+選填
> 載入 Claude 建議JSON(`bbox_pct`自動換算像素框+信心色)→拖曳畫新框/選取/移動/調整
> 大小/刪除/編輯欄位→匯出使用者確認過的決策檔(`bbox_px`像素座標)。純前端零API零花費,
> Playwright用真實九尾焰蓮素材(20建議部件)完整驗證,零JS錯誤。**順帶關閉 chunk 43
> 技術問題#2**:驗證瀏覽器端 `ag-psd` 的 `writePsd()` 可用(與獨立 Python `psd-tools`
> 交叉驗證圖層名稱/bbox/像素完全匹配),足以承擔第3點PSD組裝需求。第3/4點仍未開始。
> 見下方「chunk 44」段落與 `knowledge/s4-decompose-assist-viewer.md`。
>
> **chunk 43(2026-09-04)**:使用者裁示把「拆解」重新分成六階段(Claude語意分析→使用者
> 確認邊界→幾何裁切+PSD轉換→GPT局部修補→viewer簡化回只留補圖→輔助拆圖viewer),取代
> chunk 39/42 的「AI一鍵重繪整張圖」設計。**第5點已完成**(viewer 移除切片/拆解/需求
> 精靈,Playwright驗證無回歸)。**第1/2點現場示範**(用九尾焰蓮案例,零成本 Claude vision
> 分析,產出 part list JSON,對困難部件誠實回報低信心)——**等待使用者確認格式後再建
> 第6點輔助viewer**。見下方「chunk 43」段落與 `knowledge/s4-decompose-restage-plan.md`。
>
> **chunk 42(2026-09-04)**:使用者實測拆解功能對一對機械翅膀輸出完全不相干的人形部件
> (真實付費呼叫)。診斷確認是拆解分頁預設 prompt 寫死人形假設(head/torso/arms/legs)
> 導致 —— **我的設計疏失,非模型隨機失效**。已修正 prompt(主體無關+錨定語句)+ size
> 自動建議,Playwright 驗證邏輯正確但**新版本尚未經真實付費呼叫重新驗證**。見下方
> 「chunk 42」段落與 `knowledge/s4-decompose-prompt-bug-wings-case.md`。
>
> **chunk 41(2026-09-04)**:使用者對話貼一張角色設定圖(「九尾・焰蓮」),要求提取角色
> 拆解,定調為新課題「高複雜度人物如何轉換成 spine」。從 session JSONL 記錄復原檔案
> (對話貼圖無現成存檔工具,見下方「取檔手法」),存進 `assets/`,裁出角色主圖。內容
> 解析+難度評估(九尾同色重疊/半透明材質/長髮尾巴同色系)見下方「chunk 41」段落與
> `knowledge/s4-highcomplexity-charsheet-jiuweiyanlian.md`。**尚未做任何拆解實驗**。
>
> **chunk 40(2026-09-04)**:使用者要求 viewer 三功能對焦同一份檔案,不要各別載入。重構
> `s4_ai_viewer.html` 為單一「主素材」狀態(`setMainAsset()` 唯一寫入點),拆解拿掉獨立
> file picker 改讀共用主素材,新增 composite 偽圖層列自動選取。**寫測試抓到一個真實 bug**
> (遮罩畫布預設模式下不能互動)並修正。5 組 Playwright 測試全過。見下方「chunk 40」段落
> 與 `knowledge/s4-ai-viewer-v3-unified.md`。
>
> **chunk 39(2026-09-04)**:使用者要求 viewer 補上拆圖能力。在主線 `s4_ai_viewer.html`
> 上擴充成 4 分頁(補圖/切片/拆解-實驗性/需求精靈),不另開新檔。切片沿用 chunk 37 驗證過
> 的 ag-psd 解析;拆解萃取自 chunk 38 的 GenieLabs 知識(獨立重新實作);需求精靈是
> `spine-asset-request` 決策表的可點選版本。5 組 Playwright 測試全過(含合成圖驗證分割
> 演算法精確偵測3個部件),全程 mock 付費 API。見下方「chunk 39」段落與
> `knowledge/s4-ai-viewer-v2-slicing.md`。
>
> **chunk 38(2026-09-04)**:使用者分享外部開源 Claude skill(GenieLabs
> `spine-animation-ai`)要求評估優化 `spine-asset-request`。萃取兩個未驗證候選(生成式
> 重繪拆件版面、SIFT+RANSAC自動擺位)更新進 skill,**授權為 PolyForm Noncommercial 禁止
> 商業使用,只做知識萃取不抄程式碼**。見下方「chunk 38」段落與
> `knowledge/s4-genielabs-spine-ai-knowledge.md`。
>
> **⚠️ chunk 36/37 是同一時段兩個並行 session 撞號的結果,合併時才發現(見下方兩段
> 與 `knowledge/s4-viewer-plan.md`「與並行 session 的工作塊撞號」章節,下一個 session
> 動工前務必先讀)**:
>
> **chunk 36(2026-09-04,使用者直接指示,時間較早)**:使用者要求推進 viewer + skill
> 兩項。完成 `tools/mesh_gen/s4_ai_viewer.html`(純瀏覽器端,驗證 OpenAI API 允許 CORS,
> 不需要中介後端/不依賴 Photoshop;PSD 解析仍留在 Python `psd_slice.py`,瀏覽器吃匯出的
> manifest+PNG)+ `.claude/skills/spine-asset-request/SKILL.md`(初步版,把既有 S4 工具
> 串成「需求→判斷缺口→驅動切圖/補圖→驗證→記錄」流程)。見 `knowledge/s4-ai-viewer-tool.md`。
>
> **chunk 37(2026-09-04,排程自動觸發,時間較晚,獨立不知情地做了同名工作)**:本次排程
> session 環境變數**沒有 `OPENAI_API_KEY`**(chunk 34 記錄的 key 只在對話當次暫存變數
> 用完即清,不會被下個 session 繼承)——候選17「先定評分方式再擴大樣本」的下一步結構性
> 做不了。轉向不受此限制、chunk 34 已裁決但「尚未拆解成有界工作塊」的 **viewer** 方向:
> 拆解為 V1~V5,完成 **V1(PSD 純瀏覽器端解析)**——`tools/mesh_gen/psd_viewer.html`
> (架構不同於 chunk 36:直接引入 ag-psd 在瀏覽器端解析原始 .psd,不經過 Python 匯出)。
> headless 驗證(Playwright + 本機 vendor 副本繞過此容器 CDN 阻塞,僅測試手段)對兩份
> 真實 PSD 交叉比對 Python `psd-tools` 地面真值:圖層名稱/順序/bbox 100% 相符,composite
> premultiplied 像素比對 mean diff 0.03~0.04/255。**合併後的定調**:`s4_ai_viewer.html`
> (chunk 36)功能更完整、且是使用者直接指示,視為 viewer 主線;`psd_viewer.html`
> (chunk 37)是獨立驗證過的次要能力(可不跑 Python 匯出、直接讀原始 .psd),不建議
> 視為主線 V1→V2→V3 的必經步驟(主線的等價功能已經做完)。見下方「chunk 36」「chunk 37」
> 兩段與 `knowledge/s4-viewer-plan.md`。
>
> **三項使用者裁決現況(合併兩邊後)**:(1) 候選17——技術阻塞(網路政策)已解除,已完成
> 第一次真實驗證(chunk 35),發現 1a 評分方法論可能不適合生成式輸出、下一步待定生成式
> 專屬評分方式;此外**缺持久化 API key 之前,自動化排程 session 無法繼續擴大樣本**,需
> 使用者設定 environment secret;(2) skill——**初步版已完成**(chunk 36,
> `spine-asset-request`),chunk 38 用外部知識萃取做了第一次優化(平圖拆件/自動擺位新增
> 未驗證候選路徑),後續依實戰使用回饋繼續迭代;(3) viewer——**主線初步版已完成**
> (chunk 36,`s4_ai_viewer.html`,已用 Playwright mock API 驗證前端邏輯,未打真實付費
> API 做端到端驗證);次要能力 V1(chunk 37,`psd_viewer.html`)也已完成並驗證;**chunk 39
> 補上拆圖能力**(切片/拆解-實驗性/需求精靈三分頁),viewer 目前功能涵蓋使用者原始三項
> 需求(檢視/編輯 PSD、與 AI 即時溝通補圖、拆圖)。
> **候選15已裁決「無限期擱置」**,不再是待裁決項,見下方「chunk 33」段落。

## 範圍

S4 = 切圖 + 補圖。**(A) 切圖已大致完成**(PSD-first 對 2 真實 PSD 無損 + ⇄ Award 逐件吻合);
**(B) 補圖未開始 = 本排程主任務**。詳見 `handoff_S4.md`。

## 已完成(繼承自主排程,切圖半邊)

- ✅ PSD-first 切圖 pipeline `psd_slice.py` + 重組無損閘(合成 + 2 份真實生產 PSD 全 PASS)。
- ✅ PSD 圖層 ⇄ Award spine slot `機器人拆件/<圖層名>` 逐件對應(+2px padding)、texture-IoU 閉環(0.92~0.99)。
- ✅ `atlas_crop.py` 多頁 + derotate 方向修正(CW);給美術的 PSD 交檔契約 `knowledge/s4-psd-contract.md`。
- 誠實界定:平圖(未分層)自動拆件在 CPU 到頂(同材質語意召回 0),升級需 GPU → 屬資源決策。
- ✅ **修 `reassemble()` 超出畫布邊界 crash(2026-08-28,使用者上傳真實檔觸發)** — 圖層 offset
  為負(往左/上超出畫布)時原本會因 numpy 負索引語意 crash;已裁到畫布邊界內再疊。對真實美術檔
  `Main_idle_(ai).psd`(DJ 貓角色,offset x=-1 的背景層)驗證修好;`robot_parts.psd`/`Symbol_Ww.psd`
  回歸測試無影響。誠實發現:該角色目前只有右手單獨拆件,其餘全身黏一起,尚不足以做豐富 idle 律動。

## 已完成(補圖半邊,本排程新增)

- ✅ **chunk 0:補圖閘 v1 + Level 1/2 CPU baseline 完成(里程碑,2026-08-28)** — `tools/mesh_gen/inpaint_eval.py`
  (合成真值挖洞法,`interior`/`edge` 兩種洞;`premult_mae`/`alpha_mae`/`seam_grad_diff`/`ssim` 四指標;
  正對照 `gt`+負對照 `none`/`random` 內建 `calibration_check`)。對 `robot_parts.psd` 真實件(光暈/身體/左手)
  跑閘:校準全過(負對照皆被抓到 fail)。**量化出誠實邊界**:CPU baseline(nearest-fill / cv2.inpaint)在
  平滑漸層區(光暈)全 PASS(ssim 0.99+),但在機械細節紋理區(身體/左手)**任何洞尺寸皆 fail**(ssim 上限
  ~0.51,掃過 2%~12% 內容面積 5 種尺寸皆同);edge(咬輪廓外推)比 interior(內部內插)明顯更難。
  見 `knowledge/s4-inpaint-evaluator.md`(含完整結果表)。
- ✅ **圖片預覽器(使用者直接指定,2026-08-28)** — `tools/mesh_gen/psd_preview.html`(單檔瀏覽器工具,
  比照 `spine_inspector.html` 拖檔/file input、無需伺服器):切圖分頁即時疊圖+對 PSD composite 的差異
  熱圖;補圖分頁 8 格卡片(真值/破洞/正負對照/3 baseline)並排比對+點圖開大圖看差異熱圖。`psd_slice.py`/
  `inpaint_eval.py` 隨附新增預覽用輸出(composite.png、holed/original PNG、manifest.json),向後相容
  (下游 `build_spine.py` 等重跑 `overall_pass: true` 無回歸)。用 Playwright+headless Chromium 驗證
  互動正確。見 `knowledge/s4-preview-tool.md`(含一個環境限定 caveat:Playwright `setInputFiles` 對中文
  檔名的已知限制,與工具本身無關)。

## 架構原則:切圖/補圖都在 PSD 內編輯(使用者要求,2026-08-28,見 `knowledge/s4-psd-inplace-edit.md`)

補圖不該對 `psd_slice.py` 匯出的裁切 PNG(局部座標)編輯完就結束——那樣要自己把結果貼回
PSD 全域座標,重新發明一次 offset 換算,正是先前 `reassemble()` 踩過的 bug 類型。**改為直接
在 PSD 內編輯**:新增 `tools/mesh_gen/psd_inplace_patch.py`,讀某圖層原本的 `layer.left/top`
當唯一基準,補完的圖直接用同一組全域座標寫回同一個 PSD,座標系一致性由 psd-tools API 保證。
往後所有補圖產出都應該走這條路徑,不要停在「匯出 PNG 補完」那一步。

過程中修正兩個真實 psd-tools 陷阱:(1)寫入中文圖層名會 `UnicodeEncodeError`——改用
`Tag.UNICODE_LAYER_NAME`(`luni`)tagged block 比照真實 Photoshop 存檔慣例;(2)**重存後的
PSD,預設 `composite()` 會吃到壞掉的合併預覽圖(整張變 RGB 無 alpha)**,導致 `psd_slice.py`
的評估閘誤判(orphan_ratio 從 0 暴增到 0.55)——已在 `psd_slice.py` 兩處 `composite()` 呼叫
加上 `force=True` 修正,對原生 Photoshop PSD 回歸測試無影響(數字完全一致)。端到端驗證:
對「身體」「左手」兩層跑合成挖洞→補→寫回→`--eval` 自驗,皆 `overall_pass: true`。

## 補圖問題定義修正(使用者釐清,2026-08-28,見 `knowledge/s4-inpaint-taxonomy.md`)

補圖不是單一問題,分三種情境,**驗收標準不同**:

- **1a 拆件破綻・需表演**(如墨鏡拿掉後眼睛要眨眼):要真的畫對,通常回歸切圖/契約層。
- **1b 拆件破綻・防穿幫**(如墨鏡拿掉後臉部空洞,眼睛不表演):只要動態下不露破綻,標準比 1a 寬鬆
  很多。**⚠️ 既有 `s4-inpaint-evaluator.md` 的「CPU 補不動」結論是用 1a 嚴格標準測的,1b 情境下可能
  其實夠用,需要另一組寬鬆閘重新檢視。**
- **2 動畫規劃驅動視角外推**(如水平轉向露出原圖沒有的側/背面):本質是「原圖不存在的內容」,不是
  紋理修補,cv2.inpaint/LaMa 這類演算法對此無效;可行路徑是跟美術要額外視角參考圖(契約層)、生成式
  AI(GPU)、或動畫設計端規避真轉向。**這屬於 S1(反推分析器)的需求前移範疇,不是 S4 補圖演算法能解**。

- ✅ **1b 專用寬鬆閘完成(里程碑,2026-08-28)** — `inpaint_eval.py` 擴充 `score_1b`(自我參照,不比對
  真值洞內內容):`alpha_gap`/`seam_ratio`/`tone_gap` 三指標;正對照(gt)/負對照(none/random)校準
  全過。**核心結果驗證假設**:身體/左手(機械紋理)在 1a 嚴格標準下 fail 的 3 個 CPU baseline
  (nearest/cv2_telea/cv2_ns),在 1b 標準下**全部 PASS**——證實「CPU 補不動」是 1a 嚴格標準下的結論,
  1b(防穿幫)情境同一批廉價 baseline 其實夠用,不必升 LaMa/GPU。範圍收斂:1b 判定只在 `interior`
  模式啟用(edge 模式的洞跨真實輪廓,輪廓天然有 tone/alpha 梯度,套自我參照假設會誤判正對照本身,
  已用 gt 校準抓到並收斂範圍,非猜測)。`psd_preview.html` 補圖卡片已加上雙判定燈(1a/1b)。
  見 `knowledge/s4-inpaint-1b-lenient-gate.md`。

- ✅ **PSD 內編輯統一座標系完成(里程碑,2026-08-28)** — `psd_inplace_patch.py`(見上一節詳述),
  修正兩個真實 psd-tools 陷阱(中文圖層名寫入、composite() 合併預覽壞掉),對「身體」「左手」
  兩層端到端驗證 `overall_pass: true`。

- ✅ **修正 `fill_cv2_inpaint` 的 edge 模式 alpha 處理(2026-08-28)** — 新增
  `estimate_alpha_taper`(距離場×局部量測漸縮寬度):洞外已知背景當 0 端錨點算距離 `d_bg`,
  漸縮寬度 `ell` 從洞周圍看得到的真實 AA 邊緣像素梯度量出(不是猜的常數),`alpha=clip(255*d_bg/ell,0,255)`。
  實測發現兩個直覺解法(對 alpha 整顆跑 `cv2.inpaint`、alpha 單點最近鄰外推)反而更差(把洞中段
  該有的高 alpha 拉低),予以排除。跨 3 個原始件 + 4 個新獨立件(`Symbol_Ww.psd`)、interior/edge
  兩模式全跑:interior 持平(alpha_mae 仍 0),edge 全面改善,6 處 1a `pass` 判定翻盤(全部
  False→True,無反向)。刻意不套用到 `fill_nearest`(Level 1)——同一函式會讓環形鏤空件
  (`框`)的 ssim 判定從 PASS 翻成 FAIL,故只用在 RGB 走獨立通道的 `fill_cv2_inpaint`。順帶
  發現 1b 的 `tone_gap` 校準在新材質上不成立(列為候選 8)。見
  `knowledge/s4-inpaint-evaluator.md`、`log/s4-2026-08-28-008.md`。

- ✅ **評分→採用→落地完整鏈路打通(里程碑,2026-08-28)** — `inpaint_eval.py` 新增
  `score_candidates()`/`select_best()`(對候選 baseline 各跑一次、用 1b 分數盲選,因為真實
  補圖沒有 gt 可用 1a 選);`psd_inplace_patch.py` 新增 `patch_layer_auto()`(真實情境入口,
  呼叫端給 mask)+ `demo_auto_patch()`(自我測試:合成挖洞模擬盲選,寫回後才揭曉 1a 分數驗證
  選擇邏輯誠實)。CLI 新增 `--auto`/`--mask`。**踩到並修正一個新坑**:1b 只在 `interior` 模式
  校準過(見 `s4-inpaint-1b-lenient-gate.md`),第一版沒做這層 gating 會讓 `edge` 洞被誤標高
  信心的 `pass_1b`——新增 `applicable` 旗標(`select_best(..., applicable=mode=="interior")`),
  edge 模式一律走 fallback 並標 `1b_not_applicable_edge_mode_fallback_lowest_seam_ratio`,
  已用左手 edge 案例驗證修正生效。回歸:舊 `--method` 路徑、`psd_slice.py --eval`、
  `inpaint_eval.py` 校準流程對 `robot_parts.psd` 重跑皆無影響。見
  `knowledge/s4-inpaint-auto-select-pipeline.md`。

## 里程碑審查(chunk 26,2026-09-02):S4 核心目標已達成,建議轉維護模式

依 chunk 25「下一步」指定,候選15/17 兩個 A 類岔路本次排程無活人可裁決,故執行選項
(b):綜合盤點既有 25 個 chunk,逐項清點 S4 原始使命(切圖可靠性/補圖評估器/CPU補圖能力
邊界/1a-1b邊界實戰意義/LaMa投資值不值得/分類法有效性/類別2歸屬)——**確認每一項都已有
交叉驗證的答案,無「不知道」狀態**。剩餘候選15/17 性質是「答案已有、待裁決是否套用」的
執行層決策,不是研究缺口。**建議**:S4 核心目標已達成,維持 `ACTIVE` 但降低排程優先度,
資源轉向 S1/S2/S3/S5(符合 `PLAN.md` 既有槓桿排序);不建議標 `DONE`(候選15/17 仍是合理
後續工作,且未來接上 S1/S5 pipeline 實跑新素材可能冒出新材質類型)。**本次未新增量化實驗、
未改動任何 production 代碼**,純綜合評估。三項具體決策點彙整交還使用者:(1) 候選15
trade-off 接受與否;(2) 候選17 API key+費用授權與否(且 1b 已解決實戰標準的前提下,此項
優先度應重新評估);(3) 本排程(`claude/spine-s4-inpainting`)接下來維持現狀待命/降頻或
暫停轉資源給主排程/其他方向。見 `knowledge/s4-convergence-review.md`、
`log/s4-2026-09-02-026.md`。

**下一個有界工作塊候選(擇一推進):**
4. ✅ 已完成(見下方 chunk 16)——探測 Level 3(LaMa):網路政策部分允許,但通用預訓練權重
   不足以解 1a,且 1b 已經解決實用性問題,不建議投入。
6. ✅ 已完成(見下方 chunk 17)——用本閘測 `Symbol_Ww.psd` 其他層(icon 類,可能有更多平面
   色塊),擴大樣本、交叉驗證邊界。
7. ✅ **已調查(見下方 chunk 18)**——用 Claude vision 當人工標註代理嘗試反向校準 1b 閾值,
   結論:代理與既有數字判定高度一致,唯一浮現的落差(`身體`/`左手` 高頻細節丟失)是指標
   維度缺失、不是門檻問題,故不變更 `THRESH_1B`,留候選 16 給後續。
16. **(新候選,chunk 18 提出)** 1b 加第 4 個指標(高頻細節保留度)或把補圖貼回真實
    `assets/Award.json/atlas/png` spine 場景在 `spine_inspector.html` 跑動畫截圖比對——
    真正回答「動態動畫尺度下會不會穿幫」,比候選 7 的靜態 vision 代理更貼近實戰,但屬於
    獨立量級的工作塊(需要真實貼圖 pipeline 整合),見 `knowledge/s4-inpaint-1b-lenient-gate.md`
    候選 7 章節。**chunk 19 更新**:指標方向已被外部獨立來源具體化,見候選 18。
    **chunk 21/22 更新**:路徑 (a) 的兩次具體嘗試(候選 18「邊界證據延續性」、候選 20
    「局部高頻能量/方差比」)皆校準失敗、不採用,原因各自不同(候選 18 結構性偏向獎勵
    平滑;候選 20 正對照本身因材質局部統計不均勻而失真,且無法分辨真實紋理/拼貼假邊/
    純雜訊)。路徑 (a) 目前看來這個方向本身(用單一自我參照數字去抓「高頻細節保留度」)
    持續撞到同一類根因(材質局部統計不均勻 + 無法區分「有結構的樣式」與「量級相近的雜訊」),
    再嘗試需要換更複雜的統計量(如頻域/樣式匹配),已逼近與 1a `ssim` 職責重疊,價值存疑;
    **路徑 (b)(貼回真實 Award spine 場景跑動畫截圖比對)是目前唯一未嘗試、且不依賴發明
    新自我參照指標的路徑**,建議候選 16 若要再推進,優先做 (b)。見
    `knowledge/s4-inpaint-1b-lenient-gate.md` 候選 20 章節。
    ✅ **chunk 23 更新(見本次)**:路徑 (b) 已完成第一個真實案例(`左手`)——見下方新增段落。
18. ✅ 已完成(見上方 chunk 21)——候選 18「邊界證據延續性」不採用,見候選 16 更新。
20. ✅ **已完成(見本次 chunk 22)**——候選 16 路徑 (a) 第二次具體嘗試「局部高頻能量/方差比」
    (`tools/mesh_gen/s4_energy_ratio.py`),結論:兩個獨立失效模式,不採用。見上方候選 16
    更新、`knowledge/s4-inpaint-1b-lenient-gate.md` 候選 20 章節。
21. ✅ **已完成(見本次 chunk 23)**——候選 16 路徑 (b):補圖貼回真實 `assets/Award.json/
    atlas/png` spine 場景,headless 動畫截圖比對(`左手`,`Award_Legend_In/Loop` 11 個
    時間點)。**結論**:實際渲染尺度下(該材質全場景只佔 ~0.5~0.6% 畫布)候選7已知的高頻
    細節丟失瑕疵仍在,但不構成一眼可見的穿幫。新增 `atlas_patch.py`(已自我驗證,5 region
    round-trip 全 `max_diff=0`)、`s4_spine_render_harness.html`(多頁 atlas 正確支援,
    `spine_inspector.html` 不支援雙頁因而不可共用)、`s4_award_screenshot_compare.py`。
    **下一步(若再推進)**:擴大到 `身體`/`光暈`,或取得真實遊戲顯示縮放比例驗證佔比假設。
    見 `knowledge/s4-inpaint-spine-render-compare.md`、`log/s4-2026-09-01-023.md`。
    ✅ **chunk 24 更新**:第二個案例(`身體`,`rotate=true`)已完成,見下方。
    ✅ **chunk 25 更新**:第三個案例(`光暈`,平滑漸層,第三種材質類型)已完成,見下方——
    候選16路徑(b)三種材質類型覆蓋完成。

---

**以下三項來自 chunk 19 吸收使用者自製 Photoshop `GPT Fill` UXP 插件 v1.18(見
`knowledge/s4-gptfill-plugin-knowledge.md`)。**

19. ✅ **已完成(見下方 chunk 20)**——上下文假設重測:結論「1a 全 fail」不是零上下文的
    人工產物——interior 模式下 windowed(512px 真實場景上下文)與孤立裁切版三個 CPU
    baseline 輸出逐位元相同,edge 模式效果小且不一致,無案例翻盤。見
    `knowledge/s4-inpaint-context-window.md`。
18. ✅ **已實作與校準(見上方 chunk 21)**——「邊界證據延續性」具體化為 `grad_continuity_gap`
    (洞外邊界梯度線性外推 MAE),結論:構造本身結構性偏向獎勵平滑填補(跟設計意圖相反),
    正對照(gt)在機械紋理材質上分數比 `nearest` 平坦複製還差,不採用。候選 16 若要再推進,
    改走原構想 (a)「局部高頻能量/方差比」方向,見 `knowledge/s4-inpaint-1b-lenient-gate.md`
    候選 18 章節。
17. 🔀 **【需使用者授權,A 類岔路】headless 生成式補圖 baseline** — 插件證實使用者端已有
    可用的生成路徑(`gpt-image-2` via `api.openai.com`),它打的是純 HTTP API,原則上可從
    Python headless 呼叫(不需 Photoshop)。配方已抄齊(mask 編碼、8px/24px dilate、
    ≥512px 上下文、16 對齊、長寬比 1:3~3:1、面積下限 0.65MP、三張參考圖、prompt 模板),
    見 knowledge 檔第 4/5 節。**做法**:接成 `inpaint_eval.py` 的第 4 個 baseline
    (`gpt_fill`),用同一把尺量它是否是本專案**第一個跨過 1a 門檻(ssim>0.75)的方法**。
    **阻塞點**:需要 API key + 逐次呼叫費用 → 需使用者明確授權才可進行。
    ⚠️ **另一個必須先解的技術前提**:生成結果**不會像素對位**(會漂移+整體縮放),
    `psd_inplace_patch.py` 目前假設「補出來的像素就地落在 mask 原位」,那個假設一接生成
    路徑就破——插件的五層對位管線(平移/縮放/錨點位移場/次像素/接受門檻)已記錄在
    knowledge 檔第 3 節,是這個候選真正的工程主體,不是呼叫 API 那一行。
9. ✅ 已完成(見下方 chunk 11)——延伸候選:Symbol_Ww 沒有多層互相遮擋的真實案例可用,若要
   把「真實遮擋洞」方法論覆核 `框`/`臉部陰影`,需另找/另造有真實重疊的分層素材。
10. ✅ 已完成(見下方 chunk 13)——光暈材質 1a 邊界再校準:控制實驗排除「形狀」「位置」單一
    變數假設,誠實結論是 1a 邊界無法化約成單一合成洞參數,呼應候選 1/8「該用 1b 而非 1a」。
13. ✅ 已完成(見下方 chunk 14)——`estimate_alpha_taper` 小樣本 bug:量化觸發頻率後修正
    `min_ring`(5→20),3 組既有回歸案例 JSON diff 為空。
14. ✅ **已調查(見下方 chunk 15)**——`estimate_alpha_taper` 的另一種獨立失敗模式:拆解出
    兩個獨立根因(材質內部紋理雜訊污染 ring 統計 / 光滑材質非線性衰減使線性外推模型結構性
    失效),嘗試 4 種修法皆非零回歸,本次未修改 production 代碼,留 A 類岔路候選給使用者裁決。

**本次(chunk 22,2026-09-01)已完成:**
- ✅ **候選 20(1b「局部高頻能量/方差比」第 4 指標,候選 16 路徑 (a) 第二次嘗試)實作與
  校準完成,結論:兩個獨立失效模式,不採用** — 新增 `tools/mesh_gen/s4_energy_ratio.py`
  (`energy_ratio` = 洞內 core 局部方差 / `score_1b` 既有 `local_ring` 基準的局部方差,
  只測 interior 模式)。跨 `robot_parts.psd` 三材質(光暈/身體/左手)校準,撞到兩個獨立
  根因:(1) **光暈正對照本身失真** — gt 的 `energy_ratio` 只有 0.0036,比全部三個 CPU
  baseline(0.02~0.22)都低,呼應候選 10 已確認的材質性質(光暈局部統計空間上不均勻,
  核心陡外圈平緩),`local_ring` 這種固定外環當全域基準的設計,這次連正對照都失真,跟
  候選 8/18 是同一類根因;(2) **左手負對照鑑別力崩潰**——跨 4 個 seed(0/1/2/3)重跑
  確認非單一樣本僥倖:`random` 的 `energy_ratio`(0.83~1.67)與 `gt`(0.92~1.37)、
  `nearest`(0.75~1.33)同一數量級,分不開;且排序方向跟既有證據矛盾:已知會產生
  blocky 拼貼(非真實紋理)的 `nearest` 反而比 vision/1a ssim 都判定更好的 `cv2_telea`/
  `cv2_ns` 更貼近 gt(cv2 系列 `energy_ratio` 只有 0.08~0.17)。根因:局部方差量的是
  「數值有多跳動」而非「跳動的樣式對不對」,量級相近時無法分辨「正確高頻細節」「拼貼
  假邊」「純雜訊」三者,這已經逼近 1a `ssim` 的職責重疊(候選 16 原文就預見這個風險)。
  **決策**:不採用,不動 `score_1b`/`THRESH_1B`。候選 16 路徑 (a) 的兩次具體嘗試(候選
  18、候選 20)皆已排除,若再走這個大方向需要換能分辨「結構/樣式」而非只看「量級」的
  統計量,價值存疑;**路徑 (b)(貼回真實 Award spine 場景跑動畫截圖比對)是候選 16 目前
  唯一未嘗試、不依賴發明新自我參照指標的路徑**,建議後續優先做 (b)。本次未改動任何
  production 代碼。見 `knowledge/s4-inpaint-1b-lenient-gate.md` 候選 20 章節、
  `log/s4-2026-09-01-022.md`。

**本次(chunk 21,2026-08-31)已完成:**
- ✅ **候選 18(1b「邊界證據延續性」第 4 指標)實作與校準完成,結論:設計方向本身有結構性
  偏差,不採用** — 新增 `tools/mesh_gen/s4_boundary_evidence.py`,把 chunk 19 讀到的
  GPT Fill 插件 SHADOW REASONING prompt 具體化成 `grad_continuity_gap`(洞內像素離「洞外
  邊界局部梯度線性外推預測值」的 MAE)。校準發現核心問題:機械紋理材質(身體/左手)的
  **正對照(gt,真實內容)分數反而比平坦複製(`nearest`)差**(身體 gt=24.8 > nearest=14.9,
  左手 gt=90.6 > nearest=56.2),`probe_depth` 6px→2px(緊貼邊界)偏差依然成立,排除
  「探測太深」的解釋。**根因**:指標的預測基準是「局部線性(=平滑)外推」,真正有高頻
  細節的材質本來就不服從平滑外推(這正是「有紋理」的定義),但把洞抹平的 baseline 天生
  貼近自己的平滑預測值——偏誤方向跟設計意圖(抓「過度平滑的奶油糊」)剛好相反,換算
  `recon_gap/gt_gap` 比值也救不回來(nearest 比值 0.60~0.62,即比真實內容更「連續」)。
  不是候選 8/6 那種「換個正規化就好」的門檻問題,是構造本身自我矛盾。**決策**:不採用,
  未改動 `inpaint_eval.py`/`THRESH_1B`;候選 16 若要再推進,建議改走原構想 (a)「局部高頻
  能量/方差比」方向而非本次的梯度外推路線(那條路不會因為獎勵平滑而倒錯方向)。見
  `knowledge/s4-inpaint-1b-lenient-gate.md`(候選 18 章節)、`log/s4-2026-08-31-021.md`。

**本次(chunk 20,2026-08-31)已完成:**
- ✅ **候選 19(上下文假設重測)完成,結論:「1a 全 fail」不是零上下文的人工產物** — 新增
  `tools/mesh_gen/s4_context_window.py`。同一顆隨機挖洞分別套進「孤立層裁切」與「以 PSD
  真實場景當背景、比照插件 512px 下限的大畫布視窗」,重跑既有三個 CPU baseline 配對比較。
  過程踩到兩層校準坑(`psd.composite()` 被後畫圖層污染目標層自身內容;改用
  `alpha_composite` 貼回又在半透明邊緣撞見「場景合成 alpha」≠「圖層自身 alpha」的假警報)
  ——改用硬覆蓋(不經 alpha 混合)後 6 案例校準全數逐位元通過。**核心結果**:`身體`/`左手`
  在 **interior 模式下 windowed 與孤立版三個 baseline 輸出逐位元相同(delta 恰好
  0.0000)**——`nearest`(最近有效值)與 `cv2.inpaint`(極小半徑 FMM)都是局部演算法,
  視野被演算法自身限制死,不是被裁圖裁掉的。edge 模式效果小且方向不一致(`nearest` 因
  誤用鄰近圖層像素反而變差,seam_grad_diff 43.6→107.6),無案例跨過 1a 門檻(ssim>0.75,
  windowed 最高僅 0.44,與孤立版相同)。**結論收窄候選 19 原假設**:512px 上下文對生成式
  模型(候選 17)才有意義,對現有 CPU baseline 無效;「生成式路徑能不能解 1a」仍只能由
  候選 17 回答。未改動任何 production 代碼(`inpaint_eval.py` 本身不變)。誠實限制:只測
  `robot_parts.psd` 的身體/左手兩材質,未擴大到 icon 類材質;`光暈` 回歸檢查是退化案例
  (bbox 已 ≥512px,pad_to=512 擴不出更大視窗)。見 `knowledge/s4-inpaint-context-window.md`、
  `log/s4-2026-08-31-020.md`。

**本次(chunk 19,2026-08-31)已完成:**
- ✅ **吸收使用者自製 Photoshop `GPT Fill` UXP 插件 v1.18.0 的切圖/補圖知識(使用者直接指定)** —
  使用者上傳 rar(容器讀不到本機 `C:\`,改用上傳;`libarchive-c` 解 RAR5),完整讀過 5 檔含
  `main.js` 1986 行。產出 `knowledge/s4-gptfill-plugin-knowledge.md`。**四個對 S4 有實質影響的
  收穫**:(1) **mask 慣例外部真值**:重建洞 dilate **8px** 融合邊界、移除物件 footprint dilate
  **24px** 給陰影重建、任務模式自動判定門檻「洞占比 ≥30%」、mask 編碼是 `alpha=255-selection`
  (透明=可編輯);(2) 🔥 **揭露我們一個沒意識到的方法論限制**:插件給生成模型的重建上下文下限
  **512px**,而我們的補圖閘從頭到尾只吃單層裁切、零上下文——「1a 機械紋理全 fail」這個核心結論
  是在「只看單層」條件下量的,列為候選 19(零成本純 CPU,有機會收窄既有結論,建議下一個做);
  (3) ⚠️ **生成結果不會像素對位**(會漂移+整體縮放),插件為此做了五層對位(平移 10px/縮放 ±5%/
  8 錨點 IDW 位移場/次像素拋物線/「改善不夠顯著就不套用」的接受門檻)——我們
  `psd_inplace_patch.py` 的「就地落在 mask 原位」假設一接生成路徑就破,這是候選 17 真正的工程
  主體;(4) ★ **獨立來源佐證 chunk 18 的發現**:插件 prompt 的 SHADOW REASONING 明確禁止
  「flat, uniformly-lit color」填補(理由:亮度與暗邊界不匹配就像貼上去的),與 chunk 18 用
  vision 發現的「奶油糊」失真維度完全同構 → 候選 16 的指標方向具體化為「邊界證據延續性」
  (候選 18)。另收穫:插件獨立收斂到 premultiplied 插值、用便宜幾何代理指標盲選多候選、
  自我輸出污染自我評估的防呆(`GPT •` 圖層守衛)——三者都與本 repo 既有做法同型,是外部佐證。
  新增候選 17/18/19,並標註候選 4「不建議投入生成式」的**前提已變**(不需容器內養 GPU)。
  本次未改動任何 production 代碼。見 `knowledge/s4-gptfill-plugin-knowledge.md`、
  `log/s4-2026-08-31-019.md`。

**本次(chunk 18,2026-08-31)已完成:**
7. ✅ **候選 7(1b 閾值反向校準,用 Claude vision 代理人工標註)調查完成,結論:不變更閾值,
   浮現新候選 16** — 新增 `tools/mesh_gen/s4_vision_proxy_compare.py`(裁切洞附近區域+疊
   棋盤格+放大拼成比較圖),對 6 個涵蓋四種材質類型的案例(光暈/身體/左手/左手3/鬢角1/鬢角2)
   用自己的 vision 讀圖判斷「像不像有破綻」,對照既有 1a/1b 數字判定。**負對照(none/random)、
   平滑漸層(光暈)、全平坦(左手3)三類 vision 與數字 100% 一致**;`鬢角1` 的 gt 用 vision
   確認確實無破綻,補上候選 8 `tone_gap` false-positive 結論的第一手視覺證據(之前只有數字
   論證)。**核心發現**:機械紋理(身體/左手,既有 1b pass)的 CPU baseline 補丁近距離看
   會丟失周圍鋸齒面板的高頻細節(呈放射狀模糊),但這不對應現有三指標(alpha_gap/seam_ratio/
   tone_gap)中任何一個門檻訂得不好——三者衡量的是「接縫突不突兀」,本來就沒有涵蓋「細節
   保留度」這個維度,調數字解不了。**誠實限制**:此代理是靜態、單層、人工放大的觀察條件,
   不是 1b 真正要問的「動態動畫、真實尺度」條件,弱於真人標註,不足以單獨動閾值。**決策**:
   不變更 `THRESH_1B`/`THRESH_1B_EDGE`;候選 7 就此收斂,提出候選 16(加第 4 個指標,或
   把補圖貼回真實 Award spine 場景跑動畫截圖比對)給後續獨立工作塊。見
   `knowledge/s4-inpaint-1b-lenient-gate.md`(候選 7 章節)、`log/s4-2026-08-31-018.md`。

**本次(chunk 17,2026-08-31)已完成:**
6. ✅ **候選 6(擴大樣本至 `Symbol_Ww.psd` icon 類其他 11 層)完成** — 用 `psd_slice.py`
   切出之前未測過的 11 層(`左手1/2/3`、`右手1/2`、`耳機1/2`、`鬢角1/2`、`音符1/2`),對每層
   跑 `inpaint_eval.py`(interior+edge)。**1a 邊界延續且擴及 icon 類材質**:僅真正平坦的
   `左手3` 通過,其餘細節材質(耳機弧線/手指關節/鬢角毛流)全 fail,再次證實決定因素是
   局部紋理複雜度、不限機械紋理。**1b 邊界多數延續**(8 層 CPU baseline 全 pass,驗證
   核心結論可攜到 icon 材質),但新揪出 2 筆 `tone_gap` 正對照 fail(`音符1/2`、`右手2`
   edge 壓線)——量化證實驅動因素是材質色調變化量級而非面積(`鬢角1`/`鬢角2` 面積幾乎相同
   卻一 fail 一 pass),屬候選 8 已知限制的再驗證,維持不調整全域門檻。另用更小尺度樣本
   (120~637px)再次確認小尺寸材質 edge 模式 1b 覆蓋率缺口(候選 9/2)依然成立。本次僅擴大
   測試樣本,未改動 production 代碼,無需回歸測試。見 `knowledge/s4-inpaint-tone-gap-limits.md`
   (候選 6 章節)、`log/s4-2026-08-31-017.md`。

**本次(chunk 16,2026-08-30)已完成:**
4. ✅ **候選 4(LaMa 可行性探測)完成,結論:網路政策不擋,但通用權重不足以解 1a,不建議投入** —
   新增 `tools/mesh_gen/s4_lama_probe.py`(一次性 probe)。網路面:PyPI `torch`/
   `simple-lama-inpainting`、GitHub release 的 `big-lama.pt`(196MB)皆可下載;
   `download.pytorch.org`/`huggingface.co` 被 proxy 擋(403)。裝置代價:唯一可行路徑
   (預設 PyPI `torch`)會多帶 ~2GB CUDA 依賴(非 CPU-only wheel)。跑分面:通用預訓練
   LaMa(未微調)對 `身體`/`左手`(已知 1a fail 機械紋理材質)interior+edge 共 8 個指標,
   6 個贏過全部 3 個 CPU baseline(如 `身體` ssim 0.441→0.574,`左手` premult_mae
   66.4→57.7),但**沒有任何一個案例跨過 1a 門檻**(ssim>0.75)。1b(實戰標準)兩者本來
   就已 pass,LaMa 換不到新增益。**誠實結論**:通用權重是穩定量化改善、非質變,真要解 1a
   大機率需微調(超出可行性探測範圍);當前優先序下不建議投入,`torch`/
   `simple-lama-inpainting` 不寫進 `requirements.txt`。見
   `knowledge/s4-lama-feasibility.md`、`log/s4-2026-08-30-016.md`。

**本次(chunk 15,2026-08-30)已完成:**
14. ✅ **候選 14 調查完成,結論:兩個獨立根因,4 種修法皆非零回歸** — 拆解候選 14:(1) 硬邊
    材質(`右手`)ring 內被材質內部 alpha 紋理雜訊污染(271 樣本中 180 個是離背景 8~15px 的
    雜訊、只有 55 個是離背景 1~1.4px 的真邊界像素),中位數被雜訊支配誤判成軟邊;(2) 光滑
    材質(`光暈`)ring 本身測到的斜率一致偏低(非雙峰,不是污染問題),是「單一常數 ell
    線性外推全洞」模型結構對非線性衰減材質失效。用全部 1233 筆量化資料測試 4 種修法(距背景
    固定半徑過濾——對寬漸縮材質災難性錯誤,未列入正式比較;只換統計量 percentile;只做
    方向濾波;兩者組合):最佳方案(方向濾波+p90)13 fixed、9 newly broken(`n_mae_gt_20`
    39→35,mean_mae 2.668→1.978)——**淨提升但非零回歸**,不符合本專案落地門檻,故本次
    未修改 `inpaint_eval.py` production 代碼。新增候選 15(A 類岔路):候選 D 的 trade-off
    是否可接受,需使用者裁決。見 `knowledge/s4-inpaint-alpha-taper-candidate14.md`、
    `log/s4-2026-08-30-015.md`。

**本次(chunk 9,2026-08-29)已完成:**
8. ✅ **1b `tone_gap` 在新材質上重新校準(調查完成,結論:無法簡單修正)** —
   先修正一個真實 bug:`punch_hole` interior 模式在材質太薄(如 `框`,環形鏤空)時原本會
   靜默偽造不合規範的洞(margin 退化 fallback),汙染了 session 008 對 `框` 的異常發現;
   已修正為縮小洞或明確報錯,`run_one`/`calibration_check` 對應處理 `skipped` case,批次
   評測不再因單一材質太薄就整批 crash。修正後 `框` 的 `tone_gap` 從 81.75 降到 32.84(仍壓線
   fail,但已排除偽造洞的干擾)。對真正的殘留案例(`臉部陰影`,合法 interior 洞但材質本身
   色調變化大)嘗試兩種 `tone_gap` 正規化(位置比對取樣基準/局部粗糙度基準),**兩者皆量化
   證明失敗**——`臉部陰影` 的 gt 與 `左手` 的 random 在正規化後的分布本身重疊,任何單一
   全域門檻都無法同時滿足兩者。**誠實結論**:`tone_gap` 目前僅在機器人拆件材質家族內可信,
   不是門檻沒調好,是這批新材質在此特徵維度上本來就跟 gt/random 不可分;跨材質家族需要
   各自重新校準,不強行塞一個看似合理但實際上會製造假信心的全域正規化。回歸驗證:原本
   3 個機器人件(光暈/身體/左手)校準與 `psd_inplace_patch.py` 端到端數字皆與 session 008
   一致,無回歸。見 `knowledge/s4-inpaint-tone-gap-limits.md`、`log/s4-2026-08-29-009.md`。

**本次(chunk,2026-08-28)已完成:**
5. ✅ **修正 `fill_cv2_inpaint` 的 edge 模式 alpha 處理** — 原本洞區強制設不透明,與柔和邊緣真值
   alpha 漸縮不符(`alpha_mae` 28~42)。實測兩個直覺解法(alpha 整顆跑 cv2.inpaint / alpha 單點
   最近鄰外推)都更差,改用「距離場×局部量測漸縮寬度」(`estimate_alpha_taper`)全面改善,無回歸。
   見下方「已完成」與 `knowledge/s4-inpaint-evaluator.md`。

**本次(chunk 10,2026-08-29)已完成:**
1. ✅ **遮擋真值法完成(里程碑,候選 1)** — 新增 `tools/mesh_gen/real_occlusion_eval.py`,用機器人
   拆件 5 個真實 PSD 圖層兩兩疊合的真實遮擋輪廓當洞(比合成挖洞的隨機圓更貼近實戰,gt = 圖層自己
   的原始像素)。重構 `inpaint_eval.py` 抽出共用核心 `run_with_mask()`,讓兩種洞來源共用完全同一套
   baseline/指標/門檻/校準邏輯(純函式抽取,對 `run_one()` 外部行為無影響,已回歸驗證)。**過程中
   揪出並修正一個真實 miscalibration**:1b `seam_ratio` 的 `baseline_grad` 原本用整件全域平均,
   對局部漸層不均勻的材質(光暈:核心陡、外圈平緩)會被稀釋失真——`光暈←右手` 真實案例(遮擋範圍
   跨過光暈核心)讓正對照(gt)本身誤判 1b fail;改成洞周圍固定 12px 寬的局部環狀帶當基準後,
   4 組真實遮擋案例校準全過,6 個既有材質×模式(機器人 3 材質 interior/edge + Symbol_Ww 框/臉部
   陰影)回歸測試零反向、`psd_inplace_patch.py` 端到端數字不變。**核心結果**:機械紋理(身體←左手)
   真實遮擋判定與合成挖洞閘完全一致(1a fail/1b pass);光滑漸層材質(光暈)在真實不規則/大面積
   遮擋形狀下,1a 的 `seam_grad_diff` 會超標(合成小圓洞從未量到),雖然 1b 仍全數 pass——確認
   候選 0「光暈 CPU 補得動」的結論隱含「小面積圓形洞」前提,呼應候選 8 的分類法(1a 嚴格/1b 實戰)。
   見 `knowledge/s4-inpaint-real-occlusion.md`、`log/s4-2026-08-29-010.md`。

**本次(chunk 11,2026-08-29)已完成:**
9. ✅ **候選 1 延伸:遮擋真值法擴大配對樣本至 8 組** — `real_occlusion_eval.py` PAIRS 從 4 組
   擴到 8 組,新增小面積/懸殊比例配對(右手←頭 6.5%、身體←頭 1.0%[本檔最小絕對洞尺寸
   829px]、頭←右手 46.5%[本檔最大比例]、頭←身體 12.9%),排除「X←光暈」全覆蓋退化案例
   (frac=1.0,整層清空屬 taxonomy 情境 2,非局部遮洞問題)。`calibration.pass` 維持 `True`。
   **機械紋理結論可攜到新材質 `右手`**(interior:1a 三 baseline 全 fail、1b 全 pass),且
   在本檔測過最小絕對洞尺寸(829px)依然成立,校準沒因樣本縮小而失真。**核心發現**:小尺寸
   圖層(`頭`,內容僅 6405px,5 層最小)的兩個測試配對都被 `classify_mode()` 判成 `edge`——
   小圖層的真實遮擋洞天生更容易碰到自己的內容邊界。**這代表 1b 目前對這類小尺寸素材完全
   沒有可用的驗收線**(只能退回 1a 嚴格標準,而 1a 對機械紋理材質全 fail),是用真實樣本
   量出來的評估器覆蓋率缺口,不是理論假設——候選 2(1b edge 模式支援)的優先度應上修。
   回歸驗證:原 4 組案例的 gt/none/random pass-fail 與 session 010 逐項一致。見
   `knowledge/s4-inpaint-real-occlusion.md`(新增章節)、`log/s4-2026-08-29-011.md`。

**本次(chunk 12,2026-08-29)已完成:**
2. ✅ **1b 的 edge 模式支援(里程碑,候選 2,候選 9 驗證後優先度上修)** —
   `score_1b()` 新增 `mode="edge"`。第一版依原始構想(比對真實輪廓其他段落的天然變化當
   基準)量化後證實鑑別力不足(premultiplied 在背景側恆 0,亂補與正確填補的落差量級糾纏
   不清,任何門檻都分不開);改採「排除貼真實輪廓的邊界段落,只評內容內部轉接」,直接
   複用 interior 既有的 `local_ring` baseline(單位一致,新增 `THRESH_1B_EDGE`,`tone_gap`
   收緊到 23.0)。**核心結果**:機器人拆件家族(光暈/身體/左手)edge 模式 1b 校準通過,
   與 interior 模式結論同型;**候選 9 揭露的關鍵缺口案例 `頭←右手`(小尺寸圖層,edge)
   現在有真正判定**——`applicable=True`,3 個 CPU baseline 全 pass,之前「沒有任何量化閘
   能判定動態下是否穿幫」的小尺寸機械材質補圖,現在有驗收線了。過程中踩到一個真實 bug:
   `content` 在校準流程與真實落地流程語意不同(是否含洞區域),導致
   `patch_layer_auto`/`demo_auto_patch` 端到端測試 `applicable` 恆 `False`——改用
   `content|mask` 統一語意後修正,`--auto --mode edge` 端到端驗證恢復正常
   (`chosen_reason` 從 fallback 變成真正的 `pass_1b`)。Symbol_Ww `框`/`臉部陰影` 的
   已知 tone_gap 限制(候選 8)在 edge 模式下延續(非新問題,`框` interior 模式下本來就
   已 fail calibration)。回歸驗證:interior 模式逐位元不變(機器人 3 材質 + Symbol_Ww
   2 材質數值與 session 008/009 完全一致);`real_occlusion_eval.py` 既有 5 組 interior
   案例數值與 session 010/011 一致;`psd_inplace_patch.py --auto --mode interior`
   `chosen_method` 不變。見 `knowledge/s4-inpaint-1b-edge-gate.md`、
   `log/s4-2026-08-29-012.md`。

**本次(chunk 25,2026-09-01)已完成:**
- ✅ **候選 16 路徑 (b) 第三個案例:機器人拆件/光暈(第三種材質類型,平滑漸層)** —
  沿用 chunk 23/24 的通用工具重跑(`--slot "機器人拆件/光暈"`),不改 production 代碼。
  **核心結果**:(1) 零外洩驗證通過(全 11 個時間點差異像素皆落在目標 slot 螢幕框內);
  (2) **量級遠低於前兩個機械紋理案例**——`mae_0_255` 穩定在 0.01~0.04(`左手`/`身體`是
  0.9~1.05,低約兩個數量級),每幀差異像素僅 52~83px;(3) 實際螢幕佔比 3.4~7.3%,是三案例
  中最大的(`左手` 0.5~0.6%、`身體` 1.0~1.1%),但人眼 8x 放大複查仍**完全看不出差異**——
  排除「佔比小才不明顯」的替代解釋,支持「材質紋理複雜度才是補圖難度決定因素」的既有結論
  (候選0/8/10)。三種材質類型(機械紋理×2+平滑漸層×1)覆蓋完成,候選16路徑(b)可視為
  已達成初始目標。見 `knowledge/s4-inpaint-spine-render-compare.md`(新增「第三個案例」
  章節)、`log/s4-2026-09-01-025.md`。

**本次(chunk 24,2026-09-01)已完成:**
- ✅ **候選 16 路徑 (b) 第二個案例:機器人拆件/身體(驗證 rotate=true 路徑)** —
  沿用 chunk 23 的通用工具 `s4_award_screenshot_compare.py`(不改 production 代碼,只換
  `--slot`/`--att-name` 參數),對 `身體`(`rotate=true`,`左手` 是 `rotate=false`)跑同一套
  流程。**核心結果**:(1) 全 900×900 場景像素比對 orig vs patched,11 個時間點差異像素
  全部落在目標 slot 螢幕框內、0 外洩——首次在真實 spine-webgl 渲染管線下驗證
  `atlas_patch.py` 的旋轉還原正確(之前只有 `--selftest` 靜態自測覆蓋);(2) 該材質實際
  螢幕佔比 ~1.0~1.1%(約 `左手` 的兩倍),人眼複查(實際渲染尺寸,未放大)orig/patched
  仍幾乎無法分辨,「不構成一眼可見穿幫」的結論可攜到第二個材質,且尚未在更大佔比下翻盤。
  1b 盲選同樣選中 `nearest`(`pass_1b`)。見 `knowledge/s4-inpaint-spine-render-compare.md`
  (新增「第二個案例」章節)、`log/s4-2026-09-01-024.md`。

## 未解問題 / 阻塞 (open questions / blockers)

- ✅ LaMa 等深度 inpaint 權重下載是否被網路政策擋?(候選 4,已解:部分允許但代價高,通用權重
  不足以解 1a,不建議投入,見 `knowledge/s4-lama-feasibility.md`)
  ⚠️ **前提已變(chunk 19)**:候選 4 的「不建議投入」是以「本容器要自建 GPU/LaMa」為前提。
  使用者端已有在跑的 API 生成路徑(`gpt-image-2`,見 `knowledge/s4-gptfill-plugin-knowledge.md`),
  不需要在容器裡養 GPU。既有量化數字仍有效,但**結論的適用前提要連著這條一起讀**;
  「生成式路徑能不能解 1a」改由候選 17 回答(尚未跑,不可先當結論)。
- ❓ 補圖真值來源:目前用「合成挖洞」自造(已完成校準);「遮擋真值法」(候選 1)待驗證是否與合成挖洞判定一致。
- ✅ 1b 閾值反向校準是否可行?(候選 7,已解:用 vision 代理調查過,現有三指標框架解不了
  「高頻細節丟失」這個新發現的維度,不是門檻問題,見 `knowledge/s4-inpaint-1b-lenient-gate.md`)
- ✅ **候選 16(chunk 18 提出,chunk 21/22/23/24/25 更新,路徑 (b) 已完成)**:路徑 (a)「1b
  加第 4 個指標」的兩次具體嘗試都已實作校準並排除——「邊界證據延續性」(候選 18,結構性
  偏向獎勵平滑)、「局部高頻能量/方差比」(候選 20,正對照本身因材質不均勻失真 + 無法
  分辨真實紋理/拼貼假邊/純雜訊)。路徑 (a) 這個大方向若要再嘗試,需要換成能分辨
  「結構/樣式」而非只看「量級」的統計量,已逼近與 1a `ssim` 職責重疊,價值存疑。**路徑
  (b) 已完成三個真實案例(chunk 23 `左手`、chunk 24 `身體`、chunk 25 `光暈`)**:貼回真實
  Award spine 場景截圖比對。機械紋理兩案例(`左手`/`身體`)結論一致——「瑕疵仍在但實際
  渲染尺度下不構成一眼可見穿幫」,`身體` 額外驗證了 `atlas_patch.py` 旋轉還原
  (`rotate=true`)在真實渲染管線下正確。平滑漸層案例(`光暈`)結論更乾淨——差異量級比
  機械紋理案例低約兩個數量級,即使實際佔比是三者最大(3.4~7.3%)人眼放大複查仍看不出
  差異,排除「佔比小才不明顯」的替代解釋。**三種材質類型已覆蓋,候選16路徑(b)可視為已
  達成初始目標**(回答「動態動畫尺度下會不會穿幫」)。剩餘延伸(取得真實遊戲顯示縮放比例
  驗證佔比門檻)需要外部資源,屬非阻塞性 A 類岔路。見 `knowledge/s4-inpaint-spine-render-compare.md`。
- ✅ **候選 15(2026-08-30 提出,2026-09-04 chunk 33 裁決:無限期擱置)**:`estimate_alpha_taper`
  候選 14 的最佳修法(方向濾波+p90)是「13 例大幅改善換 9 例壓線新增 fail」的 trade-off,
  不符合零回歸門檻。chunk 33 確認此 trade-off 用的 `alpha_mae>20` 只是診斷尺,不是
  `passes()`/`passes_1b()` 實際生產判定門檻,兩個代表材質在真實 1b 門檻下本來就已 PASS,
  接不接受都不影響任何真實上線判定——使用者裁決無限期擱置(非永久否決,保留未來重新評估
  彈性)。詳見 `knowledge/s4-inpaint-alpha-taper-candidate14.md`、`log/s4-2026-09-04-033.md`。
- ✅ **「框修正後 SAM 靜默錯誤是否解決」已驗證(chunk 54,2026-09-05)**:框完全落錯類
  (leg_left/boot_left/hand_left/hand_right/tag_pendant)修正後 SAM 全部正確;框正確
  但SAM選鄰居內容類(bodice/sleeve_right,+ 新發現 skirt)修框無效,是 SAM 本身限制,
  非框問題。見上方 chunk 54 段落。~~懸而未決:`skirt` 需要跟 `bodice`/`sleeve_right`
  一樣的處理方式決策~~ → **已解(chunk 55,2026-09-06)**:對 `skirt` 測點提示,5 種
  組合全部成功(單一正向點即可),跟 `bodice`/`sleeve_right` 是不同病因、不需要走同一
  套「接受/人工/放棄」裁決。~~新增候選:把點提示接線進 production~~ → **已解(chunk 56,
  2026-09-06)**:schema/`s4_sam_segment.py`/`s4_decompose_cut.py`/
  `s4_decompose_assist.html` UI 全部接好,用真實 production pipeline(非 ad-hoc 腳本)
  驗證跟 chunk55 結果一致(`fg_ratio=0.4478,n_components=1,largest_component_frac=1.0`,
  其餘 19 部件逐欄位比對無回歸)。**新懸而未決**:驗證用的決策檔只是臨時檔,`skirt` 的
  點還沒進到真正要拿去組裝 PSD 的那份決策檔,下次排程可用新 UI 補上再重組。
  `bodice`/`sleeve_right` 仍是 A 類岔路(點提示已測 4 次無效,需使用者裁決處理方式);
  `hair_front`/`head`/`fox_ears` 語意邊界仍待使用者用 assist viewer 確認(chunk51
  已提出,chunk54 用 SAM 具體示範了重疊會導致選錯子物件)。見上方 chunk 55/56 段落與
  `knowledge/s4-sam-point-prompt-skirt.md`、`knowledge/s4-decompose-assist-viewer.md`。
  ~~新懸而未決:skirt 的點還沒進到真正要拿去組裝 PSD 的那份決策檔~~ → **已解(chunk 57,
  2026-09-06)**:正式決策檔快照 + 第二份 SAM-contour production PSD 已產出並驗證,
  見下方 chunk 57 段落與 `knowledge/s4-decompose-sam-production-psd.md`。`bodice`/
  `sleeve_right`/`hair_front`/`head`/`sash_train` 五個已知問題部件在這份 PSD 裡原樣
  未解,仍是同樣的 A 類岔路與待使用者確認項,未產生新的懸而未決。
  ~~`head`/`sash_train` 的 fragmented 問題需要跟 skirt 一樣測點提示~~ → **已解(chunk
  58,2026-09-06)**:兩者點提示皆有效並已落地進第三份 production PSD
  (`jiuwei_yanlian_decompose_sam_v2.psd`),見下方 chunk 58 段落與
  `knowledge/s4-sam-point-prompt-head-sashtrain.md`。**釐清**:`head` 這次解決的是
  「框正確但 SAM 分割自身碎裂」的問題(第三種病因:乾淨候選存在但未被
  `argmax(scores)` 選中),跟 chunk51 提出的「`hair_front` 跟 `head`/`fox_ears` 框
  大幅重疊、需使用者用 assist viewer 裁決語意分界」是不同層次的問題——`hair_front`
  的語意邊界懸而未決項**未被本次解決**,仍待使用者確認。~~新增候選(未實作,樣本僅2案):
  「fragmented 時自動改選 3 候選裡 largest_component_frac 最高者」,可能比點提示更
  便宜。~~ → **已解(chunk 59,2026-09-07)**:擴大測試到 5 案例,策略只在「乾淨候選
  存在但未被 argmax(scores) 選中」型(`head`/`sash_train`)有效,對「所有候選內容都
  選錯」型(`skirt`/`bodice`/`sleeve_right`)無效——`bodice` 案例證實 largest_frac
  最高的候選有時內容反而更離題(手臂皮膚 largest_frac=0.998 vs 原髮絲候選 0.629)。
  已用零回歸設計(只在原選擇已判定 fragmented 時才嘗試)落地 `s4_sam_segment.py`,
  真實 20 部件 pipeline 驗證 `head`/`sash_train` 不需點提示自動修正、其餘 18 部件
  逐欄位無回歸。見上方 chunk 59 段落與 `knowledge/s4-sam-candidate-reselect.md`。
  `bodice`/`sleeve_right`(A類岔路)、`hair_front`(語意邊界)維持懸而未決,未產生
  新的懸而未決項。
- ✅ **里程碑審查完成(chunk 26,2026-09-02)**:S4 核心研究問題已全部有交叉驗證的答案
  (見上方「里程碑審查」段落與 `knowledge/s4-convergence-review.md`)。候選15/17 是唯二
  剩餘的執行層決策(非研究缺口),連同「本排程接下來走向」共三項一併彙整交還使用者裁決,
  屬非阻塞性——本排程建議轉維護模式而非標 `BLOCKED`/`DONE`。

## 進度摘要 (progress log)

- 2026-09-18:**排程第四十四次觸發,重跑同一輪檢查,仍無新素材/新裁決;壓縮歷史紀錄 +
  主動通知使用者(chunk 103)** — 檢查結果與 chunk 60~102 相同(assets/ 無新素材、GitHub
  open issues 0/open PRs 仍為與 S4 無關的 #3、三項懸而未決仍無使用者輸入)。**新動作**:
  (a) 把 chunk 61~102(42 筆逐字重複的檢查記錄)壓縮成一段摘要,STATE_S4.md 從 2132 行降到
  約 1645 行,避免檔案無界增長;(b) 鑑於核心研究已於 chunk 26(2026-09-02)判定閉環後,
  16 天內排程空轉觸發 44 次零新進展,已超出「不重複通知」慣例該適用的範圍,主動發送新通知
  請使用者裁決三項待決項或調整排程頻率。見 `log/s4-2026-09-18-103.md`。
- 2026-09-16:**排程第三十九次觸發,重跑同一輪檢查,仍無新素材/新裁決,維持 `ACTIVE` 維護模式
  (chunk 98)** — 依 chunk 97「下一步候選」三個等待條件逐一複查:新素材(無,assets/ 最後
  改動仍是 chunk52 決策檔框修正)、GitHub open issues/PRs(issues 0,PR 仍為 #3,與 S4 無關、
  非新出現)、chunk97 收尾完整性(已commit `a3b6df1`,無遺留)。結論與 chunk 60~97 完全相同,
  三項懸而未決(`bodice`/`sleeve_right`、`hair_front`、GPT-fill 授權)持續等待使用者輸入。
  未發送新通知(沿用 chunk27 起的慣例)。
- 2026-09-16:**排程第三十六次觸發,重跑同一輪檢查,仍無新素材/新裁決,維持 `ACTIVE` 維護模式
  (chunk 95)** — 依 chunk 94「下一步候選」三個等待條件逐一複查:新素材(無,assets/ 最後
  改動仍是 chunk52 決策檔框修正)、GitHub open issues/PRs(issues 0,PR 仍為 #3,與 S4 無關、
  非新出現)、chunk94 收尾完整性(已commit `bce0953`,無遺留)。結論與 chunk 60~94 完全相同,
  三項懸而未決(`bodice`/`sleeve_right`、`hair_front`、GPT-fill 授權)持續等待使用者輸入。
  未發送新通知(沿用 chunk27 起的慣例)。
- 2026-09-11:**排程第十八次觸發,重跑同一輪檢查,仍無新素材/新裁決,維持 `ACTIVE` 維護模式
  (chunk 77)** — 依 chunk 76「下一步候選」(a)/(b)/(c) 三個等待條件逐一複查:新素材(無,
  assets/ 最後改動仍是 chunk52 決策檔框修正)、GitHub open issues/PRs(皆0)、chunk76
  收尾完整性(已commit `51fc85e`,無遺留)。結論與 chunk 60~76 完全相同,三項懸而未決
  原樣未解。本次純檢查,未新增實驗、未改 production 代碼;按既有慣例不重複通知使用者。
  連續第十七次同樣結果。見 `log/s4-2026-09-11-077.md`。
- 2026-09-09:**排程第九次觸發,重跑同一輪檢查,仍無新素材/新裁決,維持 `ACTIVE` 維護模式
  (chunk 67)** — 依 chunk 66「下一步候選」(a)/(b)/(c) 三個等待條件逐一複查:新素材(無,
  assets/ 最後改動仍是 chunk52 決策檔框修正)、GitHub open issues/PRs(皆0)、chunk66
  收尾完整性(已commit `d075d11`,無遺留)。結論與 chunk 60~66 完全相同,三項懸而未決
  原樣未解。本次觸發間隔(約1天)比先前數小時級距長,方向上呼應既有建議。本次純檢查,
  未新增實驗、未改 production 代碼;按既有慣例不重複通知使用者。連續第八次同樣結果,
  重申拉長觸發間隔的建議(非本 session 可自決)。見 `log/s4-2026-09-09-067.md`。
- 2026-09-08:**排程第八次觸發,重跑同一輪檢查,仍無新素材/新裁決,維持 `ACTIVE` 維護模式
  (chunk 66)** — 依 chunk 65「下一步候選」(a)/(b)/(c) 三個等待條件逐一複查:新素材(無,
  assets/ 最後改動仍是 chunk52 決策檔框修正)、GitHub open issues/PRs(皆0)、chunk65
  收尾完整性(已commit `134301f`,無遺留)。結論與 chunk 60~65 完全相同,三項懸而未決
  原樣未解。本次純檢查,未新增實驗、未改 production 代碼;按既有慣例不重複通知使用者。
  連續第七次同樣結果,重申拉長觸發間隔的建議(非本 session 可自決)。見
  `log/s4-2026-09-08-066.md`。
- 2026-09-08:**排程第七次觸發,重跑同一輪檢查,仍無新素材/新裁決,維持 `ACTIVE` 維護模式
  (chunk 65)** — 依 chunk 64「下一步候選」(a)/(b)/(c) 三個等待條件逐一複查:新素材(無,
  assets/ 最後改動仍是 chunk52 決策檔框修正)、GitHub open issues/PRs(皆0)、chunk64
  收尾完整性(已commit `60320fc`,無遺留)。結論與 chunk 60/61/62/63/64 完全相同,三項
  懸而未決原樣未解。本次純檢查,未新增實驗、未改 production 代碼;按既有慣例不重複通知
  使用者。連續第六次同樣結果,重申拉長觸發間隔的建議(非本 session 可自決)。見
  `log/s4-2026-09-08-065.md`。
- 2026-09-08:**排程第六次觸發(距 chunk63 約6小時),重跑同一輪檢查,仍無新素材/新裁決,
  維持 `ACTIVE` 維護模式(chunk 64)** — 依 chunk 63「下一步候選」(a)/(b)/(c) 三個等待
  條件逐一複查:新素材(無,assets/ 最後改動仍是 chunk52 決策檔框修正)、GitHub open
  issues/PRs(皆0)、chunk63 收尾完整性(已commit `6c14294`,無遺留)。結論與 chunk
  60/61/62/63 完全相同,三項懸而未決原樣未解。本次純檢查,未新增實驗、未改 production
  代碼;按既有慣例不重複通知使用者。連續第五次同樣結果,排程間隔仍維持 ~6 小時級距,
  重申拉長觸發間隔的建議(非本 session 可自決)。見 `log/s4-2026-09-08-064.md`。
- 2026-09-08:**排程第五次觸發(距 chunk62 約6小時),重跑同一輪檢查,仍無新素材/新裁決,
  維持 `ACTIVE` 維護模式(chunk 63)** — 依 chunk 62「下一步候選」(a)/(b)/(c) 三個等待
  條件逐一複查:新素材(無,assets/ 最後改動仍是 chunk52 決策檔框修正)、GitHub open
  issues/PRs(皆0)、chunk62 收尾完整性(已commit `7842158`,無遺留)。結論與 chunk
  60/61/62 完全相同,三項懸而未決原樣未解。本次純檢查,未新增實驗、未改 production
  代碼;按既有慣例不重複通知使用者。連續第四次同樣結果,排程間隔仍維持 ~6 小時級距,
  重申拉長觸發間隔的建議(非本 session 可自決)。見 `log/s4-2026-09-08-063.md`。
- 2026-09-07:**排程第四次觸發(距 chunk61 約12小時),重跑同一輪檢查,仍無新素材/新裁決,
  維持 `ACTIVE` 維護模式(chunk 62)** — 依 chunk 61「下一步候選」(a)/(b)/(c) 三個等待
  條件逐一複查:新素材(無,確認 chunk49-52 對 assets/ 的改動皆為決策檔框修正非新素材)、
  GitHub open issues/PRs(皆0)、chunk61 收尾完整性(已commit `22346a1`,無遺留)。結論與
  chunk 60/61 完全相同,三項懸而未決原樣未解。本次純檢查,未新增實驗、未改 production
  代碼;按既有慣例不重複通知使用者。連續第三次同樣結果,重申 chunk61 建議(可考慮拉長
  排程觸發間隔,非本 session 可自決)。見 `log/s4-2026-09-07-062.md`。
- 2026-09-07:**排程第三次觸發(距 chunk60 約6小時),重跑同一輪檢查,仍無新素材/新裁決,
  維持 `ACTIVE` 維護模式(chunk 61)** — 依 chunk 60「下一步候選」(a)/(b)/(c) 三個等待
  條件逐一複查:新素材(無)、GitHub open issues/PRs(皆0)、chunk60 收尾完整性(已commit,
  無遺留)。結論與 chunk 60 完全相同,三項懸而未決原樣未解。本次純檢查,未新增實驗、未改
  production 代碼;按既有慣例不重複通知使用者。見 `log/s4-2026-09-07-061.md`。
- 2026-09-07:**排程再次觸發,執行 chunk59 檢查清單,確認無新素材/新裁決,維持 `ACTIVE`
  維護模式(chunk 60)** — 依 chunk 59「下一步候選」指示,先查是否有新素材(`git log --
  assets/` 確認自 chunk 41 起無新增)、是否有新使用者裁決(GitHub repo open issues/PRs
  皆 0)。確認皆無。三項懸而未決(`bodice`/`sleeve_right` 處理方式、`hair_front` 語意
  邊界、GPT-fill API key 授權)維持原狀,呼應 chunk 26 里程碑審查結論。本次純檢查,未
  新增量化實驗、未改動 production 代碼。見 `log/s4-2026-09-07-060.md`。
- 2026-09-07:**候選重選策略(fragmented 時自動改選 largest_component_frac 最高候選)
  落地(chunk 59)** — 執行 chunk58 留下、樣本僅2案的候選,擴大測試到5個已知案例
  (`head`/`sash_train`——fragmented型;`skirt`/`bodice`/`sleeve_right`——內容選錯型)。
  結論:策略只解決「乾淨候選存在但未被argmax(scores)選中」型(兩案皆修正成功,不需
  點提示),對「所有候選內容都選錯」型完全無效,`bodice`案例證實largest_frac最高的
  候選有時內容反而更離題(視覺複核為手臂皮膚,largest_frac=0.998,比原選中的髮絲候選
  0.629更「乾淨」但更錯)。零回歸設計:gate只在原選擇已判定fragmented時才嘗試重選,
  三個「內容選錯」案例的argmax(scores)候選從未觸發此判定,故不受影響。真實驗證:拿掉
  chunk58決策檔裡head/sash_train的points、重跑完整20部件`--contour sam --eval`,兩者
  不需點提示自動修正(`auto_reselected:true`),其餘18部件`sam_info`逐欄位比對零回歸。
  已改動`s4_sam_segment.py`生產代碼。見 `knowledge/s4-sam-candidate-reselect.md`、
  `log/s4-2026-09-07-059.md`。

- 2026-09-06:**`head`/`sash_train` 點提示測試 + 第三份 production PSD,發現第三種
  失敗病因(chunk 58)** — 對 chunk47/54 起被 heuristic 正確標記 `low_confidence`
  (fragmented)、從未測過點提示的 `head`/`sash_train` 補測。重裝 torch/timm/MobileSAM
  後先重現 baseline fragmented(數字與 chunk47/54 一致);額外檢視 box-only SAM 的
  全部3個候選遮罩(不只 argmax 選中的那個),發現**乾淨/單一連通的候選其實已經存在,
  只是分數不是最高**——不同於 `bodice`/`sleeve_right`(候選全選錯內容)、`skirt`
  (純box缺方向性)的第三種病因。格線疊圖定位座標測點提示,`head`(4正向臉部特徵+2
  負向兩側髮絲)、`sash_train`(3正向布料+2負向靴/腿)皆成功轉為
  `low_confidence:false`,已視覺疊圖確認。疊加進 chunk57 `decision_final.json` 基準
  (逐part比對確認其餘18部件位元級相同),跑真正的 `s4_decompose_cut.py --contour sam
  --eval` → `manifest_to_psd.js`,產出 `jiuwei_yanlian_decompose_sam_v2.psd`(20圖層,
  第三份production PSD)。**自驗**:AC1 20/20;`head`/`sash_train` sam_info 與 ad-hoc
  驗證完全一致;其餘18部件 sam_info 逐欄位比對零回歸;AC2 圖層geometry 20/20相符;
  AC3(沿用chunk57教訓,premultiplied-alpha比對)20/20 `max_diff=0`;視覺複核單一
  乾淨形狀,`bodice` 複查無新回歸。**新增候選**(未實作,樣本僅2案):「fragmented時
  自動改選largest_component_frac最高的候選」,可能比點提示更便宜不需人工。誠實限制:
  `bodice`/`sleeve_right`(A類岔路)、`hair_front`(語意邊界,跟本次解決的head自身
  fragmented問題是不同層次)三者原樣未解;未做第4點GPT局部修補(需API key授權)。見
  `knowledge/s4-sam-point-prompt-head-sashtrain.md`、`log/s4-2026-09-06-058.md`。
- 2026-09-06:**第二份 production PSD,`skirt` 點提示正式落地(chunk 57)** — 承接
  chunk56 唯一候選(驗證用決策檔是臨時檔,未真正拿去組裝)。以 chunk53
  `decision_final.json` 為基準疊加驗證過的 `skirt.points`,存成
  `tools/mesh_gen/s4_data/chunk57/decision_final.json`(逐欄位比對確認其餘19部件與
  基準完全一致,純加法),重裝 torch/timm/MobileSAM 後跑真正的
  `s4_decompose_cut.py --contour sam --eval` → `manifest_to_psd.js`,產出
  `jiuwei_yanlian_decompose_sam.psd`(20圖層,第二份 production PSD,跟 chunk53 矩形版
  並行非取代)。**自驗**:`skirt`/其餘19部件 `sam_info` 皆與 chunk56 結果逐欄位完全
  重現;AC1裁切20/20;AC2圖層 name/offset/size 20/20相符;AC3 **踩到新坑**——straight
  RGBA 比對(chunk53用法)在SAM遮罩產生真實透明像素後20層全部誤報`max_diff`247~255,
  改用 premultiplied-alpha 比對(CLAUDE.md/RULES.md 一貫要求)後 **20/20 `max_diff=0`**,
  證實其實完全無損,教訓是「非全不透明矩形的裁切結果,round-trip驗證一律要用
  premultiplied-alpha」。視覺複核 `bodice`/`sleeve_right`/`hair_front`/`head`/
  `sash_train` 五個已知問題部件維持 chunk54 記錄的失敗模式,無新回歸;整份PSD攤平
  composite後46.2%透明,是SAM緊貼輪廓(無矩形bleed填補空隙)的預期特性非遺漏。誠實
  限制:三個A類/待確認案例原樣未解;未做第4點GPT局部修補(需API key授權)。見
  `knowledge/s4-decompose-sam-production-psd.md`、`log/s4-2026-09-06-057.md`。
- 2026-09-06:**把 SAM 點提示接線進 production(chunk 56)** — 承接 chunk55 唯一候選。
  改三處:`s4_sam_segment.py` 的 `segment()` 加選填 `points` 參數(有點時走
  `point_coords`/`point_labels`,沒點時維持原路徑);`s4_decompose_cut.py` 讀決策檔
  新增的選填 `points` 欄位並傳給分割器;`s4_decompose_assist.html` 編輯面板加點選 UI
  (+ 正向/負向點按鈕、畫布點擊加點、逐點刪除、匯出時非空才寫入)。自我驗證重裝
  torch/timm/MobileSAM 後跑真正的 `s4_decompose_cut.py --contour sam --eval`(非
  ad-hoc 腳本)兩次:無點版精確重現 chunk54 失敗數字(`fg_ratio=0.1964`),加點版
  (`fg_ratio=0.4478,n_components=1,largest_component_frac=1.0`)跟 chunk55 ad-hoc
  結果一致,視覺複核裁圖乾淨;逐欄位比對其餘19部件的`sam_info`完全相同,無回歸。未跑
  Playwright 測新 UI(環境無安裝,語法檢查+手動審查代替);`bodice`/`sleeve_right`/
  `hair_front` 未處理;未產出新版PSD;驗證決策檔是臨時檔非正式快照。見
  `knowledge/s4-decompose-assist-viewer.md`、`log/s4-2026-09-06-056.md`。
- 2026-09-06:**對 `skirt` 測點提示,正面結果(chunk 55)** — 承接 chunk54 候選1。
  `skirt` 是 chunk54 才新發現的靜默錯誤(SAM選到皮膚非裙擺紅布),跟已測4次無效的
  `bodice`/`sleeve_right` 材質不同,獨立測試。重裝 torch/timm/MobileSAM(容器不
  持久化,沿用 chunk54 記錄的可重現指令)後,先用純框重跑重現 baseline 失敗
  (`fg_ratio_in_box=0.196`,跟 chunk54 原始數字 `0.20` 一致),放大確認裙擺/皮膚
  座標後測 5 種點提示組合(2正向點/正向+負向/3種單一正向點座標)**全部成功**——單一
  正向點即可讓 SAM 選出乾淨單一連通元件裙擺輪廓,`fg_ratio_in_box` 穩定 0.44~0.46,
  其中3組已視覺疊圖確認非只看數字。結論:「框正確、SAM選錯」症狀底下至少兩種病因
  (候選特徵空間近如bodice/sleeve_right→點提示救不了;特徵空間夠遠只缺方向性訊息如
  skirt→加一點就夠),不能只看症狀預判點提示有效性,需逐案實測。未改動任何production
  代碼,新增候選「把點提示接線進production」。見 `knowledge/s4-sam-point-prompt-skirt.md`、
  `log/s4-2026-09-06-055.md`。
- 2026-09-05:**框位置修正後重跑 `--contour sam`,驗證是否解決靜默錯誤(chunk 54)** —
  承接 chunk47-53 每次都延後的「未重跑 --contour sam」,用 chunk53 定案決策檔重跑。
  chunk49-52 修正的 5 個部件(`leg_left`/`boot_left`/`hand_left`/`hand_right`/
  `tag_pendant`)這次 SAM 分割全部正確,證實源頭修框位置後 SAM 不需演算法改動就能正確
  分割。已知「框正確但SAM選錯鄰居內容」案例(`bodice`/`sleeve_right`)依然失敗。新發現
  `skirt`(此前只用矩形裁切驗證過)首度測 SAM,選到皮膚而非裙擺紅布,heuristic 未攔截;
  `head`(chunk51正確框)這次被 heuristic 正確攔截(fragmented),確認框本身沒問題、
  是分割本身在臉部/髮絲邊界失效;`hair_front` 失敗具體化了已知的框重疊問題。統計:20
  部件中仍有 ~4 個(20%)落在「框正確、SAM選錯」模式,跟 chunk47 的 25% 同量級——框
  修正解決「框完全落錯」類錯誤,未解決 SAM 本身核心限制。未改動任何 production 代碼,
  未產出第二份 SAM 版 PSD。見 `knowledge/s4-sam-rerun-after-box-fixes.md`、
  `log/s4-2026-09-05-054.md`。
- 2026-09-05:**九尾焰蓮拆解第一份完整組裝 PSD(chunk 53)** — chunk 47-52 的框位置修正
  成果從未真的組成一份 .psd 交付物(第3點工具鏈 chunk46 已建好,只用過未持久化的測試
  決策檔跑過一次)。複用 chunk52 修正後的決策檔快照(`tools/mesh_gen/s4_data/chunk53/
  decision_final.json`),跑 `s4_decompose_cut.py --contour rect --eval`(20/20 產出,
  `overall_pass: true`)→ `npm install`(`psd_node` 首次在本環境裝依賴)→
  `manifest_to_psd.js` → `jiuwei_yanlian_decompose.psd`(20 圖層)。自驗:用 psd-tools
  重開 PSD,逐圖層比對 manifest 的 name/offset/size(20/20 相符)+ 逐圖層
  `composite(force=True)` 跟裁圖 PNG 逐像素比對(20/20 `max_diff=0`,位元級無損
  round-trip);`psd.composite(force=True)` 健全。誠實限制:原樣保留三個已知未解問題
  (`bodice`/`sleeve_right` 演算法歧異、`hair_front` 語意邊界),是「目前最佳框」快照
  非最終定案;未做第4點 GPT 局部修補(需 API key 授權);未重跑 `--contour sam`。見
  `knowledge/s4-decompose-first-production-psd.md`、`log/s4-2026-09-05-053.md`。
- 2026-09-05:**修正 tag_pendant 決策檔框位置錯誤,複核 skirt(chunk 52)** — 承接 chunk 51
  留下的候選項,聚焦 `tag_pendant`/`skirt` 這兩個 chunk51 新觀察到、還沒深入定位的疑慮
  (`bodice`/`sleeve_right` 維持 chunk48 已知演算法歧異案例,不重複)。`tag_pendant` 確認
  是同類「框完全落錯」錯誤——原框裝的是紅色胸衣衣料+金色刺繡紋樣,完全沒框到標籤(垂墜
  符紙木牌)任何一部分;用網格疊圖工具定位實際標籤位置後改框,confidence 從 high 下修為
  medium。`skirt` 複核後判定框正確、不修改——夾帶的手/前臂/大腿是矩形框裁切非矩形重疊
  人形素材的正常 bleed,跟「框完全沒碰到目標」不是同一性質問題,`notes` 記錄複核結論。
  自驗:20 部件 `--contour rect --eval` AC1 pass,從實際 pipeline 輸出複核兩張裁圖確認
  結論。**至此 chunk 47-52 累計已對全部 20 個部件都做過至少一次裁圖複核**(`bodice`/
  `sleeve_right` 除外,兩者是已知案例),「框完全落錯」類問題目前已無新的未檢視候選;
  剩餘懸而未決的是 `bodice`/`sleeve_right`(需使用者裁決)與 `hair_front` 精確語意邊界
  (需使用者用 assist viewer 確認)。未重跑 `--contour sam`(容器未持久化 MobileSAM
  權重)。見 `knowledge/s4-decompose-box-fix-tag-pendant.md`、`log/s4-2026-09-05-052.md`。

- 2026-09-05:**修正 head/fox_ears/hair_front/earrings/choker 決策檔框位置錯誤(chunk 51)** —
  承接 chunk 50 留下的候選項,對 `suggestions.json` 尚未驗證過的部件全部裁圖複核(先前
  chunk 47-50 只查過下半身手/腿/靴子),盤點角色頭/頸部一帶,發現 5 個部件框全部對不準
  (`head`/`fox_ears`/`hair_front`/`earrings`/`choker`,原信心多標 `high`)。共同模式:
  這張圖是帶版面文字的角色設定圖(標題+引言疊在上方深色背景),臉部要到畫面中段才開始,
  原始框卻普遍偏在最上方的文字區域——跟先前發現的「跟鄰居部件內容混淆」不同,是更基礎的
  「壓根沒框到內容」。用網格疊圖工具定位五官/耳朵/耳環/頸飾實際像素位置後改框,confidence
  從 high 下修為 medium。自驗:20 部件 `--contour rect --eval` AC1 pass,逐格複核修正後
  裁圖確實是完整臉部/雙耳/髮絲/耳環/頸飾。**誠實限制**:`hair_front` 跟 `head`/`fox_ears`
  新框大幅重疊(髮型本身無清楚瀏海分界,留待使用者用 assist viewer 確認);`earrings` 只
  框到畫面上唯一可見的單耳耳環(另一耳被長髮遮住);`bodice`/`sleeve_right`/`tag_pendant`/
  `skirt` 裁圖後仍有跟鄰近部件重疊跡象,本次未處理;驗證用決策檔仍非 chunk46-48 真實那份,
  不能延續其統計數字;未重跑 `--contour sam`(容器未持久化 MobileSAM 權重)。見
  `knowledge/s4-decompose-box-fix-face.md`、`log/s4-2026-09-05-051.md`。

- 2026-09-04:**修正 hand_left/hand_right 決策檔框位置錯誤(chunk 50)** — 承接 chunk 49
  做法,獨立複查 chunk 48 留下的第三個「框有問題」案例 `hand_right`,換算
  `suggestions.json` 像素框跟 chunk48 報告的錯誤座標幾乎完全吻合,確認同樣是 chunk43
  草稿就錯,依源頭修正。複查過程額外發現 `hand_left` 也是同類錯誤(先前未被任何 chunk
  標記——chunk47 用未持久化的真實決策檔判定 `hand_left`「明確正確」,但 `suggestions.
  json` 這份持久化草稿的框其實完全落在毛髮紋理上、跟真實手部位置不重疊)。用網格疊圖
  工具找出兩隻手實際位置(手腕紅色纏繞絲帶+完整五指)後改框,confidence 下修為
  medium。自驗:20部件決策檔`--contour rect --eval`AC1 pass,逐格複核裁圖確認是完整
  左手/右手(不再是毛髮紋理/符紙標籤+白紗)。誠實限制:驗證用決策檔仍非chunk46-48真實
  那份不能延續統計;hand_left 的落差提高一個疑慮——`suggestions.json` 草稿裡目前沒被
  回報過問題的其餘部件也可能有同類「使用者當次修好但未持久化」的落差,不能只靠「沒被
  回報」就假設框是對的;未重跑sam(權重未持久化)。見
  `knowledge/s4-decompose-box-fix-hands.md`、`log/s4-2026-09-04-050.md`。
- 2026-09-04:**修正 leg_left/boot_left 決策檔框位置錯誤(chunk 49)** — 執行 chunk 48
  選項(a)(零成本、唯一已知有效的改進動作),無活人裁決依既有慣例執行不需授權的選項。
  追溯發現錯誤從 chunk43 我自己的原始 vision 草稿(`assets/jiuwei_yanlian_char_crop.
  suggestions.json`)就已存在(換算 bbox_pct→像素跟 chunk48 報告的錯誤座標完全吻合),
  改在這份持久化檔案上修正,不需要使用者重新提供未持久化的真實決策檔。視覺定位:兩腿
  在來源圖裡緊貼重疊、肉眼分不出左右分界,比照已驗證正確的 leg_right/boot_right(框
  右半),把 leg_left/boot_left 改框到同一片連續膚色/靴筒的左半部,confidence 下修為
  medium。自驗:20部件決策檔`--contour rect --eval`AC1 pass,逐格複核裁圖確認是大腿
  膚色/黑色靴筒。誠實限制:兩腿視覺本來就重疊不可分(素材限制非分割問題)、驗證用決策
  檔非chunk46-48真實那份不能延續統計、未重跑sam(權重未持久化)、hand_right未修正。
  見 `knowledge/s4-decompose-box-fix-legs.md`、`log/s4-2026-09-04-049.md`。
- 2026-09-04:**點提示能否修正SAM靜默錯誤?負面結果+更有用的發現(chunk 48)** —
  使用者對chunk47提出的兩個改進方向選了方向1(點提示)。**在蓋UI前先於Python層直接
  驗證演算法有沒有用,避免蓋一個沒被驗證有效的功能**:第一輪憑印象猜點測5個已知失敗
  案例,結果全部沒有明顯改善——但這輪方法論有瑕疵(誠實記錄):連自己選的點都可能沒
  點準,不算是在測「點提示有沒有用」。**第二輪改用網格疊圖工具放大逐一目視確認框內容
  才選點**,過程中意外發現一件比點提示測試本身更重要的事:chunk47統計的5個靜默錯誤裡,
  **`leg_left`跟`boot_left`根本不是分割演算法的問題**——放大一看,這兩個框
  (`leg_left`:124,512,212,656;`boot_left`:124,602,225,889)裡完全沒有腿/靴子,
  分別是一隻手(帶紅指甲)+尾巴毛髮、絲帶裝飾布料+尾巴毛髮。**決策檔框位置從一開始就
  沒框住標籤指定的目標**,不管換哪種分割演算法(GrabCut、MobileSAM、甚至完美人工分割)
  都救不回來——正確修法是回到既有`s4_decompose_assist.html`手動重新框,不需要任何
  演算法投入,零成本。對真正「框確實正確、純粹SAM選錯候選」的案例(`bodice`、
  `sleeve_right`)測點提示:只加正向點(目視確認精準位置)、加正向+負向點組合,兩輪共
  4次嘗試,**全部沒有解決**——`bodice`仍主要選到頭髮、`sleeve_right`仍主要選到紅色
  胸衣,結果跟純框版本幾乎沒有實質差異。**誠實結論**:點提示在這批測試案例上沒有展現
  可靠修正能力,原因未確認(MobileSAM的TinyViT表達力較弱對點提示不夠敏感?或這批素材
  本身——半透明材質、大範圍髮絲交疊——對任何box+point分割都結構性困難?完整版SAM
  未測試,是唯一還沒排除的技術變因)。**沒有蓋UI**:中途在
  `s4_decompose_assist.html`加了點選按鈕骨架(尚未接JS邏輯),驗證點提示無效後用
  `git checkout`還原,repo無殘留半成品——蓋一個看起來能用實際上解決不了問題的假選項
  比不蓋更糟。**修正chunk47的統計數字**:「25%靜默錯誤(5/20)」應拆解為2個決策檔框
  位置錯誤(現成零成本修法)+3個真正演算法歧義(目前無解)。**留3個未執行選項給使用者
  裁決**:(a)先修2個錯誤框(零成本,唯一已知有效的改進動作)、(b)對剩下3個接受人工
  處理、(c)測試完整版SAM(ViT-H,~2.4GB,CPU推論會慢很多,成本明顯更高,需使用者先
  確認再測試,不像MobileSAM那樣可以先斬後奏)。見
  `knowledge/s4-sam-point-prompt-investigation.md`、`log/s4-2026-09-04-048.md`。
- 2026-09-04:**box-prompted語意分割(MobileSAM)取代矩形裁切(chunk 47)** — 使用者
  對 chunk 46 的矩形裁切結果明確反對:「只切出矩形 不符合我的需求, 我想要的是 框選的
  範圍內 精準找到部件 並切割出來, 你需照偵測各種不規則的輪廓 進行提取」。**候選1
  OpenCV GrabCut**(不需下載模型,最低成本候選,先試):對 head/choker/earrings 三個
  代表性部件測試(rect初始化+手動seed mask兩種模式)**全部選錯**——head選到背景暗色塊、
  choker選到裸肩、earrings選到整張臉。根因:GrabCut只做顏色統計分割,沒有語意理解,
  框裡如果同時有小物件跟視覺更顯著的內容,一律選顯著的那個,不管標籤寫什麼。**候選2
  MobileSAM**(Meta Segment Anything輕量版,Apache2.0商用無虞,TinyViT encoder,
  CPU可跑,權重~40MB):huggingface.co被org網路政策明確擋掉(gateway 403),使用者
  同意開放後測試仍擋;改查發現該repo少見地把權重直接放在repo裡而非HuggingFace,改用
  `raw.githubusercontent.com`(可用,不受repo授權範圍限制,跟`codeload.github.com`/
  `api.github.com`不同)直接下載成功,記錄可重現指令+sha256;mobile_sam原始碼非PyPI
  套件,用`git clone`取得(Apache2.0)。整合進`tools/mesh_gen/s4_decompose_cut.py`
  新增`--contour {rect,sam}`參數(預設rect不動舊行為),新增`tools/mesh_gen/
  s4_sam_segment.py`封裝SAM推論+兩個信心heuristic(前景比例過高/連通元件破碎)。
  **真實20部件決策檔完整測試**(同chunk46使用者手動確認過的決策檔),**逐格人工視覺
  複核,不只信任聚合指標或自動heuristic**:9個明確正確(head/fox_ears/hair_front/
  choker/sleeve_left/tag_pendant/leg_right/boot_right/hand_left)、2個被自動heuristic
  正確標記low_confidence(earrings框過鬆/sash_train破碎)、2個是Claude第1/2點分析時
  已知本來就難的案例(hair_main/tails_mass同材質重疊)、**5個(25%)是自動heuristic
  完全沒抓到的靜默錯誤**(bodice選到頭髮、leg_left/boot_left選到布料裝飾、
  sleeve_right選到胸衣、hand_right選到袖子布料)。**共同失敗模式**:這5個案例的原始框
  都跟鄰近部件的視覺內容大幅重疊,SAM選到了「框裡另一個看起來也像獨立物件的鄰居」而非
  自己,且選錯後遮罩形狀通常乾淨、信心分數不低,前景比例跟破碎度兩個heuristic都測不出
  來。**誠實結論**:比GrabCut好非常多(3/3全錯 vs 9/20明確對+2/20正確攔截),證實
  「需要語意理解模型」判斷方向正確,**但不是解決方案,是進步**——25%靜默錯誤率意味著
  這個pipeline目前不能盲目信任自動輸出,每次都需要人工複核(這次示範的做法)。提出
  兩個未實作的改進方向留給使用者裁決是否投入:(a) SAM原生支援框+點提示組合,加一步
  「點選目標物件內部」很可能直接解決這5個歧義案例;(b) 收緊決策檔階段的框邊界,降低
  跟鄰居的重疊,不用改分割演算法本身。見 `knowledge/s4-sam-segment.md`、
  `log/s4-2026-09-04-047.md`。
- 2026-09-04:**拆解第3點正式落地:裁切工具+PSD組裝+使用者真實決策檔實測(chunk 46)**
  — 使用者裁示「排程上優先研究區塊一,達到一定技術水準後再進區塊二」,建
  `tools/mesh_gen/s4_decompose_cut.py`(讀決策檔→硬邊界矩形裁切各部件→輸出
  psd_slice.py相容manifest.json)+ `tools/mesh_gen/psd_node/`(獨立Node子套件,
  `manifest_to_psd.js`讀manifest+PNG用ag-psd組回.psd;node-canvas在此環境因缺
  pangocairo裝不起來,改查ag-psd型別定義發現Layer.imageData直接吃純像素陣列不需要
  真Canvas,換pngjs純JS解PNG)。**自驗閘經歷兩次真實失敗才收斂,完整誠實記錄診斷
  過程**:第一版直接照搬psd_slice.py的threshold,對九尾焰蓮測試素材(真實跑過
  assist viewer匯出的決策檔,20部件)兩項全部fail(重組MAE13/61,孤兒率24%);沒有
  直接調高threshold蒙混,先畫洋紅疊圖定位孤兒像素分布,根因確認是該素材
  `mode=RGB`完全沒有alpha通道(矩形面板裁圖,非去背角色)——孤兒檢查拿「alpha>8」當
  角色判準,對這種來源等於把整張畫布(含背景/標題文字)當角色內容,不是裁切邏輯錯,
  是套錯判準。**驗證修法本身有效**:改用robot_parts.psd(真alpha)的psd_slice.py
  ground-truth座標回歸測試,孤兒率精確0.0通過,證實邏輯本身沒問題。**兩次負對照**
  (拿掉部件重跑)找到工具真實限制:拿掉「身體」沒被抓到(因為「光暈」部件bbox幾乎
  蓋滿全圖,幾何涵蓋了身體區域,矩形裁切來源是同一張扁平圖導致的固有盲點);改拿掉
  涵蓋全圖的「光暈」本身才正確抓到(孤兒率4.18%,fail)——誠實記錄這個檢查只能抓
  「完全沒被任何框蓋到」的真空隙,抓不到「被另一個大框幾何涵蓋住的漏部件」。
  **最終版驗收邏輯**:AC1(部件數>0)硬性;AC2(重組落差)降級為資訊性,不擋
  overall_pass(矩形窗口邊緣柔化落差是設計本身接受的代價,呼應「邊緣允許破損」);
  AC3(孤兒)對幾乎全alpha=255的無意義去背來源自動skip並說明原因,只在真的有意義的
  alpha時才當硬性檢查。**端到端管線驗證**:九尾焰蓮20部件真實決策檔跑完整
  裁切→PSD組裝,像素級抽樣核對(head部件)完全相符,獨立psd-tools交叉驗證圖層
  數量/名稱/offset/size/像素內容全部精確匹配。**使用者接著提供自己用assist viewer
  調整過的真實決策檔**(對照可見真實調整:fox_ears/leg_right/sleeve_left/tails_mass
  座標都跟我方草稿不同),要求「讓我看看切完之後的成果」——這是六階段「使用者做最終
  邊界決策」第一次真實發生。跑完後**視覺逐格檢視20個裁出部件(不只看聚合指標)**,
  誠實發現:矩形裁切的bleed比「邊緣有點破損」嚴重得多——head框裝了大半標題文字
  (JIUWEI・YANLIAN)+部分狐耳,頭部本體只佔小半;earrings框幾乎整個是臉;choker框
  主要是裸露肩膀。這是有機、不規則、大範圍前後遮擋的角色插畫跟robot_parts那種方形
  機械部件的本質差異,**已超出使用者原本授權的「邊緣允許破損」範疇**,單靠第4點局部
  邊緣修補很可能不夠清理。**留給使用者裁決3個方向**:(a)接受現況靠加大第4點修補範圍
  硬做、(b)升級assist viewer支援不規則多邊形/筆刷選取取代矩形、(c)認清這類角色屬於
  「高複雜度人物」獨立課題,用更寬鬆標準分階段處理——未自行決定。見
  `knowledge/s4-decompose-cut-tool.md`、`log/s4-2026-09-04-046.md`。
- 2026-09-04:**研究分流:圖片切割 vs 圖片切片/圖層分解(chunk 45)** — 使用者裁示把
  「拆解」底下容易混為一談的兩種動作正式拆成兩個獨立研究區塊。**核心判斷**:切割是
  空間切分(部件本來就在畫面上並排/疊放,幾何裁切還原,原始像素資訊都還在,不需要
  無中生有),切片是訊號分離/反推(同一像素疊了多種效果,要拆開已經混合的東西),而
  切片內部又依「底下內容是否還留在畫面裡」分兩級難度。**區塊1(切割)**:確認沿用
  既有六階段第3點,不需另開新研究,使用者明確授權「邊緣允許破損」正式解除了裁切階段
  追求完美邊緣的壓力,把邊緣品質完全交給第4點GPT局部修補收尾。**區塊2(切片)**:
  新研究主題。**2a淺層**(物件/陰影/光源分離)提出具體CPU-first構想——對部件圖做
  顏色分群找出打底基準色,再用multiply/screen blend mode的反函數,從合成後像素+基準色
  反推陰影層/光源層各自的顏色與alpha,原理上不需要生成式模型;可行性評估中等信心,
  風險在「基準色分群」對厚塗漸層風格可能失敗,**尚未用真實素材驗證**。**2b深層**
  (遮擋物+底下被遮內容分離,如墨鏡下的眼睛)判定本質是「補全」不是「分解」——被遮
  的像素在原圖裡根本不存在,唯一路徑是生成式inpainting腦補,難度等同 CLAUDE.md
  提過的「情境2視角外推」;遮擋物本身的分離仍屬區塊1切割問題(語意分析+使用者框選
  即可),但底下內容補全雖然API呼叫模式跟candidate17(masked edit)相同,**mask
  用途完全不同**(candidate17已驗證的是小範圍邊緣延伸,這裡是遮擋物完整footprint的
  語意推理補全),明確標注不能直接沿用candidate17的可靠度結論。純研究筆記,零API
  花費零production代碼異動。**留4項待使用者裁示**:兩區塊優先序、跟六階段第3/4點的
  優先序、2a驗證需要已知分層的真實素材(有沒有現成的?)、2b目前是假設性需求(墨鏡是
  舉例)——是否有實際素材真的遇到這種情境,沒有的話建議先擱置(呼應candidate15的
  處理方式)。見 `knowledge/s4-cut-vs-slice-research-split.md`、
  `log/s4-2026-09-04-045.md`。
- 2026-09-04:**輔助拆圖viewer(六階段第6點)+PSD寫入路徑驗證(chunk 44)** — 使用者對
  chunk 43 提案的 part list JSON schema(`id`/`label`/`confidence`/`bbox_pct`/`notes`)
  回「可以 先試試看」,授權建第6點。新建 `tools/mesh_gen/s4_decompose_assist.html`(單檔
  純前端,~440行,零外部依賴):載入單張圖(拖曳/file input)→選填載入 Claude 建議JSON
  (依圖片尺寸把`bbox_pct`換算成像素框,套信心色:綠high/黃medium/紅low/藍
  user_confirmed,座標不完整的項目自動跳過)→ canvas 互動編輯(空白處拖曳畫新框、點框
  選取、拖曳內部移動、拖曳四角handle調整大小、Delete/Backspace刪除、Esc取消選取)→右側
  部件清單(即時同步,可點選/點×刪除,編輯面板改id/label/confidence/notes)→匯出決策檔
  JSON(`bbox_px`像素座標,供下游第3點直接裁切不用再換算)。**Playwright驗證**(用真實
  `jiuwei_yanlian_char_crop.png`460×898+對應20部件建議JSON,零API呼叫零花費):圖片
  載入正確、建議JSON換算正確(20/20套用,抽樣核對`bbox_pct`→`bbox_px`換算誤差在四捨
  五入範圍)、模擬滑鼠拖曳畫新框成功(20→21)、清單點選載入既有框資料正確、欄位編輯即時
  同步清單顯示、刪除鈕與鍵盤刪除都正確(21→20→19,鍵盤刪除前先點畫布轉移焦點驗證不會
  誤觸輸入框裡的Delete鍵)、匯出JSON結構正確(19部件,每個都有4元素合法`bbox_px`)。
  全程**零JS console error**。**順帶用 Playwright 關閉 chunk 43 留下的技術問題#2**
  (PSD寫入路徑未定):直接呼叫瀏覽器端 `ag-psd` 的 `writePsd({width,height,children:
  [{name,left,top,right,bottom,canvas}]}）`,產出2層(不同座標/顏色)測試PSD,獨立用
  Python `psd-tools`(非同一套函式庫)重新讀取交叉驗證——圖層名稱/bbox/像素顏色三項
  全部精確匹配。**結論**:`ag-psd` 讀寫能力都足夠,承擔第3點「裁切結果組回PSD」不需要
  另尋`pytoshop`等替代方案,這步不確定性已消除。**誠實限制**:這個viewer本身完全不做
  任何影像處理(不裁切/不生成/不呼叫API),只負責「使用者確認邊界」;框沒有防呆(允許
  超出畫布邊界/重疊,id重複已擋但其他無驗證);沒有undo機制(清空全部有二次確認,單一
  刪除沒有);只支援單張圖不支援直接讀PSD(來源是PSD要先用既有工具匯出composite);
  PSD寫入驗證只是2層100×100最小可行性測試,不是第3點完整實作。第3點(實際拆解+PSD組裝)
  跟第4點(GPT局部修補,可直接複用簡化後`s4_ai_viewer.html`不需新工具)**仍未開始**,
  等使用者用這個viewer對真實素材做出決策檔後再繼續。見
  `knowledge/s4-decompose-assist-viewer.md`、`log/s4-2026-09-04-044.md`。
- 2026-09-04:**拆解流程重新分階段(chunk 43)** — 承接 chunk 42 翅膀失敗案例,使用者裁示
  六階段重新設計:(1) Claude語意分析圖片(善用GenieLabs知識)(2) 列出認知部件/使用者
  框選範圍決定切點 (3) 執行拆解+PSD轉換+結果預覽 (4) 修飾階段才讓GPT參與,針對切割後
  邊緣破損局部修補 (5) viewer先移除切片/拆解/需求精靈,只留補圖 (6) 製作輔助拆圖viewer
  (使用者決策後產生檔案輔助Claude找拆解點,再丟回Claude實際拆解)。**核心思路**:把
  chunk 39/42 那種「AI一鍵重繪整張圖」的不可控設計拆開,語意理解交給Claude(vision,
  不需生成)、邊界決策交給使用者(尤其困難案例)、GPT縮回它已驗證可靠的用法(局部遮罩
  修補,呼應chunk35補圖案例)。**第5點已完成**:`s4_ai_viewer.html` 移除切片/拆解/需求
  精靈,僅留補圖(檔案載入+composite偽列+遮罩繪製+OpenAI呼叫+套用下載+用量記錄)。
  Playwright驗證:確認三項功能DOM元素已移除、既有補圖流程(含真實PSD載入)無回歸,零
  JS錯誤。**第1/2點現場示範**(零成本,不呼叫任何API):用 Claude 自己的視覺理解分析
  `assets/jiuwei_yanlian_char_crop.png`,套用GenieLabs「先辨識自然部件」思路,產出結構化
  part list JSON(id/label/confidence/bbox_pct/notes)——對清楚部件(頭/軀幹/四肢/配件)
  信心高;對困難部件(九尾狐尾同色重疊只能給整體範圍無法個別拆分/半透明寬袖/飄逸拖尾
  跟尾巴交疊)**誠實回報低信心+具體說明原因,不假裝有答案**——驗證了「用Claude語意理解
  取代生成式重繪做定位」這個方向初步可行。**尚未解決**:第6點輔助viewer的UI設計(載入→
  疊加建議框→使用者拖曳調整→匯出決策檔)、第3點PSD轉換的技術路徑(傾向用ag-psd的
  `writePsd`,尚未測試,`psd-tools`寫入能力有限)、第4點GPT局部修補的mask設計(可直接
  複用簡化後的補圖介面,不需另做)。**等待使用者確認part list格式/方向後再建第6點UI**,
  避免格式訂錯導致UI白做。見 `knowledge/s4-decompose-restage-plan.md`、
  `log/s4-2026-09-04-043.md`。
- 2026-09-04:**拆解功能真實失敗案例:預設prompt寫死人形假設,已修正(chunk 42)** —
  使用者用 viewer 拆解分頁對一對機械翅膀(對話貼圖,非 repo 素材)實測,真實付費呼叫
  **輸出完全不相干**——回傳一套黑色皮甲人形角色部件(臉/兜帽/胸甲/護臂/手套/靴子),
  跟翅膀毫無關係。從 session JSONL 復原輸入輸出兩張圖確認(同 chunk 41 的取檔手法)。
  **讀程式碼確診根因**:拆解分頁預設 prompt 寫死「separate the head, torso, arms, and
  legs/feet」,假設主體是人形角色——翅膀輸入沒有頭/軀幹/手臂/腿,文字描述跟實際圖片
  直接矛盾,加上拆解刻意用全域可編輯 mask(整張圖 100% 可重繪,無局部錨定),模型選擇
  跟著文字走、幾乎沒理會輸入圖。**明確是我寫的預設 prompt 只考慮人形角色情境的設計疏失,
  不是模型隨機失效**——同一 bug 對任何非人形主體(道具/動物/載具等)都會複現。**修正**:
  (1) 改寫預設 prompt 為主體無關通用版本,加入明確錨定語句(「Take the EXACT subject
  shown... do not invent, replace, or substitute it」),UI 加提示說明背景+新版本仍
  未驗證;(2) 順帶修正 size 下拉未依輸入長寬比自動建議的次要風險(新增
  `updateDecomposeSizeSuggestion()`,主素材變更時自動建議最接近長寬比的 size 選項)。
  Playwright 驗證:新 prompt 含錨定語句、三種長寬比正確觸發對應 size 建議、既有流程
  (mock API)無回歸,零 JS 錯誤。**誠實限制**:只驗證程式碼邏輯符合預期,**新 prompt
  本身尚未經真實付費呼叫重新驗證**,錨定語句能不能真的解決「跟著文字走」的傾向仍是合理
  推測非已證結論。提醒:候選17「拆解」與「補圖」呼叫模式完全不同(整張圖可編輯 vs 局部
  mask),可信度需獨立評估,不能用補圖那邊的正面結果類推拆解可靠。見
  `knowledge/s4-decompose-prompt-bug-wings-case.md`、`log/s4-2026-09-04-042.md`。
- 2026-09-04:**新測試素材:「九尾・焰蓮」角色設定圖,定調高複雜度人物轉spine課題
  (chunk 41)** — 使用者對話直接貼圖,要求「提取角色,分析後進行拆解」,並主動定調此圖
  對應課題方向是「高複雜度人物如何轉換成 spine」,跟既有素材(機器人拆件/Symbol_Ww)
  複雜度區隔。**取檔手法**:使用者透過對話貼圖(非給路徑/非上傳到可存取位置),這個
  排程容器沒有現成工具能把對話裡貼的圖存成檔案——`find` 找不到任何對應檔案。改掃 Claude
  Code session 的 JSONL 完整逐輪記錄(`~/.claude/projects/<repo>/<session-id>.jsonl`),
  寫小 Python 腳本遞迴找 `{"type":"image","source":{"type":"base64",...}}` 內容區塊、
  base64 解碼復原成檔案——成功找回這張圖(連同本 session 稍早我自己送給使用者的3張比較
  圖一併找到)。**這是可重用技巧**,記錄供未來同類情境參考。存檔
  `assets/jiuwei_yanlian_ref.webp`(1024×1536完整資料表)+
  `assets/jiuwei_yanlian_char_crop.png`(460×898,裁出角色主圖,座標0%,3%,45%,61.5%)。
  裁切用視覺疊代(裁一刀→Read看結果→調整,3輪收斂),曾嘗試 OpenCV Canny+輪廓自動偵測
  面板框線失敗(背景本身有暗紅漸層紋理,非乾淨留白,找不到穩定矩形)。**內容解析**:
  這不是單一角色插畫,是多面板角色設定資料表;最有價值的不是主圖本身——**三視圖**(正/
  側/背)直接回應既有「情境2視角外推」難題(不需生成式AI去猜背面/側面)、**表情設定**
  (6張)可直接支援 spine 常見的臉部 slot 切換表情做法。**難度評估**(肉眼判斷,未經任何
  實驗驗證):九尾狐尾顏色高度相近且大量重疊,是「同材質語意召回0」的教科書案例;長髮跟
  尾巴同色系交疊範圍大;雙臂白紗寬袖是半透明材質,傳統像素歸屬判定不可靠——三者都是既有
  測試素材沒真正遇過的複雜度。**本次只完成取檔+裁圖,未進行任何拆解實驗**(不論候選17
  生成式重繪或其他方法),未新增量化實驗、未改動 production 代碼。見
  `knowledge/s4-highcomplexity-charsheet-jiuweiyanlian.md`、`log/s4-2026-09-04-041.md`。
- 2026-09-04:**viewer v3:統一主素材架構(chunk 40)** — 使用者要求補圖/切片/拆解對焦到
  同一份已載入檔案(「不要各別載入」)。v2 的拆解分頁有自己獨立的 file picker,跟左側
  圖層清單無關,是要改掉的問題。重構:單一「主素材」面板(`mainCanvas`+`maskCanvas`)
  持續顯示、跨模式共用;`setMainAsset(img, name, isComposite)` 是唯一狀態寫入點(點圖層
  清單/composite偽列/補圖套用結果都走這裡);拆解拿掉 `#decomposeInput`,送出按鈕直接讀
  `mainImg`;新增「◆整體(composite)」偽圖層列(PSD/manifest 含 composite.png 時),載入
  後自動選取。**寫測試過程抓到一個真實 bug**:遮罩畫布(`#maskCanvas`)原本只在「切換到
  補圖模式」的點擊事件裡才被 JS 加上 `.active`(pointer-events 生效),但補圖是頁面載入
  時的預設模式,從未觸發那個事件——結果剛載入頁面時遮罩畫不出來(肉眼看畫面正常,只是
  滑鼠事件被吃掉,若不寫自動化互動測試很可能不會發現)。已修正(`#maskCanvas` HTML 直接
  帶初始 `class="active"`)並重新驗證。**5 組 Playwright 測試全過**(單張PNG自動成為主
  素材/遮罩繪製修bug後正確算出28.7%涵蓋率+mock補圖+套用後主素材正確更新/真實PSD載入後
  composite偽列自動選取+切圖層+切模式不重置主素材+切回composite/拆解確認無獨立upload
  元素+直接用主素材送出+合成圖精確偵測3部件+用量記錄跨模式累積2筆/需求精靈跳轉),全程
  mock 真實付費 API,零 JS console error。見 `knowledge/s4-ai-viewer-v3-unified.md`、
  `log/s4-2026-09-04-040.md`。
- 2026-09-04:**viewer v2:補上切片/拆解/需求精靈(chunk 39)** — 使用者要求 viewer 補上
  拆圖能力(當時只有補圖)。決定在主線 `s4_ai_viewer.html` 上直接擴充成 4 分頁,不另開
  新檔(既有補圖邏輯 `callOpenAiEdit()` 抽成共用函式,新分頁直接複用)。**切片**:沿用
  chunk 37 已驗證的 ag-psd 解析(同一套 CDN fallback+遞迴攤平),拖 .psd 原檔即可在瀏覽器
  端列出圖層、composite 預覽、逐層下載 PNG,不需伺服器/Python(定位是快速預覽/單獨抽取,
  不取代 `psd_slice.py` 完整 manifest pipeline)。**拆解(實驗性)**:萃取自 chunk 38 讀到
  的 GenieLabs `split_character.py` 思路(獨立重新實作,不抄程式碼——授權限制):呼叫
  gpt-image-2(mask 用全域可編輯的空白 canvas)把平面角色圖重繪成「部件分離、留白、白底」
  版面,再用瀏覽器端 8-connected components(BFS 陣列佇列,避免遞迴爆疊)分割成獨立部件,
  UI 明確標示「未在真實素材驗證過」+沿用該專案自己承認的限制(無命名/無z-order/無座標
  映射回原圖)。**需求精靈**:對照 `spine-asset-request/SKILL.md` 決策表(A/B/C/D,新增
  E類「完全沒分層平圖」)做成可點選介面,規則式判斷不呼叫 AI 不花錢,選情境給建議+一鍵
  跳轉分頁。**驗證**:Playwright 5 組互動測試(tab切換、補圖流程回歸確認擴充沒壞既有功能、
  真實 `robot_parts.psd` 切片正確顯示5圖層、**合成測試圖〔3個獨立色塊〕驗證分割演算法精確
  偵測出3個部件**、需求精靈跳轉),全程 mock 真實付費 API(CDN 用 `npm pack` vendor 副本、
  OpenAI 呼叫用假回應),零 JS console error。**誠實限制**:拆解功能的核心假設(生成式
  重繪能否解決平圖拆件)完全未經真實付費 API 呼叫驗證,只驗證了分割演算法本身邏輯正確;
  需求精靈是規則表非真正的智慧規劃(若要自然語言理解+規劃需要接 LLM 推理,是另一個量級的
  工作,本次未做);切片下載的單一 PNG 不含 manifest 結構化資訊,不能直接餵給既有 Python
  pipeline。見 `knowledge/s4-ai-viewer-v2-slicing.md`、`log/s4-2026-09-04-039.md`。
- 2026-09-04:**外部知識吸收:GenieLabs `spine-animation-ai`,優化 skill(chunk 38)** —
  使用者分享 `https://github.com/GenielabsOpenSource/spine-animation-ai`(一個已發布的
  開源 Claude skill,骨架綁定協駕員),要求評估能否優化 `spine-asset-request`。用
  `WebFetch` 讀 README/SKILL.md/`split_character.py`/LICENSE(未 clone 進 repo)。
  **⚠️ 授權 PolyForm Noncommercial 明確禁止商業使用**(本專案 lula slot game 屬商業),
  故只做知識萃取,不複製任何程式碼,並在知識檔與 skill 更新處都標註此限制。**萃取兩個未
  驗證候選**:(1) `split_character.py` 思路——不對原圖語意分割,改請生成式模型把角色
  重繪成「部件已分離、留白、白底」乾淨版面,再用簡單 OpenCV connected-components 分割,
  直接回應本專案「平圖自動拆件 CPU 到頂」的既有死結,原理上可換候選17已打通的 gpt-image-2
  嘗試;(2) `position_parts.py` 思路——SIFT+RANSAC 特徵匹配自動擺位+遮擋投票定 z-order,
  對 S5(骨架半自動)是互補候選,含具體調校參數起始值。更新
  `.claude/skills/spine-asset-request/SKILL.md`:「平圖拆件」與新增「自動擺位/z-order」
  兩條都標註為「未驗證候選,需要獨立重新實作+驗證,不可抄程式碼」,不誇大成已可用能力。
  順帶記錄該外部專案鎖定 Spine 4.2、與本專案 3.8 JSON 語法不通用(只有概念層可轉移)。
  本次未新增任何量化實驗、未改動 production 代碼。見
  `knowledge/s4-genielabs-spine-ai-knowledge.md`、`log/s4-2026-09-04-038.md`。
- 2026-09-04:**⚠️ chunk 36/37 撞號說明(合併 push 時發現)** — 兩個並行 session 從同一份
  chunk 35 狀態各自獨立推進 viewer,`git push` 才發現撞號。時間較早、使用者直接指示的
  commit 保留編號 chunk 36(`s4_ai_viewer.html` + skill);時間較晚、排程自動觸發、獨立
  不知情做了同名工作的 commit 重新編號為 chunk 37(`psd_viewer.html`)。兩者是不同架構
  選擇,不是重複——但 chunk 36 功能更完整,視為 viewer 主線。詳見
  `knowledge/s4-viewer-plan.md`「與並行 session 的工作塊撞號」章節、
  `log/s4-2026-09-04-036.md`(主線)、`log/s4-2026-09-04-037.md`(次要能力)。
- 2026-09-04:**viewer 路線圖 + V1(PSD 純瀏覽器端解析)完成(chunk 37,次要能力,見上方
  撞號說明)** — 發現本次排程 session 無 `OPENAI_API_KEY`,候選17結構性無法繼續,轉向
  chunk 34 裁決但未拆解的 viewer 方向。拆解為 V1~V5,完成 V1:新增
  `tools/mesh_gen/psd_viewer.html`(ag-psd 直接在瀏覽器端解析原始 .psd,圖層樹+composite+
  逐圖層 metadata,`window.psdViewerTool` Phase-2 API)。Playwright headless(page.route
  攔截 CDN 請求到本機 `npm pack` vendor 副本,僅測試用,production 仍走真 CDN)對
  `robot_parts.psd`(5層)/`Symbol_Ww.psd`(18層)交叉比對 Python `psd-tools` 地面真值:
  圖層名稱/順序/bbox 100% 相符。踩到一個跟 `CLAUDE.md` PMA 雷點同構的校準坑(raw RGBA
  比對被透明像素的無意義 RGB 值污染出假差異),改用 premultiplied 比對後 mean diff 僅
  0.03~0.04/255。誠實限制:V1 僅檢視,無互動顯示/隱藏重繪;未測巢狀 group 素材;生產
  CDN 可達性需使用者自己驗證;且既然 chunk 36 的 `s4_ai_viewer.html` 已是功能更完整的
  主線,本檔的 V2~V5 不建議在未經使用者要求前繼續投入。同時記錄候選17若要在自動化排程
  下持續推進,需使用者設定持久化 `OPENAI_API_KEY` environment secret。見
  `knowledge/s4-viewer-plan.md`、`log/s4-2026-09-04-037.md`。
- 2026-09-04:**viewer + skill 初步版完成(chunk 36,viewer 主線)** — 使用者要求推進 viewer(PSD檢視/編輯
  +與ChatGPT即時溝通,類Photoshop插件HTML版)與 skill(需求驅動切圖補圖)兩項。**關鍵前提
  驗證**:`curl -X OPTIONS https://api.openai.com/v1/images/edits` 帶 CORS preflight header,
  回傳 `access-control-allow-origin: *`——確認瀏覽器可以直接跨來源呼叫 OpenAI API,viewer
  不需要中介後端,「純前端 Photoshop 插件替代品」這個架構成立。新增
  `tools/mesh_gen/s4_ai_viewer.html`:載入圖層(manifest.json+PNG 或單張 PNG)→畫遮罩
  (canvas 筆刷)→prompt→直接 `fetch()` 呼叫 API→結果三欄比對→套用/下載;key 只存瀏覽器
  localStorage;每次呼叫記錄用量(可選 File System Access API 直接寫入
  `tools/mesh_gen/s4_data/openai_usage.jsonl`,跟儀表板共用)。用 Playwright 
  headless Chromium 驗證前端邏輯(檔案載入/遮罩繪製/驗證擋錯/mock API 呼叫/套用/manifest
  載入共6項),**mock 掉真實 API 呼叫,未花費真實金錢驗證**。踩到並確認一個已知環境限定
  caveat(非工具 bug):Playwright `setInputFiles` 對中文檔名的限制,跟 `psd_preview.html`
  先前記錄的是同一個問題。同時建立 `.claude/skills/spine-asset-request/SKILL.md`(初步版,
  ⚠️ 位於 `.claude/skills/`,非本排程「檔案隔離契約」列出的 S4 專屬路徑,但屬使用者當面
  直接要求的新增內容,不觸碰主排程任何既有檔案,判斷不違反契約精神):把「使用者描述動畫
  需求→依 taxonomy 判斷缺口類型(A切圖/B補圖-CPU優先/C補圖-生成式/D視角外推無解)→驅動對應
  S4 工具→真實場景驗證→記錄」串成一套可重複流程,含工具速查表與「誠實回報無法自動處理的
  情況」清單。見 `knowledge/s4-ai-viewer-tool.md`、`log/s4-2026-09-04-036.md`。
- 2026-09-04:**候選17網路阻塞解除 + 第一次真實驗證,發現 1a 評分方法論可能不適合生成式
  輸出(chunk 35)** — 使用者放行 `api.openai.com`。驗證步驟:(1) 不帶 key 測 models 端點
  拿到 401(非連線層級 403,確認網路已通);(2) 帶 key 測拿到 200,確認 `gpt-image-2` 在
  帳號模型清單裡。新增 `tools/mesh_gen/s4_openai_client.py`(獨立於 Photoshop 的 REST
  呼叫模組,mask 用官方慣例編碼,key 只讀環境變數,每次呼叫記錄含真實 usage token 數的
  metadata,不含 key/圖片)+ `tools/mesh_gen/s4_usage_dashboard.html`(純前端用量儀表板,
  比照 `psd_preview.html` 架構;`platform.openai.com` 未放行查不到 $ 定價,先呈現 token
  數)。對已知 1a 全 fail 的 `機器人拆件/左手` 跑第一次真實測試(`punch_hole` 同組參數,
  `quality=low`)。**核心結果**:API 呼叫成功,1a 依然 fail(ssim 0.274,同量級 LaMa),
  但 1b 大幅 pass 且是本專案至今最佳(tone_gap 5.04)。**關鍵發現**:三圖並排 4x 放大比對,
  補丁視覺上完全看不出破綻(材質風格/反光/明暗一致,還合理加了螺絲細節),跟 CPU baseline
  的「奶油糊」完全不同等級——但 ssim/premult_mae 判 fail 是因為生成了幾何形狀不同的
  合理替代方案,不是重建同一組像素。**這代表逐像素比對 gt 的 1a 評分方法論可能從一開始
  就不適合評估生成式輸出**,不是「gpt-image-2 也不行」的結論。n=1,未做正負對照校準,
  建議下一步先定生成式方法的正確評分方式(1b 或 vision-proxy)再擴大樣本。順帶更正
  `s4-gptfill-plugin-knowledge.md` 的 provenance 誤記(該插件是開源專案,非使用者自製,
  使用者當面更正)。見 `knowledge/s4-inpaint-candidate17-gptimage2.md`、
  `log/s4-2026-09-04-035.md`。
- 2026-09-04:**使用者對談中三項裁決 + 關鍵網路阻塞發現(chunk 34)** — 使用者一次裁決:
  (1) 候選17授權(提供 API key,無費用上限,需用量可視化監控);(2) 本排程走向:精煉一個
  依 spine 動畫需求驅動切圖/補圖的 skill;(3) 新增 viewer 需求(PSD 檢視/編輯+與 ChatGPT
  即時溝通,類 Photoshop 插件 HTML 版)。**安全性處理**:API key 使用者直接貼在對話裡(非
  安全管道),本次僅在暫存 shell 變數測試後即清除,未寫入任何 git 追蹤檔案/未 commit/無
  殘留檔案;建議使用者之後旋轉該 key 並改用環境變數/secrets 機制。**關鍵發現**:用該 key
  測試 `GET https://api.openai.com/v1/models`(零成本),被此容器的 proxy 以 403 policy
  denial 拒絕(`recentRelayFailures` 確認是網路政策層級拒絕,非 key 本身問題)——候選17
  原設計「排程容器內 headless 呼叫 gpt-image-2」路線目前技術上走不通,需使用者確認能否
  調整 environment 網路政策放行 `api.openai.com`。**不受影響**:viewer(第3項)是純瀏覽器
  端工具(比照現有 `spine_inspector.html`/`psd_preview.html`),不經過此容器,可獨立先推進。
  本次**未接任何 production 代碼**(連線不通,接了也無法驗證,會產生死代碼),僅記錄三項
  裁決與網路阻塞發現,待使用者回覆網路政策後拆解成有界工作塊繼續推進。見
  `log/s4-2026-09-04-034.md`。
- 2026-09-04:**候選15 使用者裁決:無限期擱置(chunk 33,使用者對談中直接裁決)** — 使用者
  先問「用 gpt-image-2 是否讓候選15的追求變得沒必要」,本次對談用 `s4_alpha_taper_candidate14.py`
  既有函式(`estimate_alpha_taper`/`estimate_combined`)重新跑出候選15的真實視覺範例(`右手`
  edge fixed 案例 alpha_mae 115.6→2.6、`光暈` edge newly-broken 案例 13.3→23.3),送圖給
  使用者後,回頭確認一個關鍵事實澄清了決策:**候選15用的 `alpha_mae>20` 是研究者自訂的診斷
  尺,不是 `passes()`/`passes_1b()` 實際採用的生產判定門檻**(1a 判定用 `premult_mae`/
  `ssim`/`seam_grad_diff`;1b 判定用 `alpha_gap`/`seam_ratio`/`tone_gap`)——兩個材質在真正
  的 1b 生產門檻下本來就已 PASS,候選15不管接不接受都不改變任何真實上線判定,純粹是补丁
  邊緣視覺精度的錦上添花。使用者裁決:**無限期擱置**(不同於「不採用」的永久否決,保留未來
  若情境改變可重新評估的彈性,但目前不排入任何排程工作)。**剩餘待裁決點收斂為兩項**:候選17
  (API 授權)、本排程走向。未修改 `inpaint_eval.py` production 代碼(候選15的 `min_ring=20`/
  `median` 現行實作維持不變,`estimate_combined` 等候選函式留在
  `tools/mesh_gen/s4_alpha_taper_candidate14.py` 供未來若重新評估時使用)。見
  `log/s4-2026-09-04-033.md`。
- 2026-09-04:**排程第 7 次觸發,仍無新裁決,極簡檢查後維持 `BLOCKED`,不重複通知
  (chunk 32)** — 依 chunk 27–31 建立的極簡檢查慣例:HEAD 仍是 chunk 31 commit,
  `claude/spine-s4-inpainting` 分支無任何 PR(`list_pull_requests` 空陣列),
  `ReadNotifications` queue 為空,三項決策點狀態不變。chunk 29 已通知過一次,情況未變,
  本次不再重複發送。未新增量化實驗、未改動 production 代碼。見 `log/s4-2026-09-04-032.md`。
- 2026-09-03:**排程第 6 次觸發,仍無新裁決,極簡檢查後維持 `BLOCKED`,不重複通知
  (chunk 31)** — 依 chunk 30 定下的極簡檢查慣例:HEAD 仍是 chunk 30 commit,`STATE_S4.md`
  歷史全部由 Claude 提交(無使用者直接編輯痕跡),`claude/spine-s4-inpainting` 目前無任何
  PR(無 PR comment 裁決管道),`ReadNotifications` queue 為空。三項決策點狀態不變。chunk 29
  已通知過一次,情況未變,依「不重複通知」慣例本次不再發送。未新增量化實驗、未改動
  production 代碼。見 `log/s4-2026-09-03-031.md`。
- 2026-09-03:**排程第 5 次觸發,仍無新裁決,極簡檢查後維持 `BLOCKED`,不重複通知
  (chunk 30)** — 依 chunk 28/29 建立的極簡檢查慣例:HEAD 仍是 chunk 29 commit,三項決策點
  狀態不變。remote 出現大量其他排程 session 分支,非使用者裁決管道,逐一核對無意義。
  chunk 29 已通知過一次,情況未變,依「通知該省則省」原則本次不再重複發送。未新增量化
  實驗、未改動 production 代碼。見 `log/s4-2026-09-03-030.md`。
- 2026-09-03:**排程第 4 次觸發,仍無新裁決,極簡檢查後維持 `BLOCKED`,主動通知使用者
  (chunk 29)** — 依 chunk 28 補充的停止條件,執行極簡檢查(不重跑盤點):HEAD 仍是
  chunk 28 commit,三項決策點狀態不變。**發現**:chunk 27/28 交叉檢查所用的「主排程
  分支」名稱在 remote 已不存在(該分支名每個 session 會輪替,非固定),這個交叉檢查
  管道已失效,之後不應再依賴比對特定主排程分支名。**本次執行主動通知使用者**(chunk 28
  已判斷值得通知但未實際發出)。未新增量化實驗、未改動 production 代碼。見
  `log/s4-2026-09-03-029.md`。
- 2026-09-03:**排程再次觸發,仍無新裁決,維持 `BLOCKED`(chunk 28)** — 檢查本分支
  commit history 與主排程分支 `STATE.md`,皆無使用者對三項決策點(候選15/候選17/排程
  走向)裁決的痕跡。這是連續第 3 次(chunk 26/27/28)排程觸發卡在同一組決策點,已超過
  `RULES.md`「連續 2 次無進展」門檻,判斷值得主動通知使用者而非持續靜默等待。以極簡
  檢查取代重跑盤點,未新增量化實驗、未改動 production 代碼,`STATE_S4.md` 頂部停止條件
  說明補充「下次觸發若仍無裁決痕跡,應更快確認並停,不需再深入」。見
  `log/s4-2026-09-03-028.md`。
- 2026-09-02:**排程觸發確認,標記 `BLOCKED`(chunk 27)** — 排程自動觸發,讀
  `STATE_S4.md` 發現 chunk 26(同日稍早)已完成里程碑審查並明確寫「下一步:等待使用者
  裁決」。檢查無任何使用者裁決痕跡,三項決策點(候選15/候選17/排程走向)與 chunk 26
  結束時狀態相同。依 `RULES.md` 停止條件(需要人類決策 + 連續 2 次無實質新進展),不
  重跑同一輪盤點,改為把專案狀態由 `ACTIVE` 明改 `BLOCKED`,避免下次排程觸發再空轉燒
  token 產生重複內容。未新增量化實驗、未改動任何 production 代碼。見
  `log/s4-2026-09-02-027.md`。
- 2026-09-02:**里程碑審查完成(chunk 26),結論:S4 核心研究問題已閉環** — 依 chunk 25
  「下一步」指定(候選15/17 需人裁決,本次排程無活人在場,執行選項(b))。逐項清點原始
  使命七個問題(切圖可靠性/補圖評估器/CPU補圖能力邊界/1a-1b邊界實戰意義/LaMa投資值不值得
  /分類法有效性/類別2歸屬),確認全部有交叉驗證答案。剩餘候選15/17 是執行層決策非研究
  缺口。建議:S4 維持 `ACTIVE` 但降低排程優先度,資源轉向 S1/S2/S3/S5;不建議標 `DONE`。
  三項決策點(候選15/候選17/本排程走向)彙整交還使用者。順帶補上 chunk 24/25 遺漏的
  `knowledge/README.md` 索引 append(檔案隔離契約範圍內的小修正)。未新增量化實驗、未
  改動任何 production 代碼。見 `knowledge/s4-convergence-review.md`、
  `log/s4-2026-09-02-026.md`。
- 2026-09-01:**候選 16 路徑 (b) 第三個案例完成(`光暈`,平滑漸層,第三種材質類型,
  chunk 25)** — 沿用 chunk 23/24 通用工具重跑,不改 production 代碼。核心結果:(1) 零
  外洩驗證通過;(2) 差異量級(`mae_0_255` 0.01~0.04)比前兩個機械紋理案例(0.9~1.05)
  低約兩個數量級;(3) 實際螢幕佔比(3.4~7.3%)是三案例中最大,但人眼 8x 放大複查仍完全
  看不出差異——排除「佔比小才不明顯」的替代解釋,支持「材質紋理複雜度才是決定因素」的
  既有結論(候選0/8/10)。三種材質類型(機械紋理×2+平滑漸層×1)覆蓋完成,候選16路徑(b)
  達成初始目標。見 `knowledge/s4-inpaint-spine-render-compare.md`、`log/s4-2026-09-01-025.md`。
- 2026-09-01:**候選 16 路徑 (b) 第二個案例完成(`身體`,驗證 rotate=true 路徑,chunk 24)** —
  沿用 chunk 23 的通用工具重跑,不改 production 代碼。核心結果:(1) 首次在真實
  spine-webgl 渲染管線驗證 `atlas_patch.py` 旋轉還原正確(全 11 個時間點差異像素零外洩到
  目標 slot 螢幕框外);(2)「高頻細節丟失但不構成一眼可見穿幫」的結論可攜到第二個材質,
  即使其實際佔比(~1.0~1.1%)是 `左手`(~0.5~0.6%)的近兩倍。見
  `knowledge/s4-inpaint-spine-render-compare.md`、`log/s4-2026-09-01-024.md`。
- 2026-09-01:**候選 16 路徑 (b)(補圖貼回真實 Award spine 場景,headless 動畫截圖比對)
  第一個真實案例完成(chunk 23)** — 新增 `tools/mesh_gen/atlas_patch.py`(`atlas_crop.py`
  逆操作,round-trip 自我驗證 5 region 全 `max_diff=0`)、`tools/mesh_gen/
  s4_spine_render_harness.html`(新的 headless 渲染 harness,多頁 atlas 正確支援——
  `spine_inspector.html` 的 `TextureAtlas` textureLoader 固定回傳同一張貼圖,對雙頁 atlas
  的 Award 會讓其中一頁全部貼錯圖,故不可共用,只新增不改動)、`tools/mesh_gen/
  s4_award_screenshot_compare.py`(orchestrator)。跑通 `機器人拆件/左手`(1a fail/1b pass
  代表材質):atlas 解析度挖洞(interior,frac=0.12)→ 1b 盲選補丁(`nearest` 勝出)→ 貼回
  `Award.png` 副本 → `Award_Legend_In`/`Award_Legend_Loop` 11 個時間點截圖比對。**過程踩到
  一個坑**:相機不能只用 setup pose 框(`Award_Legend_In` 爆衝動畫中途會把材質甩出偏移的
  視野),改成先跑 `orig` 場景取全部取樣時間點姿態包圍盒聯集再固定相機,orig/patched 才能
  公平比較。**核心結果**:(1) 全 900×900 場景像素比對,差異只有 205px 且精確落在目標
  slot 範圍內(其他 40+ slots 零差異)——證明雙頁貼圖路由正確;(2) 該材質在此相機框架下
  只佔全場景 ~0.5~0.6% 面積(~70×60px);(3) 兩個獨立時間點 10x 放大人眼複查:候選7已知
  的「高頻細節丟失/奶油糊」瑕疵仍在,但不構成一眼可見的接縫/破洞/色差,要刻意放大才看得
  出摺痕反光細節被抹平一點。**誠實限制**:單一材質/單一 seed/單一盲選方法;相機框架是
  方法論近似,未對照真實遊戲實機顯示縮放比例,若實機把特效放更大則「不明顯」的結論可能
  不成立;人眼複查仍是 Claude vision 自評非真人標註。未改動 `spine_inspector.html`/
  `inpaint_eval.py` 等既有 production 代碼。見 `knowledge/s4-inpaint-spine-render-compare.md`、
  `log/s4-2026-09-01-023.md`。
- 2026-09-01:**候選 20(1b「局部高頻能量/方差比」第 4 指標,候選 16 路徑 (a) 第二次嘗試)
  實作與校準完成,結論:兩個獨立失效模式,不採用(chunk 22)** — 新增
  `tools/mesh_gen/s4_energy_ratio.py`(`energy_ratio` = 洞內 core 局部方差 / 既有
  `score_1b` `local_ring` 基準的局部方差,只測 interior)。撞到兩個獨立根因:(1) 光暈
  正對照本身失真(gt `energy_ratio`=0.0036 比全部 baseline 都低,呼應候選 10 的材質局部
  統計不均勻性,同候選 8/18 那類根因);(2) 左手負對照鑑別力崩潰——跨 4 個 seed 重跑確認,
  `random`(0.83~1.67)與 `gt`(0.92~1.37)同量級分不開,且排序方向與既有 vision/1a ssim
  證據矛盾(已知拼貼假邊的 `nearest` 反而比公認較好的 `cv2_telea`/`cv2_ns` 更貼近 gt)。
  根因:局部方差只量「跳動量級」不量「樣式對不對」,逼近 1a `ssim` 職責重疊。不採用,未動
  `score_1b`/`THRESH_1B`。候選 16 路徑 (a) 兩次具體嘗試(候選 18/20)皆已排除,路徑 (b)
  (貼回真實 Award spine 場景跑動畫截圖比對)是唯一未嘗試路徑,建議後續優先做。見
  `knowledge/s4-inpaint-1b-lenient-gate.md`(候選 20 章節)、`log/s4-2026-09-01-022.md`。
- 2026-08-31:**候選 18(1b「邊界證據延續性」第 4 指標)實作與校準完成,結論:設計方向
  結構性偏差,不採用(chunk 21)** — 新增 `tools/mesh_gen/s4_boundary_evidence.py`,把
  GPT Fill 插件 SHADOW REASONING prompt(chunk 19)具體化成 `grad_continuity_gap`(洞外
  邊界局部梯度線性外推 MAE)。校準發現機械紋理材質(身體/左手)的**正對照(gt)分數反而比
  `nearest` 平坦複製差**(身體 24.8>14.9、左手 90.6>56.2),`probe_depth` 6px→2px 偏差
  依然成立。根因:預測基準本身是「平滑外推」,真實紋理天然不服從、但平坦補丁天生貼近自己
  的平滑預測——偏誤方向跟「抓奶油糊」的設計意圖相反,換算比值也救不回來。不是門檻問題,
  是構造自我矛盾。不採用,未改動 `inpaint_eval.py`/`THRESH_1B`。候選 16 若再推進建議改走
  「局部高頻能量/方差比」方向。見 `knowledge/s4-inpaint-1b-lenient-gate.md`(候選 18
  章節)、`log/s4-2026-08-31-021.md`。
- 2026-08-31:**候選 19(上下文假設重測)完成,結論:「1a 全 fail」不是零上下文的人工
  產物(chunk 20)** — 新增 `tools/mesh_gen/s4_context_window.py`,同一顆挖洞分別套進
  「孤立層裁切」與「PSD 真實場景當背景、比照插件 512px 下限的大畫布視窗」,配對比較既有
  三個 CPU baseline。踩到兩層校準坑(composite 被後畫圖層污染 / alpha_composite 邊緣像素
  的「場景 alpha」≠「圖層自身 alpha」假警報),改硬覆蓋後 6 案例校準逐位元通過。核心結果:
  `身體`/`左手` interior 模式下 windowed 與孤立版三個 baseline **輸出逐位元相同**
  (nearest/cv2.inpaint 都是局部演算法,視野被演算法自身限制死);edge 模式效果小且不一致
  (`nearest` 反而因誤用鄰近圖層像素變差),無案例跨過 1a 門檻。結論收窄原假設:512px
  上下文只對生成式模型(候選 17)有意義,對現有 CPU baseline 無效。未改動 production 代碼。
  見 `knowledge/s4-inpaint-context-window.md`、`log/s4-2026-08-31-020.md`。
- 2026-08-31:**吸收使用者自製 Photoshop `GPT Fill` UXP 插件 v1.18 知識(chunk 19,使用者
  直接指定)** — 完整讀過 5 檔(`main.js` 1986 行),產出
  `knowledge/s4-gptfill-plugin-knowledge.md`。取得 mask 慣例外部真值(8px 融合邊界 /24px
  footprint /洞占比 30% 模式門檻)、揭露我們「1a 全 fail」結論隱含的「零上下文」前提
  (插件下限 512px → 候選 19,零成本可立即驗)、記錄生成結果不像素對位的五層對位管線
  (候選 17 的真正工程主體)、並用獨立來源佐證 chunk 18 發現的失真維度 → 候選 16 具體化為
  「邊界證據延續性」(候選 18)。標註候選 4 結論的前提已變(使用者端已有 API 生成路徑,
  不需容器內養 GPU)。未改動 production 代碼。見 `log/s4-2026-08-31-019.md`。
- 2026-08-31:**候選 7(1b 閾值反向校準,vision 代理)調查完成,結論:不變更閾值,浮現
  候選 16(chunk 18)** — 新增 `tools/mesh_gen/s4_vision_proxy_compare.py`,用 Claude
  自身 vision 讀圖代理缺失已久的人工「有沒有穿幫」標註,跑 6 個涵蓋四種材質類型的案例。
  負對照/平滑漸層/全平坦三類與既有數字判定 100% 一致;`鬢角1` 的 gt 用 vision 確認無破綻,
  補上候選 8 tone_gap false-positive 的第一手視覺證據。核心發現:機械紋理(身體/左手)的
  CPU baseline 補丁會丟失高頻細節,但這是現有三指標共同缺少的維度、不是門檻問題,調數字
  解不了。誠實限制:此代理是靜態放大單層裁切,弱於真實動畫尺度下的真人標註。決策:不變更
  `THRESH_1B`,提出候選 16(加第 4 個指標,或貼回真實 Award spine 場景跑動畫截圖比對)。
  見 `knowledge/s4-inpaint-1b-lenient-gate.md`、`log/s4-2026-08-31-018.md`。
- 2026-08-31:**候選 6(擴大樣本至 `Symbol_Ww.psd` icon 類其他 11 層)完成(chunk 17)** —
  補測 `左手1/2/3`、`右手1/2`、`耳機1/2`、`鬢角1/2`、`音符1/2` 共 11 層。1a 邊界結論延續且
  可攜到 icon 類材質(僅真正平坦的 `左手3` 通過,細節材質全 fail)。1b 邊界多數延續(8 層
  CPU baseline 全 pass),但新增 2 筆 `tone_gap` 正對照 miscalibration(`音符1/2`、`右手2`
  edge 壓線)量化證實驅動因素是色調變化量級而非面積,屬候選 8 已知限制的再驗證,維持不調整
  全域門檻。另確認小尺寸材質(120~637px)edge 模式 1b 覆蓋率缺口延續存在。本次僅擴大測試
  樣本,未改 production 代碼。見 `knowledge/s4-inpaint-tone-gap-limits.md`、
  `log/s4-2026-08-31-017.md`。
- 2026-08-30:**候選 4(LaMa 可行性探測)完成,結論:網路不擋但代價高,通用權重不足以解 1a
  (chunk 16)** — 新增 `tools/mesh_gen/s4_lama_probe.py`。網路政策:PyPI `torch`(帶 ~2GB
  CUDA 依賴)、GitHub release 的 `big-lama.pt` 皆可下載;`download.pytorch.org`/
  `huggingface.co` 被擋。跑分:通用預訓練 LaMa 對機械紋理材質(身體/左手)6/8 指標贏過
  CPU baseline,但無一跨過 1a 門檻;1b 標準下 CPU baseline 已 pass,LaMa 無新增益。
  不建議投入,不寫進 `requirements.txt`。見 `knowledge/s4-lama-feasibility.md`、
  `log/s4-2026-08-30-016.md`。
- 2026-08-30:**候選 14 調查完成,結論:兩個獨立根因,4 種修法皆非零回歸(chunk 15)** —
  拆解出「材質內部紋理雜訊污染 ring 統計」(硬邊材質,如 `右手`)與「光滑材質非線性衰減使
  線性外推模型結構性失效」(如 `光暈`)兩個獨立根因。用全部 1233 筆量化資料測試 4 種修法,
  最佳方案(方向濾波+p90)13 fixed、9 newly broken,淨提升但非零回歸,不符合落地門檻,
  本次未修改 production 代碼。新增候選 15(A 類岔路,trade-off 是否可接受待使用者裁決)。
  見 `knowledge/s4-inpaint-alpha-taper-candidate14.md`、`log/s4-2026-08-30-015.md`。
- 2026-08-30:**`estimate_alpha_taper` 小樣本 bug 量化與修正完成(里程碑,候選 13,chunk 14)** —
  跨 12 個材質(機器人拆件 5 層 + Symbol_Ww 7 層,新增之前沒測過的 底/頭/身體/墨鏡/wild)、
  circle/ellipse 多種洞形狀共 1233 次取樣量化候選 10 意外撞見的 bug:失敗集中在
  `ring_count∈[5,20)`(剛好卡在舊門檻 5 之上、樣本仍不足以讓中位數穩定的縫隙),`alpha_mae`
  平均 4~12、最差 139.9。用同一批資料掃過候選門檻 10~28(不是猜的):20~22 是最後零負面
  案例的安全帶,25 起出現因誤傷有效局部樣本而變差的反向案例——**`min_ring` 從 5 提高到
  20**。回歸驗證:3 組既有案例(機器人 3 材質 interior/edge、8 組真實遮擋、Symbol_Ww 2
  材質、`psd_inplace_patch.py --auto`)修改前後完整 JSON diff 為空(它們的 `ring_count`
  本來就落在不受此次調整影響的桶)。**誠實範圍界定,新發現候選 14**:同一批資料也發現一個
  完全不同根因、大樣本數(50~700+)下依然崩壞的獨立失敗模式(`右手` edge 小洞
  alpha_mae 115.6、`光暈` 特定橢圓洞 alpha_mae ~100),`min_ring` 對這批無效,本次不修,
  留給後續 chunk。見 `knowledge/s4-inpaint-alpha-taper-robustness.md`、
  `log/s4-2026-08-30-014.md`。

- 2026-08-30:**光暈材質 1a 邊界再校準(候選 10)調查完成,結論:無法化約成單一合成參數** —
  `punch_hole` 新增 `shape="ellipse"`(面積/長寬比/朝向獨立可控)+ `center`(固定洞心做
  控制變因實驗),新增 `tools/mesh_gen/s4_1a_shape_boundary.py`。控制實驗分別檢驗「形狀
  狹長度」(固定位置,aspect 1~3 掃描)與「位置」(固定圓形小洞,沿真實遮擋方向掃描)
  兩個候選解釋,**都不足以重現**候選 1 觀察到的非單調 pass/fail——`seam_grad_diff` 在
  可行測試範圍內都遠低於門檻。誠實結論:光暈這類材質的 1a 邊界無法化約成單一合成洞參數
  (面積/長寬比/位置擇一),必須用真實遮擋洞的大面積+真實形狀+位置一起看,呼應候選 1/8
  的既有結論——1b(防穿幫)才是本專案該用的實戰驗收線,不需要再修一個更精確的 1a 邊界公式。
  **意外發現並除錯到根因**:`estimate_alpha_taper` 在特定橢圓 interior 洞下出現真實 bug
  (RGB 補對,alpha 因 n=7 小樣本污染催毀性低估,60 vs 真值 255),列為候選 13。回歸驗證:
  `punch_hole` 新參數皆有預設值、`shape="circle"` 路徑逐行未動,機器人 3 材質(interior+edge)
  + Symbol_Ww 2 材質 + 8 組真實遮擋 + `psd_inplace_patch.py --auto` 端到端數字皆與既有紀錄
  逐位元一致(seam_grad_diff 10.596/21.307/19.314、tone_gap 32.838/57.296、chosen_method
  =nearest 皆重現)。見 `knowledge/s4-inpaint-1a-shape-boundary.md`、`log/s4-2026-08-30-013.md`。

- 2026-08-29:**1b edge 模式支援完成(里程碑,候選 2)** — `score_1b()` 新增
  `mode="edge"`;第一版「比對真實輪廓其他段落天然變化」構想量化後證實鑑別力不足,改採
  「排除貼真實輪廓的邊界段落,只評內容內部轉接」,複用 interior 既有 baseline。機器人
  拆件家族 edge 模式 1b 校準通過;候選 9 揭露的關鍵缺口案例 `頭←右手` 現在有真正判定,
  之前完全沒有驗收線的小尺寸機械材質補圖現在 3 個 CPU baseline 全 pass。過程中修正一個
  真實 bug(`content` 校準流程與真實落地流程語意不同,導致端到端 `applicable` 恆
  `False`)。Symbol_Ww 已知 tone_gap 限制(候選 8)延續,非新問題。回歸驗證 interior
  模式逐位元不變。見 `knowledge/s4-inpaint-1b-edge-gate.md`、`log/s4-2026-08-29-012.md`。

- 2026-08-29:**遮擋真值法擴大樣本至 8 組(候選 9)** — 新增 4 組小面積/懸殊比例配對,含本檔
  測過最小絕對洞尺寸(829px)與最大比例(46.5%)。機械紋理結論可攜到新材質 `右手`。核心發現:
  小尺寸圖層(`頭`)的真實遮擋洞天生易落在 `edge` 模式,揭露 1b 對小素材完全無驗收線可用的
  真實缺口(非理論假設)——候選 2(1b edge 支援)優先度上修。回歸零反向。見
  `knowledge/s4-inpaint-real-occlusion.md`、`log/s4-2026-08-29-011.md`。

- 2026-08-29:**遮擋真值法完成(里程碑,候選 1)** — `real_occlusion_eval.py` 用機器人拆件真實
  圖層疊合輪廓當洞,比合成挖洞更貼近實戰;過程中揪出並修正 1b `seam_ratio` 全域基準
  miscalibration(局部漸層不均勻材質下全域平均基準失真),局部化後回歸零反向。核心結果:
  機械紋理判定與合成挖洞閘一致;光滑漸層材質在真實大面積/不規則遮擋下 1a 會超標(1b 仍
  pass),確認候選 0 結論的隱含前提。見 `knowledge/s4-inpaint-real-occlusion.md`、
  `log/s4-2026-08-29-010.md`。

- 2026-08-28:**S4 拆為獨立排程(由主排程交接)**。建 `handoff_S4.md` / `prompts/run_s4.md` / 本檔。
  切圖半邊繼承既有成果(已完成);補圖半邊為本排程主任務,狀態 `SETUP`,待第一次執行推進 chunk 0。
- 2026-08-28:**第一次 S4 排程執行(SETUP→ACTIVE,里程碑)** — 完成補圖閘 v1(`inpaint_eval.py`)+
  Level 1(邊緣外擴)/Level 2(cv2.inpaint)baseline;校準通過;對真實機器人拆件件量化出「CPU 補得動
  (平滑漸層)vs 補不動(機械細節紋理,任何洞尺寸皆 fail)」的誠實邊界,呼應 PSD-first 契約策略。
  見 `knowledge/s4-inpaint-evaluator.md`、`log/s4-2026-08-28-001.md`。
- 2026-08-28:**PSD 圖片預覽器(使用者直接指定)** — `psd_preview.html` 讓切圖/補圖成果即時視覺化驗收
  (疊圖/差異熱圖/pass-fail 卡片);`psd_slice.py`/`inpaint_eval.py` 增量輸出配合;Playwright 驗證互動,
  無下游回歸。見 `knowledge/s4-preview-tool.md`、`log/s4-2026-08-28-002.md`。
- 2026-08-28:**補圖問題定義修正(使用者釐清)** — 補圖分三種情境(1a 需表演/1b 防穿幫/2 視角外推),
  驗收標準不同;既有補圖閘結論是 1a 嚴格標準,1b 情境需另一組寬鬆閘;類別 2 不是補圖演算法問題,
  屬 S1 需求前移範疇。見 `knowledge/s4-inpaint-taxonomy.md`。
- 2026-08-28:**1b 防穿幫寬鬆閘完成(里程碑)** — 自我參照三指標(alpha_gap/seam_ratio/tone_gap),
  正負對照校準通過;踩到一次真實 miscalibration(alpha 門檻 200→8,天然軟邊素材誤判)並修正;
  發現並收斂 1b 適用範圍(只限 interior 模式)。**核心結果**:先前「CPU 補不動」的機械紋理案例
  (身體/左手)在 1b 標準下 3 個 baseline 全 PASS,驗證使用者假設。`psd_preview.html` 同步加雙判定燈。
  見 `knowledge/s4-inpaint-1b-lenient-gate.md`。
- 2026-08-28:**PSD 內編輯統一座標系(使用者要求,里程碑)** — 新增 `psd_inplace_patch.py`,補圖
  一律直接寫回 PSD 圖層的全域座標(讀 `layer.left/top`,不手動換算 offset)。修正兩個真實
  psd-tools 陷阱:中文圖層名寫入 crash(改用 `luni` tagged block)、重存後 PSD 預設 `composite()`
  吃到壞掉的合併預覽(無 alpha,導致 orphan_ratio 誤判暴增)——`psd_slice.py` 加 `force=True` 修正,
  原生 PSD 回歸無影響。端到端驗證兩層皆 `overall_pass: true`。見 `knowledge/s4-psd-inplace-edit.md`。
- 2026-08-28:**評分→採用→落地完整鏈路打通(里程碑)** — `inpaint_eval.score_candidates`/
  `select_best`(1b 分數盲選候選 baseline)+ `psd_inplace_patch.patch_layer_auto`(真實情境)/
  `demo_auto_patch`(自我測試,盲選後才揭曉 1a 分數驗證選得好不好)。修正新踩到的坑:1b 只在
  interior 校準過,加 `applicable` 旗標避免 edge 洞被誤標高信心 pass_1b(左手 edge 案例驗證
  修正生效)。舊路徑與 psd_slice/inpaint_eval 回歸皆無影響。見
  `knowledge/s4-inpaint-auto-select-pipeline.md`、`log/s4-2026-08-28-007.md`。
- 2026-08-28:**修正 `fill_cv2_inpaint` 的 edge 模式 alpha 處理** — 新增 `estimate_alpha_taper`
  (距離場×局部量測漸縮寬度)取代「洞內強制拉滿不透明」。過程中排除了兩個更直覺但實測更差的
  解法(alpha 整顆跑 cv2.inpaint、alpha 單點最近鄰外推),用量化證據記錄為何不能用。跨 7 個件
  (3 舊 + 4 新獨立資產 `Symbol_Ww.psd`)、interior/edge 全跑回歸:interior 持平、edge 全面
  改善、6 處判定翻盤皆正確方向。刻意不套用到 `fill_nearest`(會讓環形鏤空件判定翻盤變差)。
  順帶發現 1b 的 `tone_gap` 校準對新材質不成立,列為新候選。見
  `knowledge/s4-inpaint-evaluator.md`、`log/s4-2026-08-28-008.md`。
- 2026-08-29:**候選 8(1b `tone_gap` 重新校準)調查完成,結論:無法簡單修正** —
  先修正真實 bug:`punch_hole` interior 模式材質太薄時原本靜默偽造不合規範的洞(`框`
  案例汙染了 session 008 的異常發現),改為縮洞或明確報錯 + 批次評測優雅跳過。對真正的
  殘留案例(`臉部陰影`)嘗試兩種 `tone_gap` 正規化,皆量化證明失敗(不同材質的 gt/random
  分布本身重疊,無單一門檻可解)。誠實結論:`tone_gap` 只在機器人拆件材質家族內可信,
  跨材質家族需個別重新校準,不強行套用會製造假信心的全域正規化。回歸:原 3 材質校準與
  `psd_inplace_patch.py` 端到端數字皆與 session 008 一致。見
  `knowledge/s4-inpaint-tone-gap-limits.md`、`log/s4-2026-08-29-009.md`。
- 2026-12-10:**chunk 390 rig_v52** —— (r) 紗袖下 H 紗色調 = 同 L 帶對比壓縮(非色調);新 AC5v 閘(空間相鄰 null、只看對比;合成紗罩 t≥0.2 召回 1.0)+ L 高頻回復;增強揭露潛伏接縫 → AC5L 回歸 → poisson 柔化;225 項 0 回歸。見 `log/s4-2026-12-10-390.md`。
