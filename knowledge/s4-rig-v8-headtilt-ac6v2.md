# S4 rig_v8:AC6v2(角度相位 lag)+ 第三支動畫 Head_Tilt 泛化 + rest_head + 接縫底墊帶 (chunk 345, 2026-12-03)

承 `s4-rig-v7-orphans.md`。bridge 第三輪仍未回。三件事:

## 1. AC6 Swish lag 0.0 查因 → 量測方法錯,不是動畫錯
v1(`s4_rig_cloth_metric.py`)lag = 根段/末梢段**平均位移**的整數幀 cross-corr:
- 根段位移只有 2–4px,由父骨 + 鄰段骨(加權到 sh_mid 的頂點在 pivot 上方,反向槓桿)混成 → 相位不代表根段擺動(Swish sash 根/末梢位移相位 0.432/0.443)。
- 24 幀解析度 0.042 週期,接近門檻 0.03 時不可分。
- tails_mass 是以 (215,800) 為中心的**徑向扇形**,用世界 x 分根/末梢 → 根尖錯置(tip_root_ratio 0.77,Idle 亦 lag 0.0)。

**AC6v2** `s4_rig_cloth_metric_v2.py`:每段 Procrustes 求相對第 0 幀**旋轉角** θ(t) → 一次諧波相位差(次幀解析);`--axis radial --center 215,800`。
AC6v2 = bend_p95 ≥ 0.8 且 末梢/根角幅 ≥ 1.3 且 根/末梢一次諧波能量 ≥ 0.5 且 lag ∈ [0.03, 0.30]。

### 校準(`rig_v8/calib_ac6v2.py` → `calib_ac6v2.json`,Swish,骨鏈相位間距 d 掃描)
| slot | d | 理論(相量和) | 量測 lag | AC6v2 |
|---|---|---|---|---|
| tails radial | 0 / .04 / .08 / .12 / .16 | 0 / .052 / .105 / .159 / .215 | 0.000 / .055 / .109 / .161 / .219 | ❌ ✅ ✅ ✅ ✅ |
| tails | −0.08 / rot=0 | −.105 / — | −.109 / None | ❌ / ❌ |
| sash y | 0 / .04 / .08 / .12 / .16 | 0 / .053 / .106 / .16 / .217 | −.031 / .024 / .077 / .131 / .186 | ❌ ❌ ✅ ✅ ✅ |
| sash | −0.08 / rot=0 | — | −.145 / 0 | ❌ / ❌ |
| head(剛體 region) | — | — | 0(bend 0) | ❌ |
tails 誤差 ≤0.004;sash 單調、系統偏 −0.03(skirt 父骨 Idle 相位混入根段)。→ **可信**。
結果:rig_v7 final Idle/Swish 的 sash/sleeve/tails(radial)/hair **全 ✅**(Swish tails lag 0.083、sash 0.077;Idle tails 0.126)。

## 2. 第三支動畫 Head_Tilt(head ±5°、neck ±2.5°、hair_fl/fr 4.5°、earrings 8°、hair_main 鏈 [2.5,3.5]@[.12,.2])
| 輪 | 改動 | AC3s_c max | 說明 |
|---|---|---|---|
| h1 | 只加動畫 | **102 ❌** | 頭頂髮縫 (248,85):頭頂髮 y 65–135 在 **rest_torso(綁 chest)** → 頭轉即與耳/前髮分離 |
| h2 | `rest_head`:rest y≤180(+OV 8)綁 head,torso 留 y>172 | 78 ❌ | 頭頂解決;剩 hair_main 右緣直切 x≈250 與 rest/tails 邊緣 1–2px 細縫、左側髮梢擺出尾巴背後支撐 |
| h3 | rest_head y≤140 | 81 ❌ | 與 h2 差不多,h2 多涵蓋右側臉後髮 → 採 h2 |
| **h4** | h2 + **接縫底墊帶** `s4_seam_underlay.py`(hair_main 下方 band 6px 複製進 rest/tails_mass,+1447/+1510 px) | **1 ✅** | setup 不變(cd 0.59 / IoU 0.9977 同 v7)|
| h5s | 壓力:head 7.5°/neck 3.75° | 4 ✅ | 邊際足;hair AC6v2 ratio 1.28 ❌(髮鏈沒隨頭放大,設計註記非缺陷)|

h4 回歸(對 rig_v7 final):Idle AC3s_c 1、Swish 17(同);AC6v2 四件全 ✅;AC8 全 ✅;AC9r Idle 152.7(v7 144)/Swish 109(v7 107);AC5c 同;`s4_gap_delta --opaque-only` Idle new_max 9、Swish 20(≤30 ✅)。

## 3. gap_delta 拓樸假陽性 → `--opaque-only`
h4 Swish f8/f11 原版 gap_delta 報 1133/1909 新增「被包住透明」;目視 = 髮絲與尾巴之間**本來就透明的背景**,底墊帶封住細通道而變「被包住」。
`--opaque-only`:只計「參考版 α≥128 → 新版被包住透明」,拓樸變化另列 `topo_only`。正對照(ref=h4, new=h1 Head_Tilt)仍抓到 64–274 px/幀 ✅。

## 教訓
1. **lag 用角度、不用位移**:根段位移小且混了父骨與反向槓桿,位移相位沒有物理意義;Procrustes 段角度 + 一次諧波相位,與理論相量和誤差 ≤0.004。
2. **新動畫是最便宜的切件審計**:Idle/Swish 都沒動頭,頭頂髮被分到 chest 的 rest 層三輪都沒被抓到;每加一種動作就會暴露「綁錯骨」的切件。
3. **前件直切邊 × 後件邊界相切 = 必裂**:兩層邊界在同一條線上,任何相對位移都露底;底墊帶(前件像素抄進後件 band px)便宜且 setup 不變。
4. 量「新增被包住透明」要區分不透明→透明 與 純拓樸封口(第 5 次「閘先校準」)。
