<!-- 本檔＝S4 分支 skill v2 的 SKILL.md 本文原文（commit abd6d74，2026-12-02），v3 起改放這裡保留。 -->
> **v3 之後的更新**（以 `SKILL.md` 為準）：
> - 「平圖（未分層）無法自動拆件」已被 M4 實戰推翻一部分：種子＋watershed＋`force` 強制歸屬＋人在結構標記工具上確認，可拆到 95.8% 一致（`flat-decompose-playbook.md`）；有美術分層 PSD 時直接走 `artist-psd-rebuild.md`。
> - 生成式補圖的像素對位：`assets/m4_reference/bridge_apply.py` 已做 ECC 漂移量測＋遮罩內貼回（M4 四次任務遮罩外 0 像素變動）。
> - 一次性動畫（win）不適用 AC2 loop 閉合與 stall_frac，改量首尾＝靜態圖與「同方向中間 key 不煞車」（`preview-and-viewer.md`）。
> - chunk 340 之後的 rig_v3–v8（布料骨鏈、游離碎片、Tail_Swish、隱藏區紋理 AC5t、無主像素認領、AC6v2 相位 lag、Head_Tilt）見 S4 分支 `knowledge/s4-rig-v3-cloth.md`～`s4-rig-v8-headtilt-ac6v2.md`。

# Spine 資產需求驅動切圖/補圖(2026-09-04 建立;2026-12-02 v2 加入「Spine 動態實證」)

> 這是 S4(切圖+補圖研究排程,分支 `claude/spine-s4-inpainting`)成果的**應用層封裝**——把
> 已驗證的個別工具串成一套「使用者說需求 → 自動判斷缺口 → 驅動對應工具 → 自我驗證」的流程。
> 不是重新發明能力,是把 `tools/mesh_gen/` 底下已經量化驗證過的工具接起來用。
> **初步版**:目前流程需要 Claude 逐步人工判斷「缺口屬於哪一類」,還沒有全自動的「影片→
> 規格」反推器(那是路線圖上的 S1,尚未建成,見 `Spine能力鍛鍊計畫.md`)。

## 何時用這個 skill

使用者描述一個**想要的 spine 動畫效果**(不是直接給程式指令),例如:
- 「我想讓這個角色轉身,露出側面」
- 「這個開獎動畫我想加一個角色眨眼的表情」
- 「這隻手現在動不了,我想讓它單獨甩動」
- 「這個部位露出來的時候好像缺一塊」

## 核心流程

### 第 0 步:讀懂需求,定位牽涉的 slot/attachment

1. 用 `spine_inspector.html` 的 `window.spineTool` API(`getState()`/`listAnimations()`/
   `getMeshData()`等,見 `CLAUDE.md`「Phase-2 API」章節)或直接讀 spine JSON,列出現有骨架
   /slots/attachments,找出需求牽涉哪個(或哪些)slot。
2. 若專案有對應的來源 PSD(見 `knowledge/s4-psd-contract.md`),同時打開確認圖層結構
   ↔ slot 的既有對應關係(`knowledge/s4-psd-inplace-edit.md` 有既有案例參考)。

### 第 1 步:分類缺口(決定走哪條路)

依 `knowledge/s4-inpaint-taxonomy.md` 的既有分類法判斷:

| 缺口類型 | 判斷方式 | 對應動作 |
|---|---|---|
| **A. 部件已存在,只是沒被單獨拆成 slot** | PSD 有分層,但該部位跟別的部位黏在同一張圖層 | 走「切圖」(第2步) |
| **B. 部件已拆出但露出時有缺口/破綻,且動態下不能露餡(1b)** | 該 slot 已存在,遮擋物拿掉/轉向後某塊區域會透明或不完整,但只要求「不穿幫」 | 走「補圖-CPU優先」(第3步) |
| **C. 缺口需要精確重現特定內容(1a 需表演)** | 例如需要眨眼、特定表情、特定紋理必須正確,不能只是「看起來合理」 | 走「補圖-生成式」(第3步,但驗收標準不同,見下方⚠️) |
| **D. 需要原圖不存在的視角(情境2,視角外推)** | 例如水平轉向要露出圖裡完全沒畫過的側面/背面 | **目前無解**,見下方「無法自動處理的情況」 |

### 第 2 步:切圖(缺口類型 A)

```bash
python3 tools/mesh_gen/psd_slice.py <psd> -o <out_dir>          # 切出各圖層 PNG + manifest
python3 tools/mesh_gen/atlas_crop.py <out_dir>/<layer>.png ...  # 併入 atlas(注意 derotate 方向)
```
- 驗收:`psd_slice.py` 內建的重組無損閘(合成 + 貼回原 composite 比對)必須 PASS。
- 若 PSD 沒有分層(平圖):**既有結論是無法自動拆件**(見 `CLAUDE.md`「誠實界定」段落)。
  **⚠️ 有一個尚未驗證的新候選路徑**(chunk 38,見 `knowledge/s4-genielabs-spine-ai-knowledge.md`):
  用生成式模型(候選17已打通的 gpt-image-2)把角色**重繪**成「部件已分離、留白間距、白底」
  的新版面(這是生成式模型擅長的任務,不是要求它「分割」原圖),再用簡單的 OpenCV
  connected-components 切開重繪後的乾淨版面——比直接對糾纏原圖做語意分割容易得多。此思路
  來自外部開源專案知識萃取(**⚠️ 該專案授權 PolyForm Noncommercial 禁止商業使用,只能借
  思路重新實作,絕不可複製其程式碼**,本專案〔lula slot game〕屬商業用途)。**在對本專案
  素材做過合成真值驗證(比照既有補圖閘的校準紀律)之前,不要假設這招可行**,回報使用者前
  先誠實標註「未驗證候選」。若使用者不想先驗證,直接回報:需要美術提供分層檔,或走 S5
  (骨架半自動)路線(比 S4 範圍大,不在本 skill 內)。

### 第 3 步:補圖

**優先序:CPU baseline → 1b 驗收 → 不夠才上生成式。**理由:CPU 免費、秒級;1b(防穿幫)
標準下,既有研究(`knowledge/s4-inpaint-1b-lenient-gate.md`)證實機械紋理等「看起來補不動」
的材質其實 1b 都能過。

1. **先跑 CPU baseline + 1b 閘**:
   ```python
   from inpaint_eval import score_candidates, select_best
   scored = score_candidates(holed_rgba, mask, mode="interior")  # 或 "edge"
   best = select_best(scored)  # 1b 分數盲選
   ```
   `best["pass"]` 為 True → 直接用 `psd_inplace_patch.patch_layer_auto()` 寫回 PSD,完成。

2. **1b fail,或缺口屬於類型 C(需要精確表演)** → 才考慮候選17(gpt-image-2):
   - **⚠️ 先讀 `knowledge/s4-inpaint-candidate17-gptimage2.md`**:目前已知逐像素 1a 分數
     (ssim/premult_mae)對生成式輸出可能不公平(生成內容風格對但幾何形狀不同,肉眼看不出
     破綻但分數判 fail)。**驗收請優先用 1b 自我參照分數或 vision-proxy 判定**,不要單靠
     1a ssim 就判定「gpt-image-2 補不好」。
   - 兩種呼叫方式:
     - **無人自動(排程/批次)**:`tools/mesh_gen/s4_openai_client.py` 的 `edit_image()`,
       key 從環境變數 `OPENAI_API_KEY` 讀(需先確認此環境的網路政策已放行
       `api.openai.com`,見 `log/s4-2026-09-04-034.md`/`035.md` 的阻塞排除紀錄)。
     - **有人互動(即時調整 prompt/mask)**:`tools/mesh_gen/s4_ai_viewer.html`,瀏覽器打開
       即可用,key 由使用者自己貼(存本機 localStorage,不經過任何伺服器)。
   - 每次呼叫都會自動記錄用量到 `tools/mesh_gen/s4_data/openai_usage.jsonl`,用
     `tools/mesh_gen/s4_usage_dashboard.html` 檢視。**每次呼叫都是真實花費**,batch 跑多個
     案例前,先讓使用者知道大概要打幾次。
   - 生成結果**可能有像素漂移/縮放**(`knowledge/s4-gptfill-plugin-knowledge.md` §3),
     目前 `s4_openai_client.py`/`s4_ai_viewer.html` **都還沒做像素對位**——結果貼回前,
     用視覺比對(`psd_preview.html` 差異熱圖,或直接肉眼比對)確認接縫沒有明顯漂移,
     漂移明顯就不能直接套用,需要先做對位(尚未實作,是候選17後續工作項)。

### 第 4 步:寫回 + 真實場景驗證

```bash
python3 tools/mesh_gen/psd_inplace_patch.py <psd> --layer <name> --auto   # 寫回 PSD(統一座標系)
python3 tools/mesh_gen/atlas_crop.py ...                                  # 重新出 atlas
python3 tools/mesh_gen/atlas_patch.py ...                                 # 貼回真實 spine atlas
```
用 `tools/mesh_gen/s4_spine_render_harness.html`(多頁 atlas 支援)或 `spine_inspector.html`
(單頁 atlas)跑動畫時間軸截圖,肉眼(或 `s4_award_screenshot_compare.py` 全場景像素比對)
確認新素材在真實動畫尺度下沒有露餡/接縫/色差。

### 第 4b 步:Spine 動態實證迴圈(v2,chunk 337–339 驗證)

**素材「靜態拼得回原圖」不代表「動起來不穿幫」。**切圖/補圖完成後,一定要真的上骨架、播動畫、量化。
每次至少 3 輪 build → render → eval → fix,在紀錄裡用表格列每輪指標。

```bash
# 1) 建 spine(v1 底 + v2 後處理:平滑曲線 / 骨鏈 weighted mesh / 換圖層來源)
python3 tools/mesh_gen/s4_rig_build_v2.py --cfg <cfg.json> --out <spine_dir>
# 2) headless 渲染(PER_SLOT=1 另輸出每 slot 單獨渲染,接縫閘需要)
#    runtime:raw.githubusercontent.com/EsotericSoftware/spine-runtimes/3.8/spine-ts/build/spine-webgl.js
PER_SLOT=1 node tools/mesh_gen/s4_rig_render.js <spine_dir> <frames_dir> <spine-webgl.js> 12
# 3) 評估 + 定位
python3 tools/mesh_gen/s4_rig_eval.py <frames_dir>            # report.json / sheet.png(洋紅=縫)/ idle.gif
python3 tools/mesh_gen/s4_rig_hole_probe.py <frames_dir> <spine_dir> 3 4   # 縫屬於哪一層
python3 tools/mesh_gen/s4_rig_motion_metric.py <spine_dir>/jiuwei.json    # 曲線品質
```

**驗收閘(都已用正/負對照校準過)**
| 閘 | 門檻 | 意義 |
|---|---|---|
| AC1 setup 保真 | 色差 ≤6、IoU ≥0.97 | 靜止姿勢 = 原圖 |
| AC2 loop 閉合 | 首尾幀差 ≤2 | 循環無跳 |
| **AC3s 接縫(主閘)** | 每幀 ≤60px、最大連通 <25 | 部件之間真正裂開的縫(已扣掉部件自身天然縫、外輪廓凹角)。對照:不動=0、錯位 25px=284 |
| AC4 有在動 | 臉 0.8–4px、尾巴 p95 1.5–10px | 光流,已用已知平移校準 |
| stall_frac | 越低越好(純正弦 0.067) | 「每個 key 都煞車」的走走停停;validator_v1 的 stiffness 量不到這個 |
| AC5 隱藏區階梯 | p90 ≤1.5×天然紋理基線 | `s4_hidden_step_metric.py`;小件取樣不足時改目視 |

⚠️ 舊 AC3(只看透明洞)會把「尾毛/髮絲之間本來就有的空隙隨擺動移位」誤判為穿幫,只當報表,不要拿來決策。
⚠️ **不透光的裂線**(兩層顏色接不上、補墊硬邊)AC3s 量不到 → 每輪都要看 `sheet.png` 和關鍵部位放大。

**症狀 → 修法對照(實戰驗證過)**
| 症狀 | 根因 | 修法 |
|---|---|---|
| 動作走走停停 | 每個 key 都 ease 煞車 | cfg `smooth:true`(curve_tools.catmull_smooth,穿透式切線) |
| 大塊件(整片尾巴、長髮)擺動時裂縫 | 整塊剛體旋轉,遠端位移過大 | cfg `chains`:轉 weighted mesh,**錨在貼身骨**(hip/head),沿骨鏈 根→中→尖 加相位 lag |
| 兩個切件交界在轉動時裂開 | 切線只有單向重疊 | 切線兩側都要互相重疊 ≥8px(例:`rest_split_v2`) |
| 前件擺動露出後件的亮/暗硬邊 | 被遮區補墊顏色與可見區接不上 | `s4_seam_harmonize.py --parts <ids>`(自寫 Poisson;**cv2.seamlessClone 此用法無效**) |
| 站姿腿一擺,腳在地上滑 | 腿從髖整條旋轉 | 靴/腳轉 weighted mesh,**錨 root(地面線)**,往上漸變到腿骨 |
| 交叉雙腿,後腿被擋段缺失 | 切圖只切到可見兩段 | `s4_boot_complete.py`:對稱物件用另一側**鏡像逐列重採樣**補完(全域剛體擬合對細長物件不穩) |
| 同一部位中間出現裂線 | **切件歸屬錯**(一個部位被分到兩層) | 找原圖暗摺線重新歸屬,例 `s4_thigh_reassign.py`;不是補圖問題 |

**經驗法則**
- 先量後修:先給要動的骨加測試幅度,看 AC3s 炸在哪裡,再決定是骨架結構、切件歸屬,還是補圖的問題。
- 改善要用**對照組**歸因(例:同設定換回原素材),避免把功勞算錯。九尾狐案例中,±1.5° 時改善主要來自「腳錨地」,補靴要到 ±3° 才看得出效果(120 vs 12)。
- 找出能擺多大:逐步加幅度到失敗,把上限寫進紀錄(九尾狐雙腿:±3° 以內安全,±4° 要再補大腿)。

### 第 4c 步:生成式補圖走 bridge(本機 Codex/GPT,無 API key 時)

雲端沒 key 時,用任務包 + 本機搬運:`s4_bridge_round3.py` 這類產生器出 `bridge/briefs/todo/*.md` + 遮罩 →
使用者本機 `python tools/mesh_gen/s4_bridge_sync.py push <bridge資料夾>` → 跑完 `pull ... --round N` → push →
排程偵測 `chunk60/filled_round{N}/` 後用 `s4_bridge_verify.py` 驗收(三態判定)再併入。
任務不限挖洞補圖,也可以「生成新素材」(例:單條狐尾去背圖,讓逐條上骨)。
遮罩要**貼著輪廓往外擴一條窄帶**;遮罩形狀不當(長條、大矩形)是過去被拒收的主因,不是模型能力不夠。

### 第 5 步:記錄

若在 S4 排程分支(`claude/spine-s4-inpainting`)下執行,依 `RULES.md`/`prompts/run_s4.md`
更新 `STATE_S4.md` + 寫 `log/s4-*.md`;新發現的可轉移知識寫 `knowledge/s4-*.md` 並在
`knowledge/README.md` 尾端 append。若在主排程或一般互動 session 下執行,依當下情境記錄
即可,不用套用 S4 專屬檔案隔離契約。

## 無法自動處理的情況(誠實回報,不要硬做)

- **情境2(視角外推)**:原圖不存在的視角/內容,不是補圖演算法問題。回報使用者:需要美術
  提供額外參考圖、走生成式 AI 從頭生成、或動畫設計端規避真轉向(見
  `knowledge/s4-inpaint-taxonomy.md`)。
- **平圖(未分層)自動拆件**:CPU 直接語意分割做不到。有一個未驗證候選(生成式重繪拆件版面
  +簡單分割,見第2步/`knowledge/s4-genielabs-spine-ai-knowledge.md`)可以先跟使用者確認要不要
  花時間驗證;不驗證或驗證後不可行,回報使用者需要分層 PSD 或人工拆件。
- **需要幫既有部件在參考圖上自動擺位/算 z-order**(骨架半自動,S5 範疇,不在本 skill 核心
  範圍):有一個未驗證的外部技術參考(SIFT+RANSAC特徵匹配+遮擋投票,見
  `knowledge/s4-genielabs-spine-ai-knowledge.md` 第2節),需要獨立重新實作+驗證才能用
  (授權限制,不可抄程式碼),目前本 skill 不處理這塊,回報使用者這屬於獨立工作項。
- **候選17生成結果有明顯像素漂移**:目前沒有自動對位管線,不要硬套,回報使用者需要人工
  微調或等對位管線做出來。

## 相關工具/文件速查

- 切圖:`psd_slice.py`、`atlas_crop.py`、`knowledge/s4-psd-contract.md`
- 補圖(CPU):`inpaint_eval.py`、`knowledge/s4-inpaint-evaluator.md`、
  `knowledge/s4-inpaint-1b-lenient-gate.md`
- 補圖(生成式):`s4_openai_client.py`、`s4_ai_viewer.html`、`s4_usage_dashboard.html`、
  `knowledge/s4-inpaint-candidate17-gptimage2.md`、`knowledge/s4-gptfill-plugin-knowledge.md`
- 寫回/驗證:`psd_inplace_patch.py`、`atlas_patch.py`、`s4_spine_render_harness.html`、
  `spine_inspector.html`、`s4_award_screenshot_compare.py`
- 分類法/驗收標準:`knowledge/s4-inpaint-taxonomy.md`
- **Spine 動態實證(v2)**:`s4_rig_build_v2.py`、`s4_rig_render.js`、`s4_rig_eval.py`、`s4_rig_hole_probe.py`、
  `s4_rig_motion_metric.py`、`s4_seam_harmonize.py`、`s4_hidden_step_metric.py`、`s4_boot_complete.py`、
  `s4_thigh_reassign.py`;知識 `knowledge/s4-rig-v1-idle.md`、`s4-rig-v2-chain.md`、`s4-crossed-legs.md`
- bridge:`s4_bridge_sync.py`、`s4_bridge_verify.py`、`knowledge/s4-bridge-protocol.md`
- 外部知識參考(未驗證候選,授權限制不可抄程式碼):`knowledge/s4-genielabs-spine-ai-knowledge.md`
  (生成式重繪拆件版面、SIFT+RANSAC自動擺位)
