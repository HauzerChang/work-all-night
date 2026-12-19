# 知識累積 / 能力培訓 (knowledge)

研究過程中學到、確認、可重用的東西放這裡 — 專案的「長期記憶」與「能力培訓」成果。

## 組織方式

- 一個主題 / 一個發現 → 一個 `.md` 檔，檔名用簡短主題(例如 `s3-mesh-evaluator-notes.md`)。
- 每個檔案開頭寫：結論、依據/來源、信心程度、相關階段。
- 在下方索引維護清單。

## 既有交接知識(在 repo 根目錄)

> 這些是從 cowork 對話「Spine mesh system analysis」帶入的核心知識,根目錄自動載入優先:

- `CLAUDE.md` — 專案精煉 context(Spine 工具、Phase-2 API、3.8 技術雷點、能力路線圖)。
- `handoff_brief.md` — 完整冷啟動交接(API 全參考、兩次遞迴結果、SOP/計畫摘要)。
- `自主Spine工作流_SOP.md` — 自主迭代工作流(驗收契約、自我驗證迴圈、升級政策、旋鈕)。
- `Spine能力鍛鍊計畫.md` — 反推框架 + 鍛鍊五件套 + 四能力拆解 + S1–S5 路線(含 2026 工具研究與來源)。
- `main_draw_解析報告.md` — 測試資產完整解析(28 bones/40 slots/9 anims/4 unweighted mesh)。
- `spine_inspector.html` — 工具本體(瀏覽器開,`window.spineTool` API)。

## 索引(本次執行起新增的發現)

- [S3 mesh 生成器](s3-mesh-generator.md) — 純 CPU PNG→Spine mesh 原型 + 評估器,合成資料 6 條 AC 全過(IoU 0.99)。

- [deform-aware 評估器](s3-deform-evaluator.md) — Spine deform 重現 + 自交/翻面閘;真實 4mesh×9anim benchmark 全乾淨,負對照可抓壞網格。

- [真實資產驗證【含更正】](s3-real-asset-finding.md) — 先前「耐變形失敗」是合成壓力 miscalibration;**更正後 v1 真實變形下乾淨、IoU 0.98 通過**。教訓:評估器需校準+自驗。

- [推廣到全部 4 mesh](s3-four-mesh-generalization.md) — **v1 不通用**(curtain_right/shadow 真實 deform 自交);**v2 strip 通用**(4 mesh 全乾淨)。IoU 由 rows 決定、cols 不影響;rows=10 設為 v2 預設,4 mesh 全過。

- [S2 切圖評估器](s2-slicing-evaluator.md) — 端到端「切圖→重組」保真閘;main_draw 45/45 region MAE=0/0孤兒/0重疊全過,證明 atlas_crop 對 12 rotate region 全正確。雙向負對照確認鑑別力(rotate 對稱 region 不可區分為已知局限)。

- [S4 PSD-first 切圖契約](s4-psd-contract.md) — 使用者拍板走 PSD 契約。完成 psd_slice.py(PSD→各部位件+manifest)+ 自驗閘 + 合成 fixture;含給美術的交檔規範(已用真實檔校準)。

- [S4 真實驗收 + PSD→spine 對應](s4-psd-to-spine-real.md) — 2 份生產 PSD 切圖無損 PASS;機器人拆件 5 圖層 ⇄ Award spine slot `機器人拆件/<圖層名>` 逐件吻合(+2px padding)。揭示真實命名慣例、mesh/region 分配。閘第三次 miscalibration(透明區白底)→ 改 premultiplied 比對校正。

- [S3 端到端 → 對照 Award 真實美術 mesh](s3-robot-mesh-vs-award.md) — **S3 首次對真實生產美術 mesh 驗收**:機器人 3 mesh 件(光暈/左手/身體)靜態覆蓋率達美術基準且頂點更省(37~48 vs 78~98),3 件全 PASS。發現:**mesh uvs 是 region-local(非 atlas 分數)**;新增 `boundary-dense` 軟邊 blob 模式(光暈 0.92→0.98)+ 通用 `prune_orphans` 修正。誠實限制:靜態 IoU PASS ≠ weighted 骨骼變形平滑度對等(需 BBW 權重能力補齊)。

- [S1 目標圖反推分析器](s1-target-image-analyzer.md) — **落實使用者新增研究項目 + 具體化 S1**:分層 PSD → 五段規格(運動構件/周邊特效/動作分鏡/拆圖策略/補圖項目)。`tools/analyzer/`;對 `robot_parts.psd ⇄ Award` 真值 **5 項校驗全 PASS**(件召回 1.0、特效 5/5、幾何無 mismatch、分鏡 beats+4 檔位全中、露出 4/4)。誠實界定:**補圖需求是輸入契約相依**(分層 PSD 0 封閉破洞 → PSD-first 繞開補圖);#3 分鏡為類型先驗提案。範例:`s1-example-robot-spec.md`、`specs/robot_parts.spec.json`。

- [S1 端到端 → 可載入 Spine 素材(SkelToJson)](s1-build-spine-end-to-end.md) — **規格→實際素材端到端打通**:`build_spine.py` 串 analyze_target+psd_slice+generate_mesh_v2 → Spine 3.8 json+atlas+png;`validate_build.py` round-trip(重建 setup pose==原圖)對 robot(5件)/Symbol_Ww(18件)**全 PASS**(MAE 0.03/0.24、0 孤兒、0 未解析)。誠實界定:只驗靜態幾何/貼圖編碼,動畫 keyframe/mesh 變形/關節 pivot 屬後續。

- [S3 weighted-mesh 骨綁變形評估器](s3-weighted-deform-evaluator.md) — **補上「靜態 IoU PASS ≠ 骨綁變形平滑度對等」的唯一未驗維度(真值端)**:`weighted_deform.py` 忠實重現 Spine 3.8 bone FK(全繼承 + compact bezier)+ LBS,把 Award 機器人 3 件(weighted、無 deform timeline)在唯一驅動動畫 `Award_Legend_Loop` 下逐幀變形量化。3 件 × AC0–AC4 全 PASS:**AC0 reproducer 自信任**(Σw=1、動畫 t=0 逐頂點重合 setup 0.0000px)、真實變形乾淨(0 翻面/自交)、非平凡(位移 2.4~10.8% of diag)、負對照(30×)抓得到。下一步:自產 mesh 配 BBW/骨距權重套同閘,回答「內部取樣密度不足是否犧牲變形平滑度」。

- [S1 平圖流程 + 分鏡先驗庫](s1-flat-pipeline-and-priors.md) — **(A) 平圖(未分層)自動拆件 baseline**(純 CPU):真值召回閘(壓平 PSD 對比已知圖層)顯示同材質/重疊角色 **0/5、0/18 語意召回**,只有「不相連塊」可靠(正對照 3/3)→ 量化佐證 PSD-first。**(B) 分鏡先驗庫**:`slot_bigwin`(Award)、`slot_reveal`(main_draw)覆蓋率皆 **1.0**;+ 2 個未驗證類型明標。修 2 bug:decomposability 反向誤判(重校準為 fg_components 主導)、動畫名分類子字串誤判(`end∈legend`,改整 token+後綴優先)。

> 每次新增 knowledge 檔案時,在此補一行：`- [標題](檔名.md) — 一句話摘要`

## S4 區塊(獨立排程 `claude/spine-s4-inpainting`,見 `handoff_S4.md`/`STATE_S4.md`)

> 此區塊只由 S4 排程 append,不改動上方主排程索引行。

- [S4 補圖閘 v1 + CPU baseline 邊界](s4-inpaint-evaluator.md) — 合成挖洞法(`interior`/`edge` 兩種洞)+
  4 項指標(premult_mae/alpha_mae/seam_grad_diff/ssim)+ 正負對照校準;對真實機器人拆件件量化出
  **CPU baseline(nearest-fill/cv2.inpaint)在平滑漸層區全 PASS、在機械細節紋理區任何洞尺寸皆 fail**
  的誠實邊界,呼應 PSD-first 契約策略。

- [S4 圖片預覽器](s4-preview-tool.md) — `tools/mesh_gen/psd_preview.html`(單檔瀏覽器工具,拖資料夾
  即用):切圖分頁即時疊圖 + 對參照 composite 的差異熱圖;補圖分頁 8 格(真值/破洞/正負對照/3 baseline)
  卡片式並排比對 + 點圖開大圖看差異熱圖。`psd_slice.py`/`inpaint_eval.py` 隨附新增預覽用檔案輸出
  (composite.png / holed+original PNG / manifest.json),向後相容、下游工具無回歸。用 Playwright+
  headless Chromium 驗證互動正確(重組 diff MAE 0.02、關圖層/差異熱圖精準定位)。

- [S4 補圖問題定義修正:三種情境](s4-inpaint-taxonomy.md) — 使用者釐清補圖不是單一難度分級問題,
  分 **1a 拆件破綻・需表演**(要真的畫對)、**1b 拆件破綻・防穿幫**(標準寬鬆很多)、**2 動畫規劃驅動
  視角外推**(原圖不存在的內容,補圖演算法無效,屬 S1 需求前移範疇)。指出既有補圖閘結論是用 1a 嚴格
  標準測的,1b 情境需另一組寬鬆閘重新檢視。

- [S4 切圖/補圖都在 PSD 內編輯,統一座標系](s4-psd-inplace-edit.md) — 使用者要求:補圖不該對
  匯出的裁切 PNG(局部座標)編輯,應直接在 PSD 內編輯,讀寫都用同一組全域 `layer.left/top`,
  結構上排除 offset 手動換算的錯誤空間。新增 `psd_inplace_patch.py`(找圖層→補→用同座標寫回
  →存檔,`--eval` 自驗)。過程中修正兩個真實 psd-tools 陷阱:(1) 中文圖層名寫入 crash,改用
  `luni` tagged block 比照真實 Photoshop 慣例;(2) **重存後的 PSD 預設 `composite()` 會吃到
  壞掉的合併預覽(無 alpha)**,`psd_slice.py` 兩處呼叫已加 `force=True` 修正,原生 PSD 回歸
  測試無影響。端到端驗證:身體/左手兩層 patch 後 `overall_pass: true`。

- [S4 補圖 1b 防穿幫寬鬆閘](s4-inpaint-1b-lenient-gate.md) — 實作自我參照(不比對真值內容)的
  1b 判定:`alpha_gap`/`seam_ratio`/`tone_gap` 三指標,正負對照校準通過。**核心結果驗證假設**:
  先前標記「CPU 補不動」的機械紋理案例(身體/左手),在 1b 標準下三個 CPU baseline 全部 PASS——
  「補不動」是 1a 嚴格標準的結論,1b(防穿幫)情境下同一批廉價 baseline 其實夠用。範圍收斂:
  1b 只在 `interior` 模式成立(edge 模式輪廓天然有 tone/alpha 梯度,套自我參照假設會誤判)。
  `psd_preview.html` 補圖卡片現在顯示雙判定燈(1a/1b)。

- [S4 1b `tone_gap` 在新材質上的界限](s4-inpaint-tone-gap-limits.md) — 修正 `punch_hole`
  interior 模式的 margin 退化 bug(材質太薄時原本靜默偽造不合規範的洞,現在改為縮小洞或
  明確報錯);嘗試兩種 `tone_gap` 正規化(位置比對取樣基準、局部粗糙度基準)想讓門檻可攜到
  新材質(`框`/`臉部陰影`),**兩者皆失敗**——量化證明 `臉部陰影` 的 gt 與 `左手` 的 random
  在任一正規化下的分布本身重疊,無法用單一全域門檻同時滿足兩者。結論:`tone_gap` 僅在
  機器人拆件這個材質家族內可信,跨材質家族需重新校準,不是調門檻能解決。

- [S4 補圖「評分→採用→落地」自動鏈路](s4-inpaint-auto-select-pipeline.md) — 打通
  `inpaint_eval.py`(評分)→`psd_inplace_patch.py`(落地寫回)。真實情境無真值,用 1b 分數
  盲選候選 baseline(`score_candidates`/`select_best`);修正一個新踩到的坑——1b 只在
  `interior` 模式校準過,新增 `applicable` 旗標(呼叫端明確傳 `mode`)避免 `edge` 洞被誤標
  高信心的 `pass_1b`。自我驗證:合成挖洞模擬盲選情境,寫回後才揭曉 1a 分數驗證選擇邏輯誠實;
  edge 模式正確不再宣稱 pass_1b,舊 `--method` 路徑與 `psd_slice`/`inpaint_eval` 回歸無影響。

- [S4 `fill_cv2_inpaint` edge 模式 alpha 修正](s4-inpaint-evaluator.md#fill_cv2_inpaint-edge-模式-alpha-修正2026-08-28見logs4-2026-08-28-008md) —
  修正「洞內強制拉滿不透明」的舊缺陷。實測兩個直覺解法(alpha 整顆跑 cv2.inpaint / alpha 單點
  最近鄰外推)反而更差;改用「距離場×局部量測漸縮寬度」(`estimate_alpha_taper`)全面改善,
  跨 7 個真實件(3 舊+4 新)edge 模式 alpha_mae 一致下降、6 處 1a 判定翻盤方向皆正確
  (False→True,無反向)。刻意不動 `fill_nearest`——同一顆函式套上去會讓環形鏤空件(`框`)
  的 ssim 判定翻盤(PASS→FAIL),故只用在 RGB 本就獨立通道的 `fill_cv2_inpaint`。順帶發現
  1b 的 `tone_gap` 校準在新材質(`框`/`臉部陰影`)上不成立(與本次改動無關,列為新候選)。

- [S4 遮擋真值法(候選 1)](s4-inpaint-real-occlusion.md) — 新增 `real_occlusion_eval.py`,用
  機器人拆件 5 層兩兩疊合的真實遮擋輪廓當洞(比合成挖洞的隨機圓更貼近實戰);過程中揪出並修正
  1b `seam_ratio` 的全域基準 miscalibration(材質局部漸層不均勻時全域平均基準會失真,`光暈←右手`
  真實案例讓正對照本身誤判 fail;改成洞周圍固定寬度的局部環狀帶當基準,6 個既有材質×模式回歸
  零反向)。**核心結果**:機械紋理(身體←左手)判定與合成挖洞閘完全一致(1a fail/1b pass);
  但光滑漸層材質(光暈)在大面積/不規則真實遮擋形狀下,1a 的 `seam_grad_diff` 會超標(合成
  圓形小洞從未量到),雖然 1b 仍全數 pass——修正並確認候選 0 的「光暈 CPU 補得動」結論隱含
  「小面積圓形洞」前提,不是無條件成立。

- [S4 遮擋真值法擴大樣本(候選 9)](s4-inpaint-real-occlusion.md#候選-9session-011延伸擴大配對樣本至-8-組) —
  `real_occlusion_eval.py` PAIRS 從 4 組擴到 8 組(新增小面積/懸殊比例配對,排除「X←光暈」
  全覆蓋退化案例),`calibration.pass` 維持 `True`。機械紋理結論可攜到 `右手`(新材質)、
  且對本檔測過最小絕對洞尺寸(829px)依然成立。**核心發現**:小尺寸圖層(`頭`,內容僅
  6405px)的真實遮擋洞天生更容易同時碰到自己的內容邊界,兩個測試配對都被 `classify_mode()`
  判成 `edge`——1b 目前只在 `interior` 校準,對這類小尺寸素材完全沒有可用的驗收線(只能退回
  1a 嚴格標準,而 1a 對機械紋理材質全 fail)。這是真實樣本量出來的評估器覆蓋率缺口,不是
  理論假設,候選 2(1b edge 模式支援)優先度應上修。

- [S4 1b edge 模式支援(候選 2)](s4-inpaint-1b-edge-gate.md) — `score_1b()` 新增
  `mode="edge"`:第一版「比對真實輪廓其他段落的天然變化」構想量化後證實鑑別力不足
  (premultiplied 在背景側恆 0,亂補與正確填補的落差量級相近),改採「排除貼真實輪廓的
  邊界段落,只評內容內部轉接」,直接複用 interior 既有的 `local_ring` baseline。機器人
  拆件家族(光暈/身體/左手)edge 模式 1b 校準通過,且候選 9 揭露的關鍵缺口案例
  `頭←右手`(小尺寸圖層 edge 洞)現在有真正判定,3 個 CPU baseline 全 pass。過程中踩到
  一個真實 bug:`content` 在校準流程與真實落地流程語意不同(是否含洞區域),導致
  `patch_layer_auto`/`demo_auto_patch` 端到端測試 `applicable` 恆 `False`——改用
  `content|mask` 統一語意後修正。interior 模式與既有 Symbol_Ww `框`/`臉部陰影` 的
  已知 tone_gap 限制(候選 8)完全無回歸。

- [S4 光暈材質 1a 邊界再校準(候選 10)](s4-inpaint-1a-shape-boundary.md) — `punch_hole`
  新增 `shape="ellipse"`(獨立控制面積/長寬比/朝向)+ `center`(固定洞心做控制變因實驗)。
  用控制實驗分別檢驗「形狀狹長度」與「位置」兩個候選解釋,**都不足以重現**候選 1 觀察到
  的非單調 pass/fail(固定位置掃 aspect 1~3、固定形狀沿真實方向掃位置,`seam_grad_diff`
  在可行範圍內都遠低於門檻)。誠實結論:光暈這類材質的 1a 邊界無法化約成單一合成洞參數,
  需要真實遮擋洞的大面積+真實形狀+位置一起看(呼應候選 1/8,1b 才是實戰驗收線)。
  **意外發現**並除錯到根因:`estimate_alpha_taper` 在特定橢圓 interior 洞下出現真實 bug
  (RGB 補對,alpha 因小樣本(n=7)污染而催毀性低估,60 vs 真值 255),既有測試案例
  皆未觸發(回歸零反向),列為新候選未修。

- [S4 `estimate_alpha_taper` 穩健性量化(候選 13)](s4-inpaint-alpha-taper-robustness.md) —
  跨 12 個材質 × circle/ellipse 多種洞形狀共 1233 次取樣量化候選 10 意外撞見的小樣本 bug
  觸發頻率:確認失敗集中在 `ring_count∈[5,20)`(剛好卡在舊門檻 5 之上、樣本仍不足以讓中位數
  穩定的縫隙),`mae` 平均 4~12、最差 139.9。用同一批資料掃過候選門檻 10~28,20~22 是最後
  零負面案例的安全帶(25 開始出現因誤傷有效局部樣本而變差的反向案例)——**`min_ring` 從
  5 提高到 20**。3 組既有回歸案例(機器人 3 材質 interior/edge、8 組真實遮擋、Symbol_Ww
  2 材質、`psd_inplace_patch.py --auto`)完整 JSON diff 為空,因為它們的 `ring_count` 本來
  就落在不受此次調整影響的桶。**誠實範圍界定**:同一批資料也發現另一個完全不同根因、大樣本
  數(50~700+)下依然崩壞的獨立失敗模式(`右手` edge 小洞 alpha_mae 115.6、`光暈` 特定橢圓
  洞 alpha_mae ~100),`min_ring` 對這批無效,列為候選 14(未修)。

- [S4 候選 14 調查:兩個獨立根因,4 種修法皆非零回歸](s4-inpaint-alpha-taper-candidate14.md) —
  拆解候選 14 成兩個獨立問題:(1) 硬邊材質(`右手`)ring 內被材質內部 alpha 紋理雜訊污染
  (271 樣本中 180 個是離背景 8~15px 的雜訊、只有 55 個是離背景 1~1.4px 的真邊界像素),
  中位數被雜訊支配誤判成軟邊;(2) 光滑材質(`光暈`)ring 本身測到的斜率一致偏低(非雙峰),
  是「單一常數 ell 線性外推全洞」模型結構對非線性材質失效,非統計量問題。用全部 1233 筆
  量化資料測試 4 種修法(距背景固定半徑過濾/只換統計量 percentile/只做方向濾波/兩者組合):
  最佳方案(方向濾波+p90)13 fixed、9 newly broken(`n_mae_gt_20` 39→35,mean_mae
  2.668→1.978),**淨提升但非零回歸**,不符合本專案落地門檻,故本次未修改
  `inpaint_eval.py` production 代碼。留 A 類岔路候選(trade-off 是否可接受)給使用者裁決。

- [S4 候選 4:LaMa 深度 inpaint 可行性探測](s4-lama-feasibility.md) — 網路政策部分允許
  (PyPI `torch`/`simple-lama-inpainting`、GitHub release 的 `big-lama.pt` 權重皆可下載;
  `download.pytorch.org`/`huggingface.co` 被擋)但唯一可行安裝路徑會多付 ~2GB CUDA 依賴代價
  (預設 PyPI 的 `torch` wheel 非 CPU-only)。實測通用預訓練 LaMa(未微調)對已知 1a fail 的
  機械紋理材質(`身體`/`左手`)量化跑分:6/8 指標贏過全部 3 個 CPU baseline(如 `身體` ssim
  0.441→0.574),但**沒有一個案例跨過 1a 門檻**(`ssim>0.75`)。誠實結論:通用權重是穩定的
  量化改善、非質變,要解 1a 大機率需針對本專案素材微調(超出可行性探測範圍);而 1b(防穿幫,
  本專案實戰驗收線)CPU baseline 已經 pass,LaMa 換不到新增益,當前優先序下不建議投入,
  也不寫進 `requirements.txt`(避免每個 session 重裝 ~2GB)。

- [S4 候選 6:擴大樣本至 `Symbol_Ww.psd` icon 類其他 11 層](s4-inpaint-tone-gap-limits.md#候選-62026-08-31擴大樣本至-symbol_wwpsd-icon-類其他-11-層交叉驗證邊界) —
  補測之前未測過的 11 層(手部/耳機/鬢角/音符 icon 圖形)。**1a 邊界延續**:僅真正平坦的
  `左手3` 通過,其餘細節材質(含 icon 類的耳機弧線、手指關節、鬢角毛流)全部落入既有的
  「CPU 補不動」判定,結論可攜到 icon 類材質,不限機械紋理。**1b 邊界多數延續**(8 層
  CPU baseline 全 pass,再次驗證機器人拆件家族的核心結論可攜到 icon 材質),但新揪出 2 筆
  `tone_gap` 正對照(gt)fail(`音符1/2`、`右手2` edge 壓線)——量化證實驅動 miscalibration
  的是材質色調變化量級而非面積大小(`鬢角1`/`鬢角2` 面積幾乎相同但一 fail 一 pass),屬候選 8
  已知限制的再驗證,**維持不調整全域門檻的原決策**。另用更小尺度樣本(120~637px)再次確認
  小尺寸材質 edge 模式 1b 覆蓋率缺口(候選 9/2 已知問題)依然成立。本次僅擴大測試樣本,
  未改動任何 production 代碼。

- [S4 候選 7:vision 代理反向校準 1b 閾值](s4-inpaint-1b-lenient-gate.md#候選-72026-08-31用-claude-vision-當人工標註代理嘗試反向校準閾值調查完成) —
  新增 `tools/mesh_gen/s4_vision_proxy_compare.py`(裁切+疊棋盤格+放大拼圖),用 Claude 自身
  vision 讀圖代理缺失的人工「有沒有穿幫」標註,跑 6 個涵蓋四種材質類型的案例。負對照/平滑
  漸層/全平坦案例 vision 與既有數字判定 100% 一致;`鬢角1` 的 gt 用 vision 直接確認無破綻,
  補上候選 8 tone_gap false-positive 結論的第一手視覺證據。**核心發現**:`身體`/`左手`
  (既有 1b pass)的 CPU baseline 補丁近距離看會丟失機械紋理的高頻細節,但這不是現有三指標
  (alpha_gap/seam_ratio/tone_gap)量錯門檻,是三者共同缺少「高頻細節保留度」這個維度,調
  `THRESH_1B` 解不了。**誠實限制**:本代理是靜態放大單層裁切,不是真實動畫尺度/速度下的
  觀察條件,弱於真人標註。結論:不變更 `THRESH_1B`,候選 7 調查收斂;留候選 16(加第 4 個
  1b 指標,或把補圖貼回真實 Award spine 場景跑動畫截圖比對)給後續獨立工作塊。

- [S4 外部知識:Photoshop `GPT Fill` UXP 插件 v1.18](s4-gptfill-plugin-knowledge.md) —
  吸收使用者自製生產插件(`gpt-image-2` via `api.openai.com`,完整讀過 `main.js` 1986 行)。
  **取得 mask 慣例外部真值**:重建洞 dilate 8px 融合邊界、移除物件 footprint dilate 24px
  給陰影重建、任務模式自動判定門檻「洞占比 ≥30%」、mask 編碼 `alpha=255-selection`。
  **揭露我們一個沒意識到的方法論限制**:插件給重建的上下文下限 512px,而我們的補圖閘只吃
  單層裁切、零上下文——「1a 機械紋理全 fail」是在「只看單層」條件下量的(→候選 19,純 CPU
  可立即驗)。**記錄生成結果不會像素對位**(漂移+整體縮放)與插件的五層對位管線(平移/縮放/
  8 錨點 IDW 位移場/次像素/「改善不顯著就不套用」門檻)——我們 `psd_inplace_patch.py` 的
  就地假設一接生成路徑就破。**獨立佐證候選 7 的發現**:插件 prompt 的 SHADOW REASONING 明確
  禁止 flat 填補,與 vision 觀察到的「奶油糊」同構 → 候選 16 具體化為「邊界證據延續性」。
  另:插件獨立收斂到 premultiplied 插值、便宜幾何代理指標盲選候選、自我輸出污染自我評估的
  防呆,三者皆與本 repo 既有做法同型。誠實界定:尚未對本 repo 素材跑分(候選 17)。

- [S4 候選 19:上下文假設重測(CPU baseline 加大輸入上下文)](s4-inpaint-context-window.md) —
  新增 `tools/mesh_gen/s4_context_window.py`。同一顆隨機挖洞分別套進「孤立層裁切」與
  「以 PSD 真實場景當背景、比照插件 512px 下限的大畫布視窗」兩種輸入,重跑既有三個 CPU
  baseline(`nearest`/`cv2_telea`/`cv2_ns`)配對比較。過程踩到兩層校準坑(先用
  `psd.composite()` 當上下文被後畫圖層污染目標層本身內容;改用 `alpha_composite` 貼回
  又在半透明邊緣像素撞見「場景合成 alpha」與「圖層自身 alpha」語意不同的假警報)——最終
  用硬覆蓋(不經 alpha 混合)讓 6 案例校準全部逐位元通過。**核心結果**:`身體`/`左手`
  (已知 1a 全 fail 材質)在 **interior 模式下,windowed 版與孤立版三個 baseline 輸出逐位元
  相同(delta 恰好 0.0000)**——機制解釋:`nearest`(最近有效值)與 `cv2.inpaint`
  (極小半徑 FMM)都是局部演算法,視野本來就被演算法自身限制死,不是被裁圖裁掉的。edge
  模式效果小且方向不一致(`nearest` 因誤用鄰近圖層像素反而變差),量級遠不足以讓任何案例
  跨過 1a 門檻。**結論:「1a 機械紋理材質全 fail」不是「只看單層零上下文」的人工產物**,
  收窄候選 19 原假設——512px 上下文對生成式模型(候選 17)才有意義,對現有 CPU baseline
  無效。未改動任何 production 代碼(`inpaint_eval.py` 本身不變,新增獨立驗證腳本)。
- [S4 候選 18:「邊界證據延續性」第 4 指標校準,結論設計方向有結構性偏差不採用](s4-inpaint-1b-lenient-gate.md#候選-18邊界證據延續性第-4-指標實作與校準2026-08-31chunk-21結論設計方向本身有結構性偏差不採用) —
  新增 `tools/mesh_gen/s4_boundary_evidence.py`,把 chunk 19 讀到的 GPT Fill 插件 SHADOW
  REASONING prompt 具體化成 `grad_continuity_gap`(洞內像素離「洞外邊界局部梯度線性外推
  預測值」的 MAE)。校準發現機械紋理材質(身體/左手)的**正對照(gt,真實內容)分數反而比
  平坦複製(`nearest`)差**,`probe_depth` 從 6px 降到 2px(緊貼邊界)偏差依然成立——根因
  是這個指標的預測基準本身是「平滑外推」,越平滑的補丁天生越貼近自己的平滑預測值,偏誤方向
  跟設計意圖(抓「過度平滑的奶油糊」)剛好相反,換算比值也救不回來。不採用,未改動
  `inpaint_eval.py`/`THRESH_1B`;建議候選 16 改走「局部高頻能量/方差比」方向而非梯度外推。
- [S4 候選 20:「局部高頻能量/方差比」第 4 指標校準,結論兩個獨立失效模式不採用](s4-inpaint-1b-lenient-gate.md#候選-20局部高頻能量方差比第-4-指標實作與校準2026-09-01chunk-22結論兩個獨立失效模式不採用) —
  新增 `tools/mesh_gen/s4_energy_ratio.py`,把候選 16 路徑 (a) 做成 `energy_ratio`(洞內 core
  局部方差 / 既有 `score_1b` `local_ring` 基準的局部方差,只測 interior)。撞到兩個獨立根因:
  (1) 光暈正對照本身失真(gt `energy_ratio`=0.0036 比全部 CPU baseline 都低,呼應候選 10 的
  材質局部統計不均勻性,同候選 8/18 那類根因);(2) 左手負對照鑑別力崩潰——跨 4 個 seed 重跑
  確認,`random` 與 `gt` 同量級分不開,且排序方向與既有 vision/1a ssim 證據矛盾(已知拼貼
  假邊的 `nearest` 反而比公認較好的 `cv2_telea`/`cv2_ns` 更貼近 gt)。根因是局部方差只量
  「跳動量級」不量「樣式對不對」,逼近 1a `ssim` 職責重疊。不採用,未動 `score_1b`/
  `THRESH_1B`;候選 16 路徑 (a) 兩次嘗試(候選 18/20)皆已排除,建議後續優先做路徑 (b)
  (貼回真實 Award spine 場景跑動畫截圖比對)。
- [S4 候選16路徑(b):補圖貼回真實 Award spine 場景,headless 動畫截圖比對](s4-inpaint-spine-render-compare.md) —
  新增 `tools/mesh_gen/atlas_patch.py`(`atlas_crop.py` 逆操作,round-trip 自我驗證 5 region
  全 `max_diff=0`)、`tools/mesh_gen/s4_spine_render_harness.html`(新的 headless 渲染
  harness,多頁 atlas 正確支援——`spine_inspector.html` 的 textureLoader 固定回傳同一張貼圖,
  對 Award 雙頁 atlas 會讓其中一頁全部貼錯圖,故不可共用,只新增不改動該檔)、`tools/mesh_gen/
  s4_award_screenshot_compare.py`(orchestrator)。跑通 `機器人拆件/左手`:atlas 解析度挖洞→
  1b 盲選補丁(`nearest` 勝出)→貼回 `Award.png` 副本→`Award_Legend_In`/`Loop` 11 個時間點
  截圖比對。**踩坑**:相機不能只用 setup pose 框(爆衝動畫會把材質甩出偏移的視野),改成先
  跑全部取樣時間點的姿態包圍盒聯集再固定相機。**核心結果**:(1) 全場景像素比對差異只有
  205px 且精確落在目標 slot 範圍內,其他 40+ slots 零差異,證明雙頁貼圖路由正確;(2) 該材質
  在此相機框架下只佔全場景 ~0.5~0.6% 面積;(3) 兩個獨立時間點 10x 放大人眼複查:候選7已知
  的「高頻細節丟失/奶油糊」瑕疵仍在,但不構成一眼可見的接縫/破洞/色差。**誠實限制**:單一
  材質/單一 seed/單一盲選方法;相機框架未對照真實遊戲實機顯示縮放比例。未改動
  `spine_inspector.html`/`inpaint_eval.py` 等既有 production 代碼。
- [S4 候選16路徑(b)第二案例:機器人拆件/身體,驗證 rotate=true 路徑(chunk 24)](s4-inpaint-spine-render-compare.md#第二個案例機器人拆件身體chunk-242026-09-01驗證rotatetrue路徑) —
  沿用 chunk 23 通用工具重跑,不改動任何 production 代碼,只換 `--slot`/`--att-name` 參數。
  選 `身體` 是因為其 atlas region `rotate=true`(`左手` 是 `rotate=false`),之前只驗過非
  旋轉路徑。**核心結果**:(1) 全 11 個時間點截圖逐像素比對,差異像素 100% 落在目標 slot
  螢幕框內、零外洩——首次在真實 spine-webgl 渲染管線下驗證 `atlas_patch.py` 的旋轉還原
  正確,不只是 `--selftest` 的靜態自測;(2)「高頻細節丟失但不構成一眼可見穿幫」結論可攜到
  第二個材質,即使其實際螢幕佔比(~1.0~1.1%)是 `左手`(~0.5~0.6%)的近兩倍。
- [S4 候選16路徑(b)第三案例:機器人拆件/光暈,第三種材質類型(chunk 25)](s4-inpaint-spine-render-compare.md#第三個案例機器人拆件光暈chunk-252026-09-01第三種材質類型平滑漸層) —
  沿用同一套工具重跑,補齊三種材質類型覆蓋(機械紋理×2 + 平滑漸層×1)。**核心結果**:(1)
  零外洩驗證通過;(2) 差異量級(`mae_0_255` 0.01~0.04)比前兩個機械紋理案例(0.9~1.05)
  低約兩個數量級;(3) 實際螢幕佔比(3.4~7.3%)是三案例中最大的,但 8x 放大人眼複查仍完全
  看不出差異——排除「佔比小才不明顯」的替代解釋,支持「材質紋理複雜度才是決定因素」的既有
  結論(候選0/8/10)。候選16路徑(b)三種材質類型覆蓋完成,達成初始目標。

- [S4 里程碑審查:切圖+補圖是否已達成自然收斂點(chunk 26,結論:核心研究問題已閉環)](s4-convergence-review.md) —
  依 chunk 25「下一步」指定執行的 C 類里程碑審查,綜合盤點既有 25 個 chunk,未新增量化實驗
  /未改動 production 代碼。逐項清點原始使命(切圖可靠性/補圖評估器/CPU補圖能力邊界/1a-1b邊界
  實戰意義/LaMa投資值不值得/分類法有效性/類別2歸屬)後**確認每一項都已有交叉驗證的答案**,
  剩餘候選15(alpha_taper trade-off)、候選17(headless生成式補圖需API key授權)性質是「答案
  已有、待裁決是否套用」的執行層決策,不是研究缺口。**建議**:S4 核心目標已達成,維持
  `ACTIVE` 但降低排程優先度,資源轉向 S1/S2/S3/S5(符合 `PLAN.md` 既有槓桿排序);不建議標
  `DONE`(候選15/17 仍是合理後續工作,且未來接上 S1/S5 pipeline 可能冒出新材質類型)。三項
  具體決策點(候選15/17/排程方向)彙整交還使用者裁決。

- [S4 候選17:gpt-image-2 headless 補圖第一次真實驗證(chunk 35)](s4-inpaint-candidate17-gptimage2.md) —
  使用者授權 API key + 放行網路政策後,新增獨立(不依賴 Photoshop)呼叫模組
  `s4_openai_client.py` + 用量儀表板 `s4_usage_dashboard.html`,對已知 1a 全 fail 的機械
  紋理材質(左手)跑第一次真實測試。**關鍵發現**:1a 逐像素 ssim 依然 fail(0.274,同量級於
  LaMa 的 0.260),但**視覺上完全看不出破綻**(材質風格/反光/明暗全部一致),1b 三指標是
  本專案至今最佳(tone_gap 5.04)——矛盾的根源是 1a 用逐像素比對 gt 的方法論,對「生成風格
  一致但形狀不同的合理替代方案」這種生成式輸出的本質不公平,可能從一開始就量錯了維度。
  n=1,未做正負對照校準,建議下一步先幫生成式方法設計專屬評分方式(1b 或 vision-proxy),
  再擴大樣本。

- [S4 AI 補圖 Viewer:純瀏覽器端 Photoshop 插件替代品(chunk 36,viewer 主線)](s4-ai-viewer-tool.md) —
  使用者要求不被 Photoshop 綁定的「視覺化即時切圖補圖工具」。關鍵前提驗證:
  `api.openai.com` 對 CORS preflight 回傳 `access-control-allow-origin: *`,證實瀏覽器
  可以直接跨來源呼叫 OpenAI API,不需要中介後端。新增 `tools/mesh_gen/s4_ai_viewer.html`
  (載入圖層→畫遮罩→prompt→直接呼叫 API→結果比對→套用/下載,key 只存本機
  localStorage),用 Playwright mock API 呼叫驗證前端邏輯(未打真實付費 API)。同時建立
  `.claude/skills/spine-asset-request/SKILL.md`(初步版):把「使用者描述動畫需求→判斷
  缺口類型→驅動切圖/補圖工具→驗證→記錄」的既有工具串成一套可重複流程,含缺口分類表、
  CPU優先/生成式後補的決策順序、以及誠實列出目前無法自動處理的情況(視角外推/平圖拆件/
  生成結果像素漂移)。

- [S4 viewer 路線圖 + V1:PSD 純瀏覽器端解析完成(chunk 37,次要能力,見下方撞號說明)](s4-viewer-plan.md) —
  chunk 34 使用者裁決的 viewer 方向拆解為 V1~V5 有界工作塊,本次完成 V1:
  `tools/mesh_gen/psd_viewer.html`(單檔,ag-psd 直接在瀏覽器端解析原始 .psd,圖層樹+
  composite+逐圖層 metadata,`window.psdViewerTool` Phase-2 API)。**選擇這個工作塊的
  原因**:候選17下一步需要真的呼叫 API 才能擴大樣本,但本次排程 session 環境變數沒有
  `OPENAI_API_KEY`(使用者對話中貼的 key 只在當次暫存變數用完即清,不會被下個 session
  繼承)——結構性無法繼續,故轉向不受此限制的 viewer。**驗證**:Playwright headless
  (page.route 攔截 CDN 請求到本機 `npm pack` 下載的 vendor 副本,僅測試手段,production
  仍走真 CDN)對 `robot_parts.psd`(5層)/`Symbol_Ww.psd`(18層)兩份真實素材,逐圖層
  bbox/名稱/composite 與獨立的 Python `psd-tools` 地面真值交叉比對,結構與 bbox 100%
  相符;composite 像素比對改用 premultiplied-alpha(踩到一個跟 `CLAUDE.md` PMA 雷點
  同構的校準坑——raw RGBA 比對會被透明像素不具意義的 RGB 值污染出假差異,premult 後
  兩份素材 mean diff 僅 0.03~0.04/255)。**⚠️ 撞號說明**:此工作塊與 chunk 36 是兩個
  並行 session 從同一份 chunk 35 狀態各自獨立做出的,`git push` 時才發現——chunk 36
  時間較早、使用者直接指示、功能更完整(mask+API呼叫+skill),視為 viewer 主線;本篇
  是不同架構選擇(瀏覽器端直接解析原始 .psd,而非吃 Python 匯出的 manifest+PNG),保留
  作為獨立驗證過的次要能力,不建議視為主線必經步驟。**誠實限制**:未做互動式顯示/隱藏
  重繪、未測巢狀 group 素材、生產環境 CDN 可達性無法在此容器驗證。同時記錄:候選17若要
  在自動化排程下持續推進,需要使用者把 API key 設成持久化的 environment secret,而非
  每次對話貼一次。

- [外部知識吸收:GenieLabs `spine-animation-ai`(開源 Claude skill,chunk 38)](s4-genielabs-spine-ai-knowledge.md) —
  使用者分享 GitHub 連結,評估能否優化 `spine-asset-request` skill。**⚠️ 授權 PolyForm
  Noncommercial 明確禁止商業使用**(本專案 lula slot game 屬商業),本檔只做知識萃取,不
  複製任何程式碼。兩個對本專案有價值的**未驗證候選**:(1) `split_character.py` 的思路——
  不對原圖做語意分割,改請生成式模型把角色**重繪**成「部件已分離、留白、白底」的乾淨版面,
  再用簡單 OpenCV connected-components 分割,直接回應本專案「平圖自動拆件 CPU 到頂」的既有
  死結,原理上可換我們已打通的 gpt-image-2 嘗試同一招;(2) `position_parts.py` 的
  SIFT+RANSAC 特徵匹配自動擺位+遮擋投票定 z-order,對 S5(骨架半自動)是互補候選,含具體
  調校參數(contrast threshold 0.02/Lowe's ratio 0.80/RANSAC≥4 inliers/縮放0.3~3.0x/
  旋轉±20°)。已同步更新 `spine-asset-request/SKILL.md` 標註這兩個候選路徑(明確標示
  「未驗證」+「授權限制不可抄程式碼」)。提醒:該專案鎖定 Spine 4.2 JSON 格式,與本專案
  Spine 3.8 語法不通用,只有概念層(preset generator/bezier緩動/相位差follow-through)可
  轉移。

- [S4 AI Viewer v2:新增切片/拆解/需求精靈(chunk 39)](s4-ai-viewer-v2-slicing.md) —
  使用者要求 viewer 補上拆圖能力(目前只有補圖)。在既有主線 `s4_ai_viewer.html` 上擴充
  成 4 分頁(不另開新檔):**切片**——沿用 chunk 37 驗證過的 ag-psd 解析,拖 .psd 原檔即可
  在瀏覽器端列出圖層並逐一下載 PNG,不需伺服器/Python;**拆解(實驗性)**——萃取自
  GenieLabs `split_character.py` 的思路(獨立重新實作,不抄程式碼):請 gpt-image-2 把
  平面角色圖重繪成「部件分離、留白、白底」版面,再用瀏覽器端 8-connected components
  演算法分割,UI 明確標示「未在真實素材驗證過」;**需求精靈**——對照
  `spine-asset-request/SKILL.md` 決策表做成可點選介面(規則式,不呼叫 AI 不花錢),選情境
  給建議+一鍵跳轉分頁。5 組 Playwright 互動測試全過(tab切換/補圖回歸/真實PSD切片/合成圖
  分割準確偵測3個部件/需求精靈跳轉),全程 mock 真實付費 API 呼叫。誠實限制:拆解功能的
  核心假設完全未經真實 API 呼叫驗證;需求精靈是規則表非智慧規劃。

- [S4 AI Viewer v3:統一主素材架構(chunk 40)](s4-ai-viewer-v3-unified.md) — 使用者要求
  補圖/切片/拆解對焦到同一份已載入檔案,不要各別上傳。拿掉拆解分頁獨立的 file picker,
  改成單一「主素材」狀態(`setMainAsset()` 為唯一寫入點)持續顯示、跨模式共用;新增
  「◆整體(composite)」偽圖層列,PSD/manifest 載入後自動選取顯示。**寫測試時抓到一個
  真實 bug**:遮罩畫布只在「切換到補圖模式」時才被 JS 啟用互動,但補圖是頁面預設模式,
  從未觸發那個切換事件,導致剛載入頁面時遮罩根本畫不出來(肉眼看畫面完全正常,只是滑鼠
  事件被吃掉)——已修正(HTML 初始就帶 active class)並重新驗證。5 組 Playwright 測試
  全過,含「切換模式主素材不重置」「拆解無需另外上傳直接讀主素材」「composite/圖層來回
  切換」等新架構專屬驗證,全程 mock 付費 API。

- [新測試素材:「九尾・焰蓮」角色設定圖,高複雜度人物轉spine課題(chunk 41)](s4-highcomplexity-charsheet-jiuweiyanlian.md) —
  使用者對話貼圖要求提取角色分析拆解,定調為「高複雜度人物轉spine」新課題,跟既有素材
  (機器人拆件/Symbol_Ww)複雜度區隔。**取檔手法**:對話貼圖無現成存檔工具,改掃 Claude
  Code session 的 JSONL 逐輪記錄找 base64 image content block 解碼復原(可重用技巧)。
  存檔 `assets/jiuwei_yanlian_ref.webp`(完整資料表)+ `assets/jiuwei_yanlian_char_crop.png`
  (裁出主圖,座標 0%,3%,45%,61.5%,視覺疊代裁出,OpenCV 自動偵測面板框線失敗)。**內容
  解析**:多面板資料表,最有價值的不是主圖本身——三視圖(正/側/背)直接解掉「情境2視角
  外推」難題、表情設定(6張)可直接支援spine臉部slot切換做法。**難度評估**(肉眼判斷,
  未實驗):九尾狐尾同色重疊是「同材質語意召回0」的教科書案例,長髮跟尾巴同色系、雙臂
  半透明材質都是額外難點,比既有測試素材複雜一個量級。本次只完成取檔+裁圖,未進行任何
  拆解實驗。

- [拆解功能真實失敗案例:預設prompt寫死人形假設(chunk 42)](s4-decompose-prompt-bug-wings-case.md) —
  使用者用 viewer 拆解分頁對一對機械翅膀跑真實付費呼叫,**輸出完全不相干**(回傳一套黑色
  皮甲人形部件,跟翅膀毫無關係)。讀程式碼確診根因:拆解分頁預設 prompt 寫死
  「separate the head, torso, arms, and legs/feet」,假設主體是人形角色,對翅膀這種非
  人形輸入直接文字內容矛盾,模型選擇跟著文字走、忽略實際輸入圖——**是預設 prompt 設計
  疏失,不是模型隨機失效**。已修正:prompt 改主體無關通用版本+明確錨定語句(禁止替換
  主體);順帶修正 size 下拉未依輸入長寬比自動建議的次要風險。Playwright 驗證邏輯正確
  (mock API,未花真實費用),但**新 prompt 本身尚未經真實付費呼叫重新驗證**。提醒候選17
  「拆解」子功能與「補圖」子功能呼叫模式完全不同(整張圖可編輯 vs 局部mask),可信度需
  獨立評估。

- [拆解流程重新分階段:語意分析/使用者決策/幾何裁切/局部修補分離(chunk 43)](s4-decompose-restage-plan.md) —
  承接 chunk 42 翅膀失敗案例,使用者裁示把「拆解」從「AI 一鍵重繪整張圖」改成六階段流程:
  Claude語意分析→列部件/使用者框選確認邊界→純幾何裁切+PSD轉換→GPT只做局部邊緣修補→
  viewer先簡化回只留補圖→做輔助拆圖viewer。**第5點已完成**:`s4_ai_viewer.html` 移除
  切片/拆解/需求精靈,僅留補圖,Playwright驗證無回歸零錯誤。**第1/2點現場示範**:用
  Claude vision(零成本,不呼叫API)分析`jiuwei_yanlian_char_crop.png`,產出結構化
  part list JSON(id/label/confidence/bbox_pct/notes)——對清楚部件(頭/軀幹/四肢/配件)
  信心高,對困難部件(九尾整體重疊、半透明袖子、飄逸拖尾)**誠實回報低信心+說明原因**,
  不假裝有答案,驗證了「用Claude語意理解取代生成式重繪定位」的方向可行。尚待確認:輔助
  viewer(第6點)UI設計、PSD寫入技術路徑(傾向ag-psd的writePsd,未測試)、GPT邊緣修補的
  局部mask設計(可直接複用簡化後補圖介面)。等待使用者確認格式後再建第6點UI。

- [輔助拆圖viewer(六階段第6點)+PSD寫入路徑驗證(chunk 44)](s4-decompose-assist-viewer.md) —
  使用者確認 chunk 43 提案的 part list JSON schema 後,建
  `tools/mesh_gen/s4_decompose_assist.html`:載入單張圖(選填載入 Claude 建議 JSON,
  `bbox_pct`自動換算像素框+信心色)→ 互動式框選編輯(拖曳畫新框/選取/移動/調整大小/
  刪除/改id·label·confidence·notes)→ 匯出使用者確認過的決策檔(`bbox_px`像素座標)。
  純前端零API呼叫零花費。Playwright 用九尾焰蓮真實素材(20個建議部件)完整驗證:建議
  載入換算正確、手動畫框、清單點選、欄位編輯同步、按鈕刪除、鍵盤刪除(含輸入框焦點時不
  誤觸)、匯出JSON結構正確,零JS錯誤。**順帶關閉 chunk 43 留下的技術問題#2**:用
  Playwright 呼叫瀏覽器端 `ag-psd` 的 `writePsd()` 產生 2 層合成 PSD,獨立用 Python
  `psd-tools` 交叉驗證圖層名稱/bbox/像素顏色三項精確匹配——確認 `ag-psd` 讀寫能力足以
  承擔第3點「裁切結果組回PSD」需求,不需另尋替代方案。第3(實際拆解+PSD組裝)、
  第4點(GPT局部修補)仍未開始,等使用者用這個viewer產出真實決策檔後再繼續。

- [研究分流:圖片切割 vs 圖片切片/圖層分解(chunk 45)](s4-cut-vs-slice-research-split.md) —
  使用者要求把「拆解」拆成兩個獨立研究區塊:**切割**(裁部件,邊緣允許破損)vs **切片**
  (單層拆多層,淺層如物件/陰影/光源分離,深層如遮擋物+底下被遮內容分離)。核心判斷:
  切割是空間切分,像素資訊都還在,已有明確路徑(即既有六階段第3點,不需另開新研究);
  切片是訊號分離/反推,依「底下內容是否還在畫面裡」分兩種難度——陰影/光源分離屬於
  訊號分解,原則上CPU傳統方法(反推blend mode數學)可能做到,提出具體構想(色塊分群
  找基準色→反推multiply/screen疊色的alpha)但**未經真實素材驗證**;遮擋物底下內容
  (如墨鏡下的眼睛)像素在原圖裡不存在,必須用生成式inpainting「腦補」,跟情境2視角
  外推同一難度等級,且不能直接沿用candidate17已驗證的「邊緣修補」可靠度結論(mask
  用途完全不同)。純研究筆記,零API花費零production代碼異動。留4個問題請使用者裁示
  (含是否有實際素材需要深層應用,避免投資源在假設性案例)。

- [拆解第3點正式落地:裁切工具+PSD組裝+使用者真實決策檔實測(chunk 46)](s4-decompose-cut-tool.md) —
  使用者裁示「排程上優先區塊一(切割),到一定技術水準再進區塊二」,建
  `tools/mesh_gen/s4_decompose_cut.py`(決策檔→硬邊界矩形裁切→manifest.json)+
  `tools/mesh_gen/psd_node/manifest_to_psd.js`(Node/ag-psd 組回PSD,發現node-canvas
  在此環境裝不起來缺pangocairo,改用ag-psd的imageData純像素陣列介面+pngjs,不需要
  真Canvas)。**自驗閘經歷兩次真實失敗才收斂**:第一版直接照搬psd_slice.py門檻,對
  九尾焰蓮測試素材兩項全fail,畫圖定位根因是該素材無alpha通道(矩形面板裁圖非去背
  角色),孤兒檢查被背景/標題文字大量誤報——不是裁切邏輯錯,是套錯判準;改用
  robot_parts.psd(真alpha)的ground-truth座標回歸測試證實孤兒檢查邏輯本身正確
  (orphan=0.0),並用兩次負對照(拿掉部件重跑)confirm能抓真漏洞、也誠實記錄一個
  盲點(某部件bbox幾何涵蓋另一個被拿掉部件的區域時抓不到)。最終版:AC1硬性、AC2降級
  為資訊性不擋關(矩形窗口邊緣落差是設計本身接受的代價)、AC3對無意義alpha來源自動
  skip。端到端管線(裁切→PSD)用獨立psd-tools交叉驗證通過。**使用者接著提供親自用
  assist viewer調整過的真實決策檔實測**(不是我方草稿)——視覺逐格檢視20個裁出部件後
  誠實發現:多個部件的bleed比「邊緣破損」嚴重得多(head框裝了大半標題文字、earrings
  框幾乎全是臉、choker框主要是裸肩),已超出使用者原本授權範疇,單靠第4點局部邊緣
  修補可能不夠。留給使用者裁決三個方向(接受現況硬做/升級成多邊形選取/認清高複雜度
  人物用更寬鬆標準分階段處理),未自行決定。

- [box-prompted語意分割(MobileSAM)取代矩形裁切(chunk 47)](s4-sam-segment.md) —
  使用者實測矩形結果後明確反對,要求框內精準找不規則輪廓。**候選1 OpenCV GrabCut
  實測完全失敗**(head/choker/earrings三個測試案例全選錯,沒有語意理解,框內顯著色塊
  蓋過標籤指定的小物件)。**候選2 MobileSAM**(Apache2.0商用無虞,CPU可跑~40MB)——
  huggingface.co被org網路政策擋掉,改用raw.githubusercontent.com直接抓到權重(該repo
  少見地把權重直接放repo裡,記錄可重現的下載指令+sha256)+git clone原始碼(非PyPI
  套件)。整合進`s4_decompose_cut.py`(`--contour {rect,sam}`,預設不變)。真實20部件
  決策檔完整測試+**逐格人工視覺複核**(不只信任聚合指標):9個明確正確、2個被自動
  heuristic正確標記為low_confidence、2個是已知本來就難的案例、**5個(25%)是自動
  heuristic完全沒抓到的靜默錯誤**(bodice選到頭髮、sleeve_right選到胸衣等,共同模式是
  框跟鄰近部件視覺內容重疊,SAM選到了鄰居而非自己,且選錯後遮罩形狀乾淨信心不低,
  兩個heuristic都測不出來)。**誠實結論**:比GrabCut好很多,但不是解決方案,是進步——
  25%靜默錯誤率代表pipeline目前不能盲目信任自動輸出,每次都需要人工複核。提出兩個
  未實作的改進方向(SAM原生支援的點提示輔助/收緊決策檔框邊界)供使用者決定是否投入。

- [點提示能否修正SAM靜默錯誤?負面結果+更有用的發現(chunk 48)](s4-sam-point-prompt-investigation.md) —
  使用者選chunk47提案的方向1(點提示)。**在蓋UI前先於Python層直接驗證演算法有沒有用**
  ——第一輪憑印象猜點失敗(方法論有瑕疵,誠實記錄:連自己選的點都可能沒點準,不算有效
  測試)。**第二輪放大逐格目視確認框內容才選點**,意外發現比點提示測試本身更重要的事:
  chunk47統計的5個靜默錯誤裡,**`leg_left`跟`boot_left`根本不是分割問題**——放大一看
  這兩個框裡完全沒有腿/靴子(分別是手+尾巴毛髮、絲帶布料+尾巴毛髮),決策檔框位置從
  一開始就錯了,不管換哪種分割演算法都救不回來,正確修法是回到現有assist viewer手動
  重框,不需要新開發。對真正「框正確但SAM選錯」的案例(bodice/sleeve_right)測試點提示
  (正向點、正向+負向點組合共4次嘗試)**全部沒有解決**,即使點是目視放大確認過的精準
  位置。**誠實結論**:點提示在這批測試案例上沒有展現可靠修正能力,原因未確認(MobileSAM
  的TinyViT表達力較弱?或這批素材本身結構性困難?完整版SAM未測試,是唯一還沒排除的
  技術變因)。**沒有蓋UI**——中途加的點選UI骨架驗證無效後已用`git checkout`還原,repo
  無殘留半成品。把chunk47的「25%靜默錯誤」修正拆解為:2個是決策檔框位置錯誤(現成
  修法)+3個是真正演算法歧義(目前無解)。留3個未執行選項給使用者裁決:先修2個錯誤框
  (零成本)/對剩下3個接受人工處理/測試完整版SAM(成本高很多,需使用者先確認)。

- [修正leg_left/boot_left決策檔框位置錯誤(chunk 49)](s4-decompose-box-fix-legs.md) —
  執行chunk48留下的選項(a)(零成本、唯一已知有效的改進動作),無活人裁決依既有慣例
  執行不需授權的選項。**追溯錯誤來源**:chunk46-48用的使用者手動確認決策檔未持久化
  進repo,改查repo裡持久化的`suggestions.json`(chunk43我自己的原始草稿),換算
  `leg_left`/`boot_left`的`bbox_pct`→像素,跟chunk48報告的錯誤座標完全吻合——確認
  錯誤從chunk43就已存在,使用者調整決策檔時沒改到這兩格。用網格疊圖工具放大檢視來源
  圖,發現兩腿在畫面上緊貼重疊、肉眼分不出左右腿分界,靴子同理只有單一連續靴筒輪廓;
  比照已驗證正確的`leg_right`/`boot_right`(框住連續膚色/靴筒右半),把兩個錯誤框改
  框到左半部,confidence從high下修為medium並記錄材質限制。自驗:20部件`--contour rect
  --eval`AC1 pass,逐格複核修正後裁圖確實是大腿膚色/黑色靴筒(不再是手/布料+毛髮)。
  **誠實限制**:框位置修對後,`leg_left`/`leg_right`裁出的內容仍是同一團連續膚色的
  左右兩半(兩腿本來就視覺重疊、不可分,是素材限制不是分割問題);本次驗證用的20部件
  決策檔不是chunk46-48那份使用者手動調整過的真實決策檔,不能延續其統計數字;未重跑
  `--contour sam`(容器未持久化MobileSAM權重);`hand_right`框未對準問題本次未修正。

- [修正hand_left/hand_right決策檔框位置錯誤(chunk 50)](s4-decompose-box-fix-hands.md) —
  承接chunk49做法,獨立檢查chunk48留下的第三個「框有問題」案例`hand_right`(換算
  `suggestions.json`像素框跟chunk48報告的錯誤座標幾乎完全吻合,確認同樣是chunk43草稿
  就錯),並在複查中**額外發現`hand_left`也是同類錯誤**(先前未被任何chunk標記——
  chunk47用未持久化的真實決策檔判定`hand_left`「明確正確」,但`suggestions.json`這份
  持久化草稿裡的框其實完全落在毛髮紋理上、跟真實手部位置不重疊)。用網格疊圖工具找出
  兩隻手實際位置後改框(手腕紅色纏繞絲帶+完整五指),confidence從high下修為medium。
  自驗:20部件`--contour rect --eval`AC1 pass,逐格複核修正後裁圖確實是完整左手/右手
  (不再是毛髮紋理/符紙標籤+白紗)。**誠實限制**:驗證用決策檔仍非chunk46-48真實那份,
  不能延續其統計數字;`hand_left`的落差**提高一個疑慮**——`suggestions.json`草稿裡目前
  沒被回報過問題的其餘部件也可能有同類「使用者當次修好但未持久化」的落差,不能只靠
  「沒被回報」就假設框是對的;未重跑`--contour sam`(容器未持久化MobileSAM權重)。

- [修正head/fox_ears/hair_front/earrings/choker決策檔框位置錯誤(chunk 51)](s4-decompose-box-fix-face.md) —
  承接chunk50留下的候選項,對`suggestions.json`剩餘未驗證部件全部裁圖複核(先前
  chunk47-50只查過下半身手/腿/靴子),盤點角色頭/頸部一帶,發現**5個部件框全部對不準**
  (`head`/`fox_ears`/`hair_front`/`earrings`/`choker`,原信心多標`high`)——共同模式是
  框大部分落在畫面上方的標題文字/引言文字區域(圖片本身是帶版面文字的角色設定圖,臉部
  從畫面中段才開始),而非鄰近部件內容混淆。用網格疊圖工具定位五官/耳朵/耳環/頸飾實際
  像素位置後改框,confidence從high下修為medium。自驗:20部件`--contour rect --eval`
  AC1 pass,逐格複核修正後裁圖確實是完整臉部/雙耳/髮絲/耳環/頸飾。**誠實限制**:
  `hair_front`跟`head`/`fox_ears`新框大幅重疊,「瀏海」精確語意邊界這個髮型本身沒有
  清楚分界,留待使用者用assist viewer確認;`earrings`只框到畫面上唯一可見的單耳耳環
  (另一耳被長髮遮住);`bodice`/`sleeve_right`/`tag_pendant`/`skirt`裁圖後仍有跟鄰近
  部件重疊跡象,本次未處理(前兩者是chunk48已知的演算法歧異案例,後兩者是新觀察到、
  還沒深入定位的疑慮);驗證用決策檔仍非chunk46-48真實那份;未重跑`--contour sam`。

- [修正tag_pendant決策檔框位置錯誤,複核skirt(chunk 52)](s4-decompose-box-fix-tag-pendant.md) —
  承接chunk51留下的候選項,聚焦`tag_pendant`/`skirt`這兩個chunk51新觀察到、還沒深入定位
  的疑慮(`bodice`/`sleeve_right`維持chunk48已知演算法歧異案例,不重複)。**`tag_pendant`
  確認是同類「框完全落錯」錯誤**——原框裝的是紅色胸衣衣料+金色刺繡紋樣,完全沒框到標籤
  (垂墜符紙木牌)任何一部分,用網格疊圖工具定位實際標籤位置(偏右約74px、偏下約18px)後
  改框,confidence從high下修為medium。**`skirt`複核後判定框正確、不修改**——夾帶的手/
  前臂/大腿是矩形框裁切非矩形重疊人形素材的正常bleed,跟「框完全沒碰到目標」是不同性質
  問題,`notes`記錄複核結論避免後續重複判斷。自驗:20部件`--contour rect --eval`AC1
  pass,從實際pipeline輸出(非ad-hoc裁圖腳本)複核兩張裁圖確認結論。**至此chunk47-52
  累計已對20個部件全部至少裁圖複核過一次**(`bodice`/`sleeve_right`除外,兩者是已知
  案例非未檢視),「框完全落錯」類問題目前已無新的未檢視候選。

- [九尾焰蓮拆解:第一份完整組裝PSD(chunk 53)](s4-decompose-first-production-psd.md) —
  chunk47-52已把`suggestions.json`框位置修正到位但每次只驗證單一部件裁圖,從未真的
  組出一份.psd交付物。本次複用chunk52修正後的決策檔快照,跑完整第3點pipeline
  (`s4_decompose_cut.py`→`manifest_to_psd.js`)產出`jiuwei_yanlian_decompose.psd`
  (20圖層)。自驗三項皆可重跑量化檢查:AC1裁切20/20產出;AC2用psd-tools重開PSD逐圖層
  比對manifest的name/offset/size**20/20相符**;AC3每圖層`composite(force=True)`跟
  裁圖PNG逐像素比對**20/20 `max_diff=0`**(位元級無損round-trip)。**誠實限制**:這份
  PSD保留`bodice`/`sleeve_right`(演算法歧異)/`hair_front`(語意邊界)三個已知問題
  原樣未解,是「目前最佳框」快照非最終定案;邊緣bleed按chunk46既有授權原樣保留;未做
  第4點GPT局部修補(需API key授權,同候選17阻塞點)。

- [框位置修正後重跑--contour sam,驗證是否解決靜默錯誤(chunk 54)](s4-sam-rerun-after-box-fixes.md) —
  chunk47-53每次都記錄「未重跑--contour sam」,本次補上。用chunk53定案決策檔重跑SAM
  分割:**chunk49-52修正的5個部件**(`leg_left`/`boot_left`/`hand_left`/`hand_right`/
  `tag_pendant`)這次SAM分割**全部正確**,證實框從一開始沒框到目標這類錯誤,源頭修正
  框位置後SAM不需任何演算法改動就能正確分割。已知「框正確但SAM選錯鄰居內容」案例
  (`bodice`/`sleeve_right`)修框後依然失敗,確認是SAM能力限制非框問題。**新發現**:
  `skirt`(chunk52確認框正確)首度測SAM,選到皮膚而非裙擺紅布,heuristic未攔截;
  `head`(chunk51正確框)這次被heuristic正確攔截(fragmented),確認是分割本身在
  臉部/髮絲邊界失效非框問題;`hair_front`失敗具體化了已知的框重疊問題。統計:20部件
  仍有~4個(20%)落在「框正確、SAM選錯」模式,跟chunk47的25%同量級——框修正解決
  「框完全落錯」類錯誤,未解決SAM本身核心限制。未改動任何production代碼。

- [對skirt測點提示,正面結果(chunk 55)](s4-sam-point-prompt-skirt.md) — 承接chunk54
  候選1,`skirt`是chunk54新發現的靜默錯誤(選到皮膚非裙擺紅布),跟chunk48已測4次無效的
  `bodice`/`sleeve_right`材質/重疊模式不同,值得獨立測試。**結果:點提示對skirt有效**,
  跟`bodice`/`sleeve_right`負面結果不同。先重現baseline失敗(`fg_ratio=0.196`,同
  chunk54數字),放大確認裙擺布料/皮膚座標後測5種點提示組合(2正向點、正向+負向、3種
  不同座標的單一正向點)**全部成功**——單一正向點就足夠,選出乾淨單一連通元件的裙擺
  輪廓,`fg_ratio`穩定落在0.44~0.46。結論:「框正確、SAM選錯」症狀底下至少有兩種病因
  (候選物件特徵空間離目標近如bodice/sleeve_right→點提示救不了;候選物件特徵空間差異
  夠大只是純box prompt缺方向性如skirt→加一點就夠),不能只看症狀就預判點提示有效性,
  需逐案實測。**未改動任何production代碼**(`s4_sam_segment.py`尚不支援點提示參數),
  新增候選:把點提示接線進production(decision JSON schema+assist viewer UI+
  `s4_decompose_cut.py`),讓skirt真正在正式流程被修正。

- [SAM點提示接線進production(chunk 56)](s4-decompose-assist-viewer.md#sam-輔助點-ui-chunk-562026-09-06新增) —
  承接chunk55,把「點提示對skirt有效」從ad-hoc驗證腳本接線進production:`s4_sam_segment.py`
  的`segment()`加選填`points`參數,`s4_decompose_cut.py`讀決策檔新增的選填`points`欄位,
  `s4_decompose_assist.html`編輯面板加正向/負向點UI(畫布點擊加點,可逐點刪除,匯出時
  非空才寫入,向後相容)。**production端到端驗證**(非ad-hoc腳本):用chunk53決策檔分別
  跑無點/加點兩版真正的`s4_decompose_cut.py --contour sam --eval`,加點版`skirt`
  `fg_ratio=0.4478,n_components=1,largest_component_frac=1.0`跟chunk55一致,其餘19
  部件`sam_info`逐欄位比對兩次執行完全相同(純加法無回歸)。誠實限制:未跑Playwright
  測新UI(語法檢查+手動審查代替);驗證用決策檔是臨時檔,不是拿去組裝的正式快照。

- [九尾焰蓮拆解:第二份完整組裝PSD,skirt點提示正式落地(chunk 57)](s4-decompose-sam-production-psd.md) —
  承接chunk56留下的唯一候選:把skirt的點正式寫進官方決策檔快照(chunk53基準+
  `skirt.points`,逐欄位比對確認其餘19部件與基準完全一致),重跑完整`--contour sam`
  pipeline組出第二份production PSD(`jiuwei_yanlian_decompose_sam.psd`,20圖層)。
  自驗:skirt分割結果與其餘19部件`sam_info`皆與chunk56的驗證結果完全重現;AC1裁切
  20/20;AC2圖層name/offset/size 20/20相符;AC3改用premultiplied-alpha比對後
  20/20`max_diff=0`(**踩到一個新坑**:straight RGBA直接比對在SAM遮罩產生真實透明
  像素時會被alpha=0處未定義的RGB雜訊誤判成回歸,改用premultiplied比對才是SAM/非
  矩形裁切場景下正確的round-trip驗證法)。`bodice`/`sleeve_right`/`hair_front`/
  `head`/`sash_train`五個已知問題部件視覺複核維持chunk54已知狀態,無新回歸。這份
  SAM版PSD跟chunk53矩形版是平行產出非取代關係,各有取捨(SAM版輪廓更乾淨但5個部件
  不可信;矩形版全部部件可靠但有bleed)。

- [head/sash_train點提示測試,發現第三種失敗病因(chunk 58)](s4-sam-point-prompt-head-sashtrain.md) —
  對chunk47/54起被heuristic正確標記`low_confidence`(fragmented)、從未測過點提示的
  `head`/`sash_train`補測。**兩者點提示皆有效**:`head`最佳版本
  `fg_ratio=0.2447,n=3,largest_frac=0.8169`;`sash_train`
  `fg_ratio=0.3013,n=8,largest_frac=0.998`,皆從`low_confidence=true`轉為`false`。
  **發現第三種病因**(不同於bodice/sleeve_right的「候選全選錯」、skirt的「純box缺
  方向性」):box-only的3個候選遮罩裡,乾淨/單一連通的候選其實已經存在,只是不是
  `argmax(scores)`選中的那個——點提示的作用是把該候選的分數推高到第一名,而非重新
  指向正確物件。新增候選:「fragmented時自動改選largest_component_frac最高的候選」,
  可能比點提示更便宜(不需人工),但樣本僅2案未實作。**已落地**:疊加進chunk57基準
  產出第三份production PSD(`jiuwei_yanlian_decompose_sam_v2.psd`),AC1
  20/20、AC2圖層geometry 20/20相符、AC3 premultiplied-alpha 20/20`max_diff=0`,其餘
  18部件`sam_info`逐欄位比對零回歸。`bodice`/`sleeve_right`/`hair_front`三者原樣未解。

- [候選重選策略:fragmented時自動改選largest_component_frac最高候選,已落地(chunk 59)](s4-sam-candidate-reselect.md) —
  承接chunk58未實作候選(樣本僅2案),擴大測試到5個已知案例。**結論:策略有明確
  適用邊界**——只解決「乾淨候選存在但未被argmax(scores)選中」這種失效模式
  (`head`/`sash_train`型,兩案皆修正成功),對「所有候選內容都選錯」的失效模式
  (`bodice`/`sleeve_right`/`skirt`型)完全無效,`bodice`案例還證實了chunk58的疑慮
  ——largest_frac最高的候選有時內容反而更離題(視覺複核是手臂皮膚而非胸衣)。**零
  回歸落地**:gate條件本身保證只在原選擇已判定`fragmented`時才嘗試重選,`skirt`/
  `bodice`/`sleeve_right`從未觸發此判定故不受影響;真實驗證(拿掉chunk58決策檔裡
  head/sash_train的points、重跑完整20部件`--contour sam --eval`)顯示兩者不需點
  提示就自動修正(`auto_reselected:true`),其餘18部件`sam_info`除多一個
  `auto_reselected:false`欄位外逐位元相同。已改動`s4_sam_segment.py`生產代碼。

- `s4-manual-cut-tool.md` — 人工分割輔助工具(`s4_manual_cut.html` + `--contour manual`)。
- `s4-gptfill-api-key-setup.md` — gpt-image-2 API key 設定指引(含 `s4_openai_check.py` 免費預檢)。
- 補圖需求清單(九尾狐 v3):`knowledge/s4-inpaint-requirements-jiuwei-v3.md`
- `s4-cpu-fill-jiuwei-v3.md` — 九尾狐 v3 低難度件 CPU 補圖批次:1b 閘在外推情境鑑別力不足、hair_main 需重切 (chunk 305)
- `s4-bridge-protocol.md` — Codex bridge 協定、任務包產生器、tails_mass 決策 A (chunk 306)
- `s4-sam-recut-v4.md` — SAM 重切 v4:交叉靴多邊形分離、長髮圖層減法;SAM 對同材質/淺色相鄰物件的局限 (chunk 308)
- `s4-bridge-round1-results.md` — bridge 第一輪 5/6 成功、目視覆核決策、外推任務閘的局限、PSD v5 (chunk 309)
- `s4-rig-v1-idle.md` — 19 切件+rest 層 → Spine Idle 實證 5 輪;bleed-under 墊層;殘縫在整塊尾巴 → 單條尾巴生成 (chunk 337)
- `s4-rig-v2-chain.md` — 骨鏈 weighted mesh(尾/髮)、接縫評估器 AC3s(per-slot 扣自身天然縫,已正負對照校準)、隱藏補圖區自寫 Poisson 銜接;v1→v2 接縫 46/45→12/3 (chunk 338)
- `s4-crossed-legs.md` — 交疊雙腿:腳錨地 weighted mesh、前靴鏡像逐列補完後靴、大腿切件歸屬修正;±2.5° 接縫 475→12 (chunk 339)
- `s4-rig-v3-cloth.md` — 披帛/寬袖骨鏈 mesh、布料評估器 AC6(精確頂點 bend + 末梢 lag,光流版誤校準已棄)、擺幅上限由後方尾巴補圖範圍決定 (chunk 340)
- `s4-rig-v4-fragments-black.md` — 2× 布料無縫:真因是 SAM 游離碎片(hair_main 83px 在尾巴凹口)→ `s4_fragment_reassign.py`;AC4 改 per-slot(可見像素,k=1.475 換算);AC7 隱藏底墊黑斑(underfill inpaint 把透明黑 RGB 當來源)6965→0 (chunk 341)
- `s4-rig-v5-swish.md` — 第二支動畫 Tail_Swish 泛化:rest_tails_r 只能 Idle 幅;尾巴扇形改徑向環帶 + 低中心 pivot(fold 26→0);新 AC8 mesh 剪切閘、AC3s_c(攜帶天然縫/非關節分離)、AC9 隱藏內洞;離線 LBS 掃描 `s4_chain_sweep.py` (chunk 342)
- `s4-rig-v6-texture.md` — chunk343:曝光圖(哪些隱藏像素會被看見)、AC5t 紋理閘(校準)、exemplar+EM 補圖、α 半透明裂縫(反推定位)
- `s4-rig-v7-orphans.md` — chunk344:無主像素認領(原圖有內容但無圖層)解尾巴暗點(渲染孔 −76%)、AC9r 渲染封閉孔、AC3b 補洞後基準修正(--setup-gap-ref + s4_gap_delta 0 新增)、直切閘校準失敗而棄
- `s4-rig-v8-headtilt-ac6v2.md` — chunk345:AC6v2 角度相位 lag(徑向,校準誤差 ≤0.004;v1 lag 0.0 是量法錯)、第三支動畫 Head_Tilt 抓到頭頂髮綁 chest → rest_head + 接縫底墊帶(AC3s_c 102→1)、gap_delta --opaque-only
- `s4-rig-v9-armsway-ghost.md` — chunk346:第四支動畫 Arm_Sway(右袖未切 → 右臂限 Idle 幅)、AC10 幽靈複本閘(marker 渲染追像素來源,setup 負對照 0;band 2/foreign 25 校準)、rest 去重(setup 不變,三舊動畫幽靈 −30%)
- `s4-rig-v10-force-dedup-hcut.md` — chunk347:rig_v9 吊牌/右手重影實際未解(色差判定漏一半)→ 結構判定強制去重 `s4_force_dedup.py`(band 0)+ **AC10t**(正對照 483→0,四動畫全 0)、**AC11h** 水平直切線閘 + rest_sleeve_r 下緣權重漸變(9.13→−0.66);羽化/逐列切兩法失敗原因
- `s4-rig-v11-vcut.md` — chunk348:x=330 垂直切線 AC11v(幾何精確滑移閘,影像配準 1.67px 雜訊而棄)+ chain `anchor2` 第二錨(rest_sleeve_r 左緣綁 chest,s_scale 60):Arm_Sway 5.54→0.045px,四動畫無退步
- `s4-rig-v12-cut-census.md` — chunk349:硬切線普查 AC11c(全層對、長直線判定、幾何 slip;色差判定被同色異物騙而棄)、揭露 v11 角落隱性退步、三層角落 slip 守恆、長髮 x=261 Head_Tilt 29→4.5px
- `s4-rig-v13-hand-exposure.md` — chunk350:左手擺開曝光區(手形糊塊/白透底邊/淡 α 輪廓線)整區重補 + **AC5h** 區域紋理閘 `s4_zone_gate.py`(同形平移負對照定門檻、hole=close5 α 凹陷);patch_fill 新 `--target_mask/--src_box/--ring/--zone_alpha(_k)`;close 核 11 封天然 BG 楔 → Tail_Swish 真縫 17→188 教訓;AC9r 碎片化假象
- `s4-rig-v14-sleeve-halo.md` — chunk351:前件外緣暗暈轉移(halo_transfer)+ AC12d 攜帶暗邊閘;「暗屬於誰看 setup 上下層」規則表
- `s4-rig-v15-hand-right-claim.md` — chunk352:AC12d 全件普查(暗色比例表、rest_* 不適用)、**GrabCut 漏切末梢認領**(幽靈指尖,AC10t 抓不到)+ **AC10f**(平移機率基準)、region rest 層曝光補圖(`--setup-slots`/`s4_rest_part`/`s4_rest_merge`)、halo_transfer `--interior`、前件開孔要補後層 α 細縫
- `s4-rig-v16-hair-front-mesh.md` — chunk353:漏切普查負結果(`s4_claim_census.py`,GrabCut 吞同色鄰物)、**零骨鏈**(region→mesh 只為切邊 anchor2)、前髮 x=232/x=351/下緣斜切 Head_Tilt Σslip 36→17、帶寬=件寬才過 AC8、黏邊 strength 0.5 保 59% 擺幅
- `s4-rig-v17-rest-head-mesh.md` — chunk354:rest_head 下緣零骨鏈(region 產物也能直接 chain)、**上層切邊要複製下層同像素權重場**(否則錯位只換方向)、耳墜層左緣 x=326 綁 earrings(避三層角落);Head_Tilt 四對 Σslip 25.9→5.1
- `s4-rig-v18-ac12d-comove.md` — chunk355:AC12d 改材料座標 co-move 排除(正/負對照重校)、袖口內側 anchor2 綁 hand_l、**隱藏縫底墊換色**(被蓋住像素是 setup 自由度;抄下層無效、混到 Y≈85)
- `s4-rig-v19-pts-anchor-alpha-bleed.md` — chunk356:anchor2 點集化(census --edges-out)讓下層在上層框裁邊綁上層骨(Head_Tilt 頭部五對 Σ 17→2.3);動起來才出現的 1px 切邊暗線 = straight-alpha 雙線性混入 atlas 黑 texel,atlas 擴色(含打包間隙)+ PMA 真值閘 AC13f(660→≤17)
- `s4-rig-v20-box-crop-reassign.md` — chunk357:AC11c 大項真因 = SAM split box 把鄰件一角框進本件(尾尖在 hair_main、布角在 tails_mass)→ `s4_color_reassign.py` 依色改歸(pink/sat/grabcut);**下層被搬走要 --inpaint 補底墊**(否則跟著擺的洞 52→744,既有閘全看不到);n_fail 四動畫各 −2~−3
- `s4-rig-v21-carry-hole-underlay.md` — chunk358:**AC9c 攜帶缺口閘**(close15 透底孔 vs 上一版 rig + 自身凹口條件;正/負對照校準)、上層件被改歸搬走處的**底墊件**(另立 slot 放下層件之下、只放 setup 已蓋處、no-pink+feather 防殘影)、加輔助件要同步檢查 AC3s_c detach 等依 slot 集合的閘
- `s4-rig-v22-arm-reassign.md` — chunk359:hair_main 含整條左上臂(肩/臂環/上臂袖)→ Lab 色規則改歸 sleeve_left + 夾縫吸收(`s4_gap_absorb.py`,下層平移拷貝重補)+ arm_l 點集錨;sleeve_left|tails_mass 83px 對消失;底墊別名 `_under\d*$`;AC5h 自校門檻漂移教訓
- `s4-rig-v23-offset-refill-alpha-cover.md` — chunk360:平移拷貝配平滑偏移場(AC5h)、alpha_bleed_known 近透明 texel 擴色(AC13f)、渲染 α 非覆蓋率(ALPHA_COVER=1)
- `s4-rig-v24-hand-crop-cool-reassign.md` — chunk361:hand_left 框裁藍灰底 b* 軸改歸(rule cool)+ islands + to-blend 接縫重補;ROI 邊界成新直切、co-move 排除副作用(AC12d 1→38)教訓;AC11c hand_left|tails 39→20px
- `s4-rig-v25-census-nat-shoulder.md` — chunk362:census `--nat` 天然直輪廓排除(ΔE 中位 + L 階符號一致度;正 12/負 4 校準,門檻窗)、rest 框裁遺留塊 `s4_rest_to_layer.py`、頂層搬下層的夾層隱藏底墊 `--clear`(setup 403px 錯教訓);AC11c(nat) 9/11/9/9→7/9/7/7
- `s4-rig-v26-stale-anchor-zero-chain.md` — chunk363:改歸後 stale 錨(rest_torso 舊 head pts 鄰居已換 → 移除)、region 件(skirt/belt)轉零骨鏈 mesh 鄰邊綁下層骨(line 鍵必填、所有鄰邊一次綁);AC11c(nat) 7/9/7/7→5/6/5/5
- `s4-rig-v27-corner-rebind-weight-renorm.md` —— chunk364:三方角點(袖/毛/胸)反綁共用 chest 場;builder `weight_renorm`(Σw 精確 1,改權重 setup 頂點差 0);`s4_anchor_audit.py` 錨鄰居稽核(stale/orphan,正 3/負 0 校準)。
- `s4-rig-v28-copy-weight-anchor.md` —— chunk365:builder anchor2 `copy_from`(下層件在切邊繼承上層件權重場,hfr|rest_torso HT 2.5→0.5);s_scale 不可漏到鄰角;8px 窄件夾兩運動 = 綁定極限需改像素;AC11c(nat) 3/4/3/3→2/3/2/2
- `s4-rig-v29-region-edge-pin-partition.md` —— chunk366:上層 region 件 → 下層切邊 pts 直接綁上層骨(fox_ears/head);s_scale ≥1.5×grid;窄件兩錨 pts 分區不重疊;AC11c(nat) 2/3/2/2→**0/0/0/0**(首次全過)
- `s4-rig-v30-neck-hidden-pad-ac12n.md` —— chunk367:AC12n 頸肩被帶出的隱藏暗(`s4_neck_dark.py`;`--qvis` 反推材料點可見性,三條天然負對照);hfl 藏在 head 下的暗髮底墊換 sleeve_left 色(底墊兼縫背襯不可清 α,r2/r4/r5 開洞);AC12n 6/12/6/6→0/0/0/0
- `s4-rig-v31-arm-speck-slip-regress.md` —— chunk368:改歸殘留碎塊+對位針孔(AC12s、s4_speck_fill)、碎塊移除改變 AC6v2 取樣(頂點配對驗證)、AC11r Σslip 回歸、AC12n 全身負結果

- `s4-rig-v32-foreign-island.md` — chunk369:AC12s 全對普查(s4_speck_census)、異件碎塊歸位 AC12g(s4_foreign_island:顏色判別 + O-over-S + 迭代不動點)、hair_main AC6v2 依賴遠端雜點
- `s4-rig-v33-hair-pinned-band.md` — chunk370:hair_main AC6v2 末梢帶一半是 anchor2 chest 釘住頂點(v32 過關靠遠端雜點撐)→ 評估器 `--pin-bones chest` 排除釘住頂點(正 4/4、負 tip-rot0 / phase=head 0/4);layers 去 `--skip hair_main`,四動畫閘全同 v32、setup 差 0。
- `s4-ac3s-clusterA-underlay-tradeoff.md` — chunk371:AC3s 長期 ❌ 分解(A 髮尾交界 / B 袖尾 / C 腿袖)、底墊補縫↔外漏同像素不同相位(外擴 2614 中 1521 外漏)、新閘 AC14u 底墊外漏(`s4_underlay_leak.py`)、cluster A = 背景口袋視差變寬(負結果,v33 仍 final)
- `s4-ac3p-pocket-clusterB.md` — chunk372:AC3p 口袋變寬分類(合成 128 例校準)+ cluster B 楔尖背襯/降幅負結果
- `s4-rig-v35-rest-foreign-island.md` — chunk373:rest_* 下件碎塊歸位改 rest_fg(O over rest,setup 不變)、迭代搬移需重算 O 足跡;AC12g_r 四動畫 0
- `s4-rig-v36-curve-c1.md` — chunk374:stiffness 量法曲率底 vs 真跳變(`stiffness_true`)、`smooth: catmull_c1` 保形去跳變(四動畫閘全同 v35)、精確 sine Hermite 改形會退 AC3p/AC14u、Swish 尾鏈 phase 掃描負結果
- `s4-exposure-draworder-ac5g.md` — chunk375:`s4_exposed_hidden` 遮擋改只算上層件(舊版底墊也算 → 曝光低估 21%);AC5g 袖擺開曝光區殘影/碎點閘(校準);「臂上緣藍灰點」= 天然碎點密度,去碎點以天然密度為目標
- `s4-alpha-crack-hidden-refill.md` — chunk376:修正版曝光下 tails_mass 隱藏區重補(AC5t 四動畫 ✅)、合併改用渲染合成 α(setup 差 0)、α 裂縫 = 曝光圖盲區(hair_main 交界黑斷線補實)、AC3s 天然縫扣除被裂縫連通放大
- `s4-setup-gap-fill.md` — chunk377:setup 件間透明縫(暗底藏縫,AC1g 綠底指標 1495→140)、最上件 + 測地成長 + 原圖色延伸(最下件延伸退 AC11c、歐氏距離成孤島退 AC12g、k7 退 AC12s/AC9r)、AC3p 跳升以每幀透明縫判真回歸
- `s4-wide-pocket-ac3g.md` — chunk378:亮寬口袋(原圖 L≥13)整塊補滿、動態口袋(袖|裙|腿)不單件補、擺動前件補縫色用 TELEA 自身(原圖暗溝色被袖帶走 = v39 AC12d 回歸)、AC3g 每幀新透明縫閘(opaque-only)、AC9r REF 化;改版必做布林閘全表比對
- `s4-wrong-top-ac1b.md` — chunk379:上層件隱藏補料蓋住下層可見內容(head 蓋領結、袖蓋手環、腿蓋靴口);AC1b 局部錯色塊閘(全域 AC1 掩蓋)、多層清除(單層清會露出第二層補料)、綠底細線 = α 假象
- `s4-motion-wrongtop-ac1m.md` — chunk380:類別碼渲染(V/H + setup 座標)、動作幀 wrong-top 化約為 AC1b + 位移帶、boot 隱藏區純黑重補
- `s4-exposure-mimic-ac5x.md` — chunk381:曝光補料普查、AC5x 擬態蓋件閘(H 用 setup draw order、sheer 紗袖豁免、合成校準)、`s4_mimic_fill` 只補 H 重補(靴 sash 色殘影條);頸部擬態是保護色(補了退 AC12n)
- `s4-gate-blindspot-ac12g.md` — chunk382:stdout-only 布林閘(AC12g)讓 v41–v43 149px 異件碎塊回歸靜默;`--gate-key` 寫入 json、foreign_island 多 pass 不動點(rig_v44)。
- `s4-weird-fill-ac5w.md` — chunk383:(h) 怪補料 = 多色件高斯均值假象;AC5w 環帶局部色域判據(λ 時空距離被洞深混淆)、auto 門檻校準、TELEA 修 2 塊(rig_v45);小塊 TELEA 生新怪塊。
- `s4-weird-pad-sensitivity.md` — chunk384:AC5w ring pad 敏感度(錯位移植正對照、strict near 120 → pad 32–48 平台、pad 32 真資料假陽性、pad 40 敏感度帶閘)、平塊 exemplar 重補(rig_v46)、重跑舊版 all4 覆寫 committed eval 的雷。
- `s4-flat-patch-texture.md` — chunk385:AC5p 平塊紋理閘(ring 同色 HF 能量比、洞心同幾何校準、每件種子)、s4_hf_inject 紋理注入(LP 保色 + V 同色 HF;ew 平來源懲罰)、rig_v47。
- `s4-block-seam-ac5b.md` —— (chunk386)AC5b 方塊硬接縫閘(1px 硬階梯 + 沿邊直線;LP 相干/網格相位/軸向能量三條負結果)+ Poisson 接縫柔化(telea 只把硬縫變軟縫 = 落入閘盲區的假 pass)。
- `s4-long-line-ac5l.md` —— (chunk387)AC5L 長直軸向軟接縫閘(≥32px 軸向 LP 脊;小軟方塊三條負結果)、天然線延續豁免、Poisson --cut 3 軟邊柔化(rig_v49)、skirt 左緣平 tile 目視判可接受。
- `s4-tex-coherence-ac5o.md` —— (chunk388)AC5o 紋理相干崩塌閘(結構張量相干 tile;方向差/短軸向線/平坦三條負結果)、大塊相干搬移負結果(接縫流向相衝)、沿流向 LIC + 流向噪聲 HF 修 tails mosaic(rig_v50)。
- `s4-gap-band-ac12v.md` —— (chunk389)(p) 袖口殘影其實在 V(切件歸屬錯,補圖閘全盲);AC12v 蓋件夾縫帶閘(閉運算夾帶 + 平衡 kNN 投票像 C;正對照召回 0.94)、改歸 C + 流向補 P + 擬態重補(rig_v51);H 輪廓回聲(AC5e)/NN 色距/外緣 rim 三條負結果。
- `s4-veil-tint-ac5v.md` —— (chunk390)(r) 紗袖下 H「紗色調」實為同 L 帶對比壓縮(色度無鑑別力、需 L 匹配 + 空間相鄰 null);AC5v 閘(合成紗罩 t≥0.2 召回 1.0)、L 高頻回復 + 增強後潛伏接縫冒出 AC5L 的陷阱(rig_v52)。
- `s4-veil-tint-ac5v.md`(chunk391 追記)—— (s) 暗件紗罩把 L 推出同帶參照 → 靜默略過(第 4 種 miscalibration:非單調召回);c4 L-lift 修法 + AC5v_t8(T8、群≥5;3-tile 群把天然平滑判 veil 為負結果);boot 端到端注入 T16 盲、T8 抓到(與 AC5w 冗餘獨立)。
- `s4-ref-skip-audit.md` —— (chunk392)(t) 同帶參照「出帶/參照不足 → 靜默略過」第 5 次:AC5p 色偏掃描召回非單調(δ30 0.33、δ60 0)、v52 tails 87/322 tile noref;knn 退路(色距最近 60 V,FP ≤0.037;不限色 'all' FP 0.37 負結果)、揭露袖下平塊 → hf_inject split24/radius260(rig_v53)。
- `s4-mimic-depth-audit.md` —— (chunk393)(u) 第 6 次「參照缺席 → 略過」:AC5x 高斯參照在深 H(離 V >~30–50px)ok=False 不判、AC5w 把像原圖的交給 AC5x → 深處異色蓋件拷貝兩閘皆盲(召回深度 ≥32 為 0;δ=12 分工縫聯集 0.31–0.62);`--fallback ring`(色距最近 ring V)全深度/全 δ 聯集 ≥0.94、天然 FP blob 1/112;v53 真資料無藏缺陷(盲候選 1px)。
- `s4-skip-census-ac12v.md` —— (chunk394)(w) 其餘閘 skip/noref 普查(AC12v 2 帶 356px、AC5b untiled 6235px ≈12%、AC5v 少量)+ 第 7 次「參照缺席 → 略過」:AC12v P 外環 V 缺席 → 帶靜默丟(遮蔽掃描召回 0.97→0.20);`--fallback wide` tier1(P V 6–64px)召回 0.94;tier2(P alpha 含 H)因 H 由 C 周邊補出 → 污染、端到端抓不到 → 只報告。
- `s4-strip-exposure-ac5s.md` —— (chunk395)(x) AC5b untiled 6235px 細條稽核:硬直線判據在細條物理不適用(負結果)、端到端覆蓋矩陣證實 rim/flat/blur 細條 0 閘抓到;AC5s 絕對判 null 失準(真塊 36–74% 旗標、等邊距版 72% 不判 = 第 8 次靜默略過)→ 改相對 v53 基線回歸閘(away20 0.94、chroma 0.84、合法微變 ≤0.06;flat 0.13 已知限制)。
- `s4-strip-mirror-null.md` —— (chunk396) AC5s 絕對判 null 改良負結果:鏡像殼/配對差/輪廓緣段 null 真塊旗標率最好 0.25 vs FP 0.03,旗標全天然 → 維持 delta 閘;稽核 crop 用洋紅底(棋盤底會把針孔看成白點)。
- `s4-pocket-underlay.md` —— (chunk397)(a) 袖|裙|腿動態口袋靜止底墊 pocket_under(每幀透明 400–450→≤7px、setup 與原圖同)+ 新件閘語意(AC14u interior-ok、AC12v 排除底墊、AC1m_r 新件/畫面不變排除);uint8 Lab 溢位雷(rig_v54)。
- `s4-tail-extend-inverse.md` —— (chunk398)(a2) tails 擺開自身右緣露底 → 頂點仿射反推隱藏延伸(Swish 缺口 359→77、setup 不變構造保證);AC9r_ref `--ref-open-ok`、AC1m_r `--ref-excess`(各附對照);保護集與補缺口衝突 = 負結果
- `s4-underlay-trim-clusterB.md` —— (chunk399)(d) cluster B 髮|尾楔尖用 hair_under 反推延伸 + AC14u 外漏反推修剪(rig_v56;跨幀角色互換限制)
- `s4-frame-gated-underlay.md` —— (chunk400)(d2) 幀相依顯示底墊件(rig_v57:hair_under3a/b/c + cfg slot_vis attachment timeline;Swish AC3p core 668→409、0 回歸);key 浮點陷阱、密取樣抓時窗間新孔、seam_carry 名稱 regex 隱性耦合

- `s4-dense-sampling-gate.md` — chunk401:密取樣回歸閘 AC3d/AC14d(4× 幀 vs REF)、aligned 自我一致性、取樣間隱藏孔清單(cluster B 楔 Swish f41 239px)
- `s4-dense-inverse-underlay.md` — chunk402:密幀 work 目錄餵反推 → 取樣間時窗底墊件(rig_v58),hidden 楔 239→83/四動畫三支歸零
- `s4-8x-window-edge.md` — chunk403:8× 時窗邊緣稽核 AC3w(v58 邊緣無閃縫)+ >99 幀靜默截斷雷(seam_pocket/underlay_leak/tail_extend 已修)+ 單 8× 幀楔底墊 rig_v59(Idle/HT/Arm 8× core_max 77/47/84→22/27/19)
- `s4-setup-restore-no-under.md` — chunk404:AC1b no_under 塊 = 件自身 setup 可見像素被改;靜止件 rgb 寫回、擺動前件剪邊 + 暗縫移到下層件(rgb 寫回讓 AC12d 26→58,under 模式 →18);rig_v60 366 項 0 回歸
- `s4-setup-fill-origin.md` — chunk405:AC1b 塊來源分類(self_edit/edge_mix/resample,注入 12/12)、無 median scan 抓細斜線補料、遮擋輪廓暗線刻意提亮(全寫回 → AC5t crack 6→14)、AC5t neg p98 被補料假點撐鬆;AC1bo/AC1f 閘(rig_v61)
- `s4-ac5t-robust-ref.md` — chunk406:AC5t 參照穩健化(原圖參照 + 16 偏移格,淡點擾動 ΔEr_hi 0.038→0)→ AC5t_r 判閘、舊 AC5t 只報告;隱藏區去碎點 = 負結果(74% 改到的是原圖天然像素 → AC5w/AC12v 回歸);rig_v62 = v61 + (102,414) 寫回
- `s4-ac5t-hf-reinject.md` — chunk407:AC5t_r crack tile 補料 HF 重注入(flag tile 補料佔比遮罩 + hf_inject --ef-hi);r2 的 16px 拼貼讓 AC5o ❌ → 還原;rig_v63 四動畫 AC5t_r 皆降、374 項 0 回歸;Idle 剩 ~40% 天然粉毛 tile(需同色局部參照)
- `s4-ac5t-rim-stratify-negative.md` — chunk408:「天然粉毛誤報」假設驗證 —— 同色參照不成立、緣帶分層 `--rim-strat/--edge-pad` calib 過但 E2E 漏 rim crack 與 chunk405 r3 真缺陷 → 不升閘(負結果);真因 = 切圖時遮擋物髮絲烤進 tails 緣帶;原圖 tile hidden 像素 HF 重注入 → rig_v64(AC5t_r 四動畫皆降、setup 0px)
- `s4-occluder-bake-census.md` — chunk409:烤入遮擋物全件普查(`s4_bake_census.py`:draw-order 前件、foreign 色票 kNN/ghost 局部 ΔE;foreign 誤報 ≤1.5%、異材質召回 0.6–0.96、同材質近盲)+ `s4_bake_fix.py` TELEA 補色兩輪 → rig_v65(foreign 1305→742、曝光加權 ghost 12146→2761、AC5t_r 四動畫皆降、setup 0px)
- `s4-island-drop-negative.md` — chunk410:異件孤島/緣帶 foreign 清 α = 負結果(`s4_island_drop.py` + under_like calib 負誤判 ≤1.7%;但 setup 底下件全墊 ≠ 動畫有墊 → leg_left 島 = 動畫縫隙墊料、rim 清 α 四動畫 ~3k px·幀破洞);新 `s4_hole_restore.py` 動畫破洞前置閘;final 仍 rig_v65
- `s4-island-recolor.md` — chunk411:(i3b) 異件孤島「改色不改 α」(`s4_island_recolor.py`:件內座標碼 tag 渲染 → 曝光幀底下合成色幾何中位);leg_left 島 ΔE 24.2→17.7、hair_front_left 32.3→20.9、AC5x worst 33→27、破洞 0、setup 0px → rig_v66;靜態色追不上動態底材(Swish 仍 43.6)
- [S4 census foreign 緣帶塊改色推廣(chunk 412,rig_v67)](s4-foreign-edge-recolor.md) — `s4_island_recolor --mask-npz`;緣帶塊用底下合成色、內部/AC5t_r 監看件不動;leg_left 34→16、boot_left 16→11;374 項 0 回歸
- [S4 hair_main 碎屑孤島改歸屬 + 外緣暈邊(chunk 413,rig_v68)](s4-hair-debris-fringe.md) — 碎屑在 setup 可見 = 原圖暗斑 → 改色/去污破 AC1b、清 α 判破洞;`s4_island_reassign` 寫進底下全墊的 tails_mass → setup 0px、懸浮碎屑消失;新 AC5h `s4_halo_gate`(正對照 125→483)、`s4_debris_hole_check`
- [S4 (i7b) 否定 + 足跡歸因閘 AC-fp(chunk 414,rig_v68 出版)](s4-hair-debris-fringe.md#chunk414--i7b-否定--足跡歸因閘-ac-fp--rig_v68-出版) — hair_under 複製塞不到口袋(剛體骨);`s4_footprint_delta.py` 證明 v68 的 α 變化 100% 在碎屑足跡內(正對照 2 例旗標)→ AC3p/AC3d/AC14u/AC14d 回歸裁決為移除本身,v68 出版
- [S4 環境漂移:curve_tools 路徑搬家(chunk 415)](s4-env-curve-tools-drift.md) — skill 改同步到 plugins/synced 後建檔靜默 ct=None → AC5t_r Idle .093→.115;改多路徑 + fail-loud,v68 基線完全重現;每 session 先 quick 重現上一版 AC5t_r 當健檢
- [S4 (i8) 剩餘小島改歸屬(chunk 415,rig_v69)](s4-hair-debris-fringe.md#chunk415--i8-剩餘小島先量懸浮可見度再決定改不改--rig_v69) — 新 `s4_speck_contrast.py`;#4→skirt speck 10.5→8.2、0 回歸;#2 中性不動
- [S4 (i9) 全件異件小島掃描(chunk 416,rig_v70)](s4-island-scan.md) — 新 `s4_island_scan.py`(census/tag/dyn/clear,曝光加權 ΔE 排序,正對照 6.2→17.5)+ `s4_island_sheet.py`;hair_under3a/3b/3c 8 個浮在背景上的淺紫碎屑清 α(speck 24.8→0.2),AC14u 為 close15 重分類(AC-fp 多 src ✅)
- [S4 (f2) AC-fp 足跡排除做進 AC3g/AC14u/AC14d(chunk 418)](s4-fp-zone-gates.md) — 新 `s4_fp_zone.py`;`--fp-src`/env `FP_SRC` 宣告移除碎屑件,閘自動驗歸因(a_out 0、fp≤600、u_new_out 0)才排除,否則退回原判;416/417 手動裁決項(AC3g 19/14、AC14u 77、AC14d 77)自動通過,5 個正對照全失效退回;「碎屑 vs 塞子」幾何不可判(環帶不透明比例重疊)→ 仍是宣告責任
- [S4 (f2b) AC3p/AC3d 接 fp + b_out 漏洞修補(chunk 419)](s4-fp-zone-gates.md#chunk-419-f2bac3p--ac3d-接-fp--b_out-漏洞修補) — AC3p 只對「孤島塞子」移除敏感(單件洞/貼本體塞子被 S 天然縫扣);`core∖fp∩core_REF`;發現舊 valid 漏「足跡外 Δα<64 但跨 128」→ 新 `b_out`=0 條件(P11c 1179 翻轉原被吞掉),416–418 實案不回歸
- [S4 (f2c) AC9r/AC9c 洞類接 fp(chunk 420)](s4-fp-zone-gates.md#chunk-420-f2cac9r--ac9c洞類接-fp) — close 對移除單調 → 純移除新孔 ⊆ fp;孤島塞子移除本就不觸發洞類閘(raw ≤17<80);N9/N10 挖 12×12 raw ❌→fp ✅,P12–P16 全失效保持 ❌(P15 只 b_out 抓到)
- [S4 (i2) 同材質烤入結構偵測 AC5g + rig_v72(chunk 421)](s4-orient-ghost.md) — 新 `s4_orient_ghost.py`(結構張量方向場異常,距離匹配 null、α 侵蝕);tails←紗袖召回 0.52(色票 0.094)、boot←boot 僅 0.14(aerode0 的 0.49 是剪影污染);hf_inject `--full/--ow/--max-dlab`;boot_right 雙邊亮線重紋理 → rig_v72(0 回歸);tails 整塊搬移 AC5t_r crack 升 → 負結果
- [S4 (i2c) 補料毛流方向原地修正 s4_hf_reorient + rig_v73(chunk 422)](s4-hf-reorient.md)
- [S4 (i2e) LP 尺度毛流方向 --lp-L + 相干守門 --coh-guard + rig_v74(chunk 423)](s4-lp-reorient.md) — LP 也沿期望毛流 LIC(只平滑不搬);tile 級 AC5o 相干回退取代像素級 lp-guard;band8 合成(旋轉 bgr−G_σ8)校準 17→2、θ 68.8→7.6°、負對照 0;tails AC5g 27→15 首次 ✅、AC5o 18 ✅
- [S4 (i2f) AC5g 方向場異常閘進 all4(chunk 424)](s4-ac5g-gate.md) — chunk424:AC5g 方向場異常閘進 all4(`s4_ac5g_gate.sh`);v71/v73 ❌、v74 ✅;真渲染注入塊召回 ~0.6(90°)、0/18 誤報;寬 σ 深處 ref 負結果。
- [S4 (i2b) AC5r 貼蓋件輪廓 Γ 細線閘 + rig_v75(chunk 425)](s4-ac5r-seam-line.md) — 對稱細線響應 + 位置自基線(on Γ − off 3–6px)+ V 平移 null;v71 boot ❌(3 連 tile)、v72–v75 ✅;合成貼 Γ 線 boot 召回 .78–1.0、移到 t=4 為 0、雜訊 18/18 ✅;絕對 ΔL / Hessian / near−deep 三版負結果;`s4_seam_line_fix` 修 boot_right 殘線 99px → rig_v75
- [S4 (i2h) AC5r 小件合池 AC5r_small(chunk 426)](s4-ac5r-small-pool.md) — chunk426:曝光覆蓋 84/16、T12 曝光窗 t<3、null p97 膝點、edge 正對照、v71–v75 0 誤報
- [S4 (i2d) AC5h 形狀幽靈閘 + rig_v76(chunk 427)](s4-ac5h-shape-ghost.md) — 曝光 H 剪影貼「內部 Γ」且平行比例 vs front 平移 null p97;合池 trunc k1–9 4/4 ❌、perturb 0/6;σ8 擾動負對照本身設錯(教訓);膨脹修不了細條遮擋物下的平行邊,只 leg_left 有效 → rig_v76(376 項 0 回歸、AC9r 改善、setup 0px)
- [S4 (i2d2) V/H 細縫線稿重歸屬 + rig_v77 候選(chunk 428)](s4-crack-reown.md) — AC5h 旗標其實是後件 V/H 間 α=0 細縫(setup 由更後件透出線稿色);縫歸最近前件(畫到該件為止合成色)+ 本件 TELEA → setup 0px、par px 200→126、透底 −1%;全閘 AC5w/AC5p_knn tails 回歸(拿掉既有暗塊的參照掩護)→ 非 final;渲染透底細縫 ~3.3k px/幀為動起來才出現 → (i6)
- [S4 (i2d3) 閘參照飢餓:skirt 針孔歸屬 + 平塊 HF 注入 → rig_v78 final(chunk 429)](s4-pinhole-ref-starve.md) — 改歸屬改別件 V 集合 → ring/knn 參照閘回歸可全來自參照;3px 針孔歸 skirt AC5w_p40 438→25;色域投影過閘但目視變暗 = 否決;深 H hf_inject gain 1.6;AC12g 碎塊還原
- [S4 (i6) 透底細縫 = 非 PMA α² 量測假象 + AA 疊邊底墊負結果(chunk 430)](s4-seethru-alpha-artifact.md) — 3.3k px/幀 ~85% 是 blendFunc 不分離 α 的假象,PMA 量真值 450–526(setup 327、動作真增量 ~120–200);s4_aa_underlap r2 只前件減 ~60% 增量但 AC5g/AC5h 紅(墊邊 = 形狀幽靈定義);rig_v78 仍 final
- [S4 (i7) HF 注入限幅 --e-cap/--hf-clip + rig_v79(chunk 431)](s4-hf-inject-clip.md) — gain 1.6 搬來單點暗白筆觸 → AC5t_r crack;區塊中位 ef-hi 無效,逐像素 |HF| 限幅到本件 V p95 + 能量 cap 1.3 → AC5t_r 回到注入前(.104/.085/.067/.048)、AC5p_knn 439 不變;Idle .098→.104 是曝光分母變化非新 crack
- [S4 全件封閉針孔普查 + setup 可見 ≤3px 歸屬 + rig_v80(chunk 432)](s4-pinhole-visible-census.md) — 132 孔/可見 46;`s4_pinhole_reown --visible-only/--exclude`;sleeve 針孔是 AC12v 帶 P 參照 → 改歸屬餓參照(第 3 次),整件排除;379 項 0 回歸;眼周亮描邊 = 原圖高光(ΔL 0)
- [S4 (p2) ≥4px 可見孔 合法縫/殘孔判定 + census 畫序錯誤 → rig_v81(chunk 433)](s4-seam-vs-leftover-draworder.md) — seam_judge(原圖 dF/dB,校準 0 交叉誤判);**order() 把 z=0 底墊件畫在最前,但 Spine 真序在最後** → chunk432 底墊 9px 誤填已還原;sash×5/sleeve/hand 57→51px 歸屬;sleeve (184,452) 觸 AC1f(重設計區 + rest_* 不在 manifest)排除;379 項 0 回歸
- [S4 (p3) 真畫序 s4_draw_order + 歷史 setup 0px 真渲染重驗 → rig_v82(chunk 434)](s4-true-draw-order.md) — 舊 −z 序近似合成 vs 真渲染 100,875px 不符、真 slot 序 + rest_* = 0;**v76→v77 crack_reown 真渲染改了 23px**(skirt/belt 18px 偏離原圖 dE 0→6–13)→ 由後到前改回 REF 真渲染色;pinhole_reown/seam_judge 加 `--spine/--setup-dir`(不給 = 舊序 bit-exact)
- [S4 (p4) 線稿內 1px 孔裁定 + 真序 sleeve 針孔歸屬 → rig_v83(chunk 435)](s4-line-pinhole-judge.md) — `seam_judge --line-px 2`(nB≥20 + dF+12<dB;無參照 dB=99 曾造成 NEG 9/9 假 leftover)校準 52 假孔 NEG 0;`pinhole_reown --judge` 白名單;hair_main 3px → v83 379/0 回歸;sleeve 13 孔 v84 AC12v ✅ 但 AC5w ❌(曝光側 cnt 變化,非 ring 飢餓)→ 負結果
- [S4 (p5) AC5w ring 參照脆弱性 → rig_v85(chunk 436)](s4-ac5w-ref-fragility.md) — (chunk436) AC5w ring 參照被前件針孔撐住:435 v84「曝光側」為誤歸因(快取含 front);逐孔定位 (92,349) → rig_v85。
- [S4 (p6) AC5w 小島錨:穩定化三案負結果 + `--pin-diag`(chunk 437)](s4-ac5w-anchor-diag.md) — ring 半徑被 V 針孔小島錨小才是 v84 翻轉機制(移島 d 23.4→1.0);`--ref-pin` 島區深 20–70px 召回 →0、`--hl 0.3` boot 召回 13→2、hl .5 不穩、回歸語義鏈式失效 → 閘不改;新只報告欄位 `anchor_sensitive`(紫 11/11 False、島區深移植 True = 要目視)。
- [S4 (i2g) AC5g 非 V 方向參照 self-ref(chunk 438)](s4-ac5g-selfref.md) — `s4_orient_ghost --self-ref 18`(本件 V∪H 環帶參照)只報告:tails 盲 tile 65→可判 51;塊召回聯集 90° .68→.88、45° .60→.72、30° .52→.60,負對照 0;v85 0 餘裕不進閘;shape prior / 重加權負結果
- [S4 (i2i) AC5g 相對 REF delta + 方向直方圖距離(chunk 439)](s4-ac5g-delta-ohist.md) — `s4_self_delta`(比 REF 新 self 旗標)+ `s4_orient_hist`(12 桶倍角直方圖交集距離,全 233 曝光 H tile 可判);塊召回聯集 .80/.63/.51 → .88/.71/.63(90/45/30°),負對照不增;rig 級小注入 0/45 誤紅但救回 2/17 → 只報告;小注入漏 = lowcoh 化 + 部分覆蓋稀釋 + 落在 REF 已旗標處
- [S4 (i2j) AC5g oh 偏移格網負結果 → tile 級 delta `--oh-dd 0.08`(chunk 440)](s4-ac5g-tile-delta.md) — 偏移格網召回略升但雜訊負對照誤紅;真限制是 delta tol12(吞掉 REF 旗標鄰近塊);tile 級 d≥.08:rig 負 0/45、救回 5/17(439 2/17)、全件無害擾動誤紅 1/16(439 6/16);旁證 tier-1 AC5g 對全件雜訊/blur 7/16 假紅(0 餘裕)
- [S4 (i2k) tier-1 AC5g 相對 REF `s4_ac5g_rel.py`(chunk 441)](s4-ac5g-rel.md) — Δθ 比 REF 升 ≥12° 的 tile ≥3 才紅:全件無害擾動假紅 21/35→0/35、rig 雜訊 2/95→0、v71/v73 仍 ❌、n8 26/30;boot_right 小件不可分;只報告(`s4_ac5g_gate.sh` 第 4 參數)。
- [S4 (p7) AC5w 島區召回低的原因 + `--gamut-diag`(chunk 442)](s4-ac5w-gamut-blind.md) — AC5w 島區召回低 = 控制組 60px vs ring ~90–135px 錯配 + 多色尾束地理(漏判 24/29 落在 ring 內主 V 色,只靠島 V 2 例);ring 控制組兩區 24/24;新 `s4_weird_fill --gamut-diag`(只報告,tails 盲 .389)。
- [S4 (a3) HT f05 腿|尾頂點透明塊 = 原圖背景縫(chunk 443)](s4-a3-apex-gap-is-background.md) — setup 同窗已有 67px 孔、動畫 0–87px 擺動;孔色 ≈ 背景;tail_extend 反推 85% 回 setup 可見透明;9px 延伸只改 12px/84 幀 → 結案不補;注意 f00 ≠ setup
- [S4 (i5) setup 可見「烤入髮絲」= 尾巴自身毛緣(chunk 444)](s4-i5-baked-hair-is-fur-edge.md) — v85 重算 752px setup 可見;kNN(hold-out hair .987 / fur 誤 .018)分類 fur 675 / dark 71 / hair 6(噪聲底下);暗 63% 在 α 邊 3px 內 → 結案不改;教訓:bake 遮罩只是 AC5t_r 位置線索,「烤入 X」要逐像素分類才列待辦
