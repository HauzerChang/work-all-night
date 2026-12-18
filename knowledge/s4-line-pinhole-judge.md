# S4 (p4) 線稿內 1px 孔裁定 + 真序下 sleeve 針孔歸屬(chunk 435,rig_v83/v84)

> 承 `s4-true-draw-order.md`(chunk434 真 slot 序)、`s4-seam-vs-leftover-draworder.md`(chunk433 seam_judge)。

## 問題
真序 seam_judge(`--spine --setup-dir --min 1`)v82 可見封閉孔 37:leftover 14(sleeve_left 13、hair_main 1)、seam 10、ambiguous 13。
hair_main (29,282)/(44,316) 1px 孔 dF 5–6 / dB 30–39(孔內明顯是本件線稿色),但 433 規則 `line<.5` 一律擋線稿包圍的孔 → ambiguous。
動起來時孔透出 tails 粉色 = 髮線稿上一顆粉點(`audit_435/motion_v82_v83.png`)。

## 規則(`audit_433/seam_judge.py --line-px 2 --line-margin 12 --line-nb 20`;預設 0 = 433 規則,bit-exact)
`px ≤ 2 ∧ line ≥ .5 ∧ 原判 ambiguous ∧ B 參照樣本 nB ≥ 20 ∧ dF + 12 < dB` → leftover。

## 校準(`audit_435/calib_line.py`,52 個假孔:各件 setup 頂層、原圖暗線稿 L*<35 且 8 鄰 ≥6 暗)
- POS(原圖不動)/ NEG(孔內換成 B 40px 頂層均色 = 畫師留的線稿缺口)。
- 首版(無 nB 條件)margin 12:NEG **9 假 leftover,9/9 全是 dB=99(24px 內沒有 B 可見樣本)** —— 無參照時 dB 預設 99 會被當「很遠」。
  → 加 `nB ≥ 20`:NEG margin 最大 1.9;margin 12 → **NEG 0 假 leftover**、POS 召回 24/52(暗 B 的孔本質難分,多留 ambiguous = 保守)。
- 教訓(同 chunk394/392「參照不足靜默」家族):**特徵的「無參照」預設值不能參與門檻比較**,要顯式要求樣本數。

## 歸屬(`s4_pinhole_reown.py --judge <seam_judge json>`:只收 verdict==leftover 的孔;配 `--spine --setup-dir --visible-only`)
- rig_v83 = v82 + hair_main 3 孔 3px(含 (197,326) 原本就是 leftover)。真渲染 setup diff **0px**;全閘 REF=v82 **379 項 0 回歸、AC1m 4/4**;
  動作幀每幀 ≤12px 變化(雙線性取樣擴散),全在 3 孔處。
- rig_v84 = v83 + sleeve_left 13 孔 43px。chunk432 用舊 −z 序整件收 → AC12v sleeve|tails 帶 vote .611→.701 ❌(參照飢餓)而排除;
  **真序 + judge 白名單**逐孔探測(`audit_435/sleeve_probe.json`):單收 (106,348) 或 (84,366) 會讓帶剩下參照被餓的半段 → .69 ❌,
  但 **13 孔一起收 → .611 帶本身閉合消失,AC12v ✅(max vote .551)**。Idle AC5t_r .108→.100(flag 105→94)。
  **但全閘 REF=v83 AC5w/AC5w_p40 ❌**(tails_mass weird blob 6→66 @(184,350)、sum 140→341)→ **v84 負結果,rig_v83 final**。
  `sleeve_ac5w_probe.json`:用 v84 曝光快取時 v83 layers(不收任何孔)也 ❌、leave-one-out 全 ❌ → **回歸在曝光側**
  (tails `front` 只差那 43px,`cnt` 卻差 2279px),不是 layers ring 參照飢餓。
- 結論:(1)「改歸屬餓參照」要看**整組孔**而不是逐孔(AC12v:子集比全集差);(2) 用快取探測時**先跑「不改 layers」對照**,
  否則會把曝光側的變化誤當成 layers 效應(本輪 none 對照立刻排除了 ring 假說)。
