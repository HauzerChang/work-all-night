# AC5w ring 參照脆弱性:前件針孔 = 後件深 H 的唯一色參照(chunk436)

**現象**(chunk435 v84):sleeve_left 13 個 setup 可見針孔(43px)歸前件後,tails_mass 的 AC5w blob 6→66 @(184,350)。
435 以「用 v84 曝光快取 + v83 layers 也 ❌」判為「曝光側、非 ring 飢餓」—— **錯誤歸因**:曝光快取 `expc_ac5w/<part>.npz`
存的不只 `cnt`,還有 `front`(setup 前件覆蓋)。H/V 由 `front` 決定,所以換 layers 不換快取時 V 仍是 v84 的。

**真機制**(`audit_436/diag.py`):
- tails 圖層 v83=v84 完全相同;spine json 只有貼圖不同(mesh/骨/動畫 bit-equal)。`cnt` 差 2279px 只是 43 孔隨袖子掃過不同 tails 像素。
- 針孔下 43 個 tails 像素在 v83 是 V(setup 透過孔可見)。袖下深 H(距 V 40–105px)的亮毛高光(L≈202)在 ring 內
  唯一 <12 Lab 的色參照就是這些孔像素(L≈174,距離中位 10.5)→ 收孔後 d_loc 中位 10.5→19.3,新怪 456px(曝光 214)。
- 不是數量飢餓:ring 內 V 仍 700–3000px(`ringcnt.py`),只是都偏暗。
- 逐孔加回(`perhole.py`):**只有 (92,349) 8px 一孔**就把 blob 壓回 6;其餘單孔 57–66。

**目視**(`audit_436/vis_blob.png`):被翻成 weird 的是紗袖下白毛的亮毛束,延續周邊毛紋,不像異物 → 閘的「穩定判讀」其實會是假陽性,
v83 的 ✅ 也只靠 1.5 Lab 邊際。`margin_audit.py`:v85 tails 曝光 H 有 343px 落在 (10,12],thr 降到 10 → blob 65。

**處置(L3)**:rig_v85 = v84 扣 (92,349) 那一孔(12 孔 35px)→ AC5w 回到 v83 狀態(blob 10/boot_right)。閘未改。
**後續**:AC5w ring 參照應對「後件內容不變、只是前件孔被收」穩定 —— 候選:V 參照用 REF 版 front(回歸閘語義)或
加 L-only 高光容忍(a,b 在 ring 內、L 在本件全域 V 範圍);改閘前要跑 chunk384 錯位移植正對照(pad 32–48 召回)。
