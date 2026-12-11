# S4:AC5x 擬態閘的「深 H 無參照 → 靜默略過」+ AC5x/AC5w 分工縫稽核(chunk393,(u))

## 通則(第 6 次同型 miscalibration)
chunk392 的通則再一次成立:**閘的參照只在「離可見區不遠」時存在,參照缺席就 skip** → 越深(越嚴重)越看不到。
這次是**兩閘分工**疊出來的盲區:
- AC5x(`s4_exposure_census.py`):本件參照 = V 遮罩高斯均值(σ6,不足退 σ18),權重 <0.02 → `ok=False` → 不判。離 V 約 >30–50px 的 H 全部略過。
- AC5w(`s4_weird_fill.py`):明文把 `d_cov < 12`(像原圖)交給 AC5x 管。
→ 深 H 裡「拷貝了異色蓋件」的補料(典型擬態錯)**兩閘都不判**。

## 量測(rig_v53;`tools/mesh_gen/s4_mimic_depth_audit.py`,結果在 `rig_v53/audit_u/`)
- 真資料 noref 曝光 px:tails_mass **12880 / 37561(34%)**、boot_right 448、hair_main 53、leg_right 37;合計 13418。
  其中「已像原圖且原圖色離本件 ring 色域 > thr」= 真盲候選:**1 px** → **現有資料沒有被藏住的缺陷**(深處蓋件色在 tails 色域內)。
- 合成機制測試(`--pos foreign`:層+原圖同換成離本件 V 色域 ≥30 的色,10×10,每深度箱 16 個):
  | 深度 px | 0–16 | 16–32 | 32–48 | 48–64 | 64–96 | ≥96 |
  |---|---|---|---|---|---|---|
  | 舊 AC5x(tails) | 0.94 | 0.69 | 0 | 0 | 0 | 0 |
  | AC5w | 0 | 0 | 0 | 0 | 0 | 0 |
  | **ring 退路** | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
- 分工縫(`--seam-d δ`:原圖 = 補料 + δ):舊版 δ≤10 深處 0、**δ=12 聯集 0.31–0.62**(AC5x/AC5w 各抓一半、深處 AC5x 掉);ring 後 δ 0/6/10/12/14/20 × 全深度聯集 **≥0.94(實際 1.0)**。
- AC5w 一般怪補料(只換層色)vs 深度:gap 14/20/30 × pad 40/48 召回全 1.0 → **AC5w ring 不受深度影響**(ring 半徑 = 最大距 V + 0.75T + pad,永遠含 V;不會空)。
- 端到端:真 layers 在 tails 深 65–77px 處放 3 塊 14×14 異色(原圖同換):舊 AC5x ✅(盲)、AC5w ✅(盲)、**AC5x --fallback ring ❌ blob 389**。

## 修補:`s4_exposure_census.py --fallback ring`
`ok=False` 的 H 改用 `s4_weird_fill.dring`(tile ring 內色距最近本件 V)當 d_own,門檻不變(25 / margin 15)。
- 最近色距比高斯均值距離更嚴 → 天然 FP 低:V 盤留一(r40/r60 × 7 件 × 16,蓋件 = 本件色的最壞情況)在 noref 像素上 blob>40 **1/112**(sleeve_left r60,真資料是 sheer 豁免)、flag px ≤0.5%。
- rig_v53 真資料:ring 結果與舊版**逐件相同**(worst hair_front_left 33、Σ 1329)→ 不換 rig 版;`AC5x_ring` 進 `rig_v53/all4.sh`,gate table 228 項 0 回歸。

## 負/注意
- 第一版負對照(盤內補料 = 原圖色)把所有盤判擬態(舊版也 16/16)—— 「補料 = 原圖色」本身就是擬態定義;天然 FP 只能量**增量**(noref 像素上 ring 多判多少)。
- 「真擬態位置」以原圖色離本件 ring 色域 >thr 定 → tails 深處幾乎找不到(n=0–1),只能用合成異色做機制測試。
- 單純 AC5x 的高斯均值 d_own 在多色件(tails)淺層本身就偏嚴/偏鬆不一,這次不動(只補 ok=False)。
