# S4 — AC5t 參照穩健化 + 隱藏補料離群碎點(chunk406,rig_v62)

## 問題(chunk405 遺留)
AC5t(`s4_texture_gate.py`)門檻 = neg(tails 同件可見區、侵蝕 9px)16px tile 分佈的 p2/p98。
neg 只有 **213 tile** → p98 ≈ 第 5 大值;把 tails (102,414) 6px 可見補料淡點寫回原圖,Er_hi 1.823→1.788,
Idle 曝光 rate 0.125→0.156 > gate 0.141 ❌。即**可見區補料假點撐鬆了門檻**,修掉補料反而讓閘變嚴。

## 參照比較(v61 layers、Idle exp)
| 參照 | n_neg | Er_hi(v61→+淡點) | v61 Idle rate/gate |
|---|---|---|---|
| layer, 單格(舊) | 213 | 1.823→1.788 | 0.125/0.141 |
| layer, Harrell-Davis | 213 | 1.986→1.953 | — |
| layer, 16 偏移格(`--shift 4`) | 3506 | 1.865→1.860 | 0.126/0.117 ❌ |
| 原圖, 單格(`--ref-src`) | 213 | 1.742→1.742 | 0.156/0.141 ❌ |
| **原圖 + 16 偏移** | 3506 | **1.854→1.854** | 0.118/0.118(卡線) |
- 原圖參照:Eref 5.463 vs layer 5.329 —— layer 可見區(遮擋輪廓暗線提亮 259px 等)本身 ≠ 原圖,原圖才是「應有紋理」。
- 隨機 20 個 3×2 +50 淡點擾動(`rig_v62/ac5t_sensitivity.json`):|ΔEr_hi| max 舊 0.038 / shift 0.034 / **原圖+shift 0**;Δrate max 0.031 / 0.005 / **0**。
- 校準(原圖+shift):neg_orig 0.013 ≤ gate 0.118 < TELEA 0.536、crack 0.937;chunk405 r3 遮擋暗線寫回正對照:Idle 0.162 ❌、HT 0.135 ❌(Arm 0.110 漏,舊 AC5t 0.151 抓到)→ **新舊並存**(AC5t + AC5t_r)。

## 曝光區 flag tile 目視(v61 Idle 8 塊)
tails 在髮下的區域有白碎點、暗點列(左緣 x≈20)、粉色短劃 —— 看起來像補料缺陷,v61 只是剛好低於寬門檻。

## 去碎點嘗試 = 負結果(r1 撤回)
`s4_hidden_outlier.py`(新;**勿與 chunk368 `s4_hidden_despeckle.py` 混淆 —— 本輪曾誤覆寫,已 git 還原**):
exp.npz hidden ∩ 曝光 ∩ α=255 內,max_c|px − median7| > 40 的 ≤40px 塊換成 median。
- r1(k7/thr40,98px):AC5t Idle 0.125→0.047(大幅改善)**但** AC5w ❌(tails 新怪塊 72px @ (183,351))、AC5w_p40 ❌、AC12v_wide ❌(skirt|tails voteC 0.63→0.777)。
- 查因:**98px 中 74% 本來就 = 原圖**(median |layer−src| = 0),換成 median 後離原圖 46;且全部在 Idle f00 渲染可見(setup diff 104px)。
  → exp.npz 的 `hidden` ≠「setup 被蓋」;AC5w 的 V(= al & ~front)把它們當可見參照 —— 改掉天然高光後,60–90px 外的淡色補料失去近色參照而浮現。
  **AC5t 的大進步其實來自把原圖天然毛尖抹平**(比原圖更「乾淨」)= 作弊,不是修缺陷。
- r2(`--fill-only 20`:只動 ≠ 原圖的像素):thr40 21px / thr30 76px / thr20 348px → 舊 AC5t Idle 都還是 0.141(+淡點)、AC5t_r Idle 0.118→0.114/0.111/0.104。
  真補料碎點很少;flag tile 的主因是較大的粉色短劃(>40px 或 dev<40),不是碎點。

## 決策(rig_v62)
layers = v61 + (102,414) 6px 寫回;判閘 AC5t → **AC5t_r**(原圖 + 16 偏移),舊 AC5t 只報告(json key `legacy_pass`)。
AC5t_r 對淡點不變(可見區改動不影響參照,淡點不在曝光區);AC1f 門檻 6→3。

## 規則
- 分位數門檻的樣本數 <~500 時,先查「單一 tile 改動」敏感度;tile 型閘用格點偏移擴增樣本。
- 「參照 = 被評估物自身的另一區」時,先問該區是否也被編輯過 → 能用原圖就用原圖。
- **閘大幅改善時先查「改到的像素原本是否 = 原圖」**:若是,改善來自抹平天然紋理,不是修缺陷。
- exp.npz `hidden` 不等於 setup 不可見;要宣稱「setup 不變」就實際比 setup 渲染。
