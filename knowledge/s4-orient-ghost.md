# S4 — 同材質烤入的「結構」偵測:方向場異常閘 AC5g(chunk 421,(i2))

## 問題
`s4_bake_census` 的 foreign(色票 kNN)對同材質遮擋近盲:boot_right←boot_left 召回 0.035、tails←紗袖 0.094(chunk409)。
同材質幽靈不是「顏色錯」而是「結構錯」:後件 H 被烤進前件的輪廓亮邊 / 摺線,方向沿前件軸。
實例(v71 Arm_Sway f21):boot_left 擺開後,boot_right 內 x≈287 出現**第二條 boot_left 右緣亮邊**(雙邊),色票/ghost 全看不到。

## 工具 `tools/mesh_gen/s4_orient_ghost.py`(報告項,未進 all4)
- 12px tile,Lab L 結構張量(σg=1),tile θ / coh(倍角平均長度)。
- 期望方向場 = 本件 V tile coh 加權倍角平均(高斯 σ24,排除 d<18),Rref<0.5 不判。
- null = V tile 同法(排除自身鄰域);**距離匹配**:測試 tile 依最近 V 距離分箱(18/30/42/60),每箱各自 p95 門檻。
- 量測區 α 侵蝕 3px(`--aerode`,見教訓 2)。flag = coh≥0.35 ∧ Δθ>thr;AC5g = rate ≤ max(0.10, 2×null) ∧ 最大群 ≤3。
- attribution:flag tile θ 與 top occluder 自己同位置 θ 差 < thr → O-like;另標是否 baked。
- `--calib`:p1 = 蓋件可見 tile θ 對 P 期望場的召回;p2 = P 的 V tile 旋轉 15/30/45/90° 召回曲線。

## 校準(`chunk60/audit_421/calib.json`,v71)
| 件 | null | 召回 p1(主蓋件) | 旋轉 30°/45°/90° |
|---|---|---|---|
| tails_mass(aerode3) | 0.051 | 紗袖 sleeve_left **0.52**(色票 0.094)、boot_left 0.65、leg_left 0.71 | 0.41 / 0.72 / 0.99 |
| boot_right(aerode3) | 0.065 | boot_left **0.14**(色票 0.035) | 0.07 / 0.36 / 0.94 |
| boot_right(aerode0) | 0.061 | boot_left 0.49 —— **被剪影邊灌高**(教訓 2) | 0.78 / 0.96 / 1.0 |
| hair_main(aerode3) | 0.053 | hfl 0.46 / fox_ears 0.54 / head 0.48 | 0.07 / 0.31 / 0.91 |
| sleeve_left | 0.054 | 0.05–0.12(紗袖內部方向本就亂) | — |
→ 方向判據是同材質的**有效補充**(tails/髮 ~0.5),但對「皮革內部」近盲(boot 0.14):靴的內部紋理方向本身不穩,同材質靴疊靴真正可見的是**亮邊線**,屬邊緣/剪影,不是 tile 方向分布。

## 教訓
1. **距離匹配 null 幾乎不改結果**(boot 11→11、tails 48→43):H tile 離 V 較遠的外插誤差不是主要假旗標來源。
2. **α 邊污染**(本 chunk 的 miscalibration):Sobel 在件 α 邊吃到透明像素 RGB → tile 方向 = 件自己的剪影方向;
   boot_right H 的剪影是沿 boot_left 輪廓切的 → aerode0 的「boot_left 召回 0.49」大半是剪影,不是紋理。侵蝕 3px 後掉到 0.14。
   含義:**切件 α 形狀本身沿蓋件輪廓**也是一種幽靈(形狀幽靈),RGB 修補改不到,需另議(未做)。
3. 修補:**HF-only 注入(s4_hf_inject 原版)無效** —— 亮邊在 σ2.5 LP 裡(11→10 flag)。
   新增 `--full`(整塊含低頻 + 塊均色平移)、`--ow`(來源方向 vs 目標周邊 V 期望方向 sin² 代價)、`--max-dlab`(無同色來源的塊不動)。
4. **tails 不能用 tile 形 mask 整塊搬**:split12 全搬 → AC5t_r crack 104→167(Idle .093→.150 ❌);
   只搬 baked 旗標 → .108(仍 ✅ 但升);max-dlab 8 → .097 但只修 6/15 塊,目視出現**方塊補丁與暗缺口**。→ tails 未出新版。
   方向不對的 tails 旗標多數在**補料**(非 baked,29/44)= 先前補圖的紋理方向沒順毛流,是另一類問題(補料方向閘候選)。

## 結果
- **rig_v72** = v71 + boot_right 11 旗標 tile(1020px 曝光 baked)`--full --ew 40` 重紋理;只 H(α≥250 前件下)→ setup 不變。
  f21 目視:雙邊亮線大致消失(底端殘一點淡塊)。AC5t_r 不動(只動 boot)、AC5p boot 仍 ✅;census boot_right ghost 1→2px(可忽略)。
  全閘(REF=v71 + dense + AC1m):374 共同項 **0 回歸**(唯一 improve Swish AC3g 是 REF 換版效果)。

## 下一步候選
- (i2b) 細線偵測版:沿蓋件輪廓 Γ 的平行脊線(H 內 t∈[-4,-1])對 V 內「與 Γ 平行」脊線的密度(AC5e 的 ridge 但只計 Γ 平行方向 + aerode)→ 給 boot 類皮革。
- (i2c) tails 補料毛流方向:`--ow` 只換 HF 方向(LP 保留)或 LIC 沿期望方向平滑,避免塊搬移。
