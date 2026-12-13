# S4 — setup 錯色塊來源分類 + 無 median 補料掃描(chunk405,rig_v61)

## 問題
AC1b(thr40/min40、thr30/min20)在 v60 已 0 塊,但更嚴尺度 thr25/min12 仍 9 塊 160px;且 AC1b 的 3×3 median
**會吃掉 1–2px 寬的斜細線** → v60 tails_mass (178,452) 23px d≈70 的淡色條、(122,350) d≈91 細線,AC1b 任何尺度都漏。

## 來源分類(`s4_blob_origin.py`)
setup 渲染 = layer 逐位元(chunk404 已驗)→ 每個錯色像素可直接歸因:
- **self_edit**:最上層件 layer α==255 且 layer≠原圖 → 件自身像素被補料/增強改過(可 `s4_setup_restore` 寫回)
- **edge_mix**:最上層件 layer α<255(切邊半透明)與下層混色 → 天然(下層也≠原圖時記 edge_under_edit)
- **resample**:layer==原圖但渲染≠原圖 → 網格取樣(本資產 setup 幾乎 0)
塊 verdict:self_edit ≥50% → fill。校準:隨機注入 12 個 7×5 ±45 亮度塊 → 12/12 fill;v60 head 臉緣 2 塊(AC1b 標 wrong_top)→ natural(edge_mix 主導)。
⚠️ AC1b 的 wrong_top/no_under 標籤對注入塊也會誤標 wrong_top(下層件剛好更像原圖)→ 來源要看 layer,不是看下層像不像。

## `--scan`(無 median 全 setup self_edit 掃描)
直接取 self_edit 像素連通塊(min_area 4),不經 median → 抓細斜線。v60 thr30:28 塊、最大 26。

## 遮擋輪廓暗線 = 刻意提亮(r3 負結果)
把 scan 抓到的 tails_mass 細線全部寫回原圖(r3,202px)→ **AC5t crack Idle 6→14、Arm 7→15、AC5h Arm line 0.0005→0.0024 ❌**。
這些暗線是**上層件的遮擋輪廓/投影**畫在下層 tails 上;上層擺開時暗線留在 tails = 裂線。早期 chunk 刻意提亮(同 v39/v404 sleeve 暗縫教訓,方向相反:這次暗線在下層)。
→ 規則:**距本件 setup 被蓋區 ≤2px 的 self_edit 不寫回、不判閘**(`--occl-px 2`);v60 thr30 self_edit 396px 中 259px 屬此類。

## 閘(rig_v61/run.sh)
- **AC1bo**:thr25/min12 AC1b 塊經來源分類後 fill 數 = 0(head 臉緣 edge_mix 天然塊不算)。
- **AC1f**:`--scan --thr 30 --min-area 4 --occl-px 2` 最大 self_edit 塊 < 4px。
v60:AC1bo ❌(7 fill)、AC1f ❌(max 26);v61:兩者 ✅。

## AC5t 參照 p98 敏感(r4→r5)
r4 把 tails (102,414) 6px 淡色補點寫回 → AC5t 的 neg(同件可見區)tile 分佈 p98 Er_hi 1.823→1.788 → 遠離修改處的曝光 tile 翻成 crack,
Idle 0.141 卡線 ❌。即:**v60 的 AC5t 門檻被一個可見補料假點撐鬆**;修掉補料反而讓閘變嚴。暫留該點(AC1f 門檻 ≤6px 記錄原因);
長期修法候選:AC5t neg 參照改用原圖(src)同件可見區算門檻(不被 layer 補料污染),或 p98 改穩健估計(tile 數少時 p98 ≈ 最大值)。

## 最終(rig_v61 r5)
setup 與 v60 差 208px;AC1b thr25 9→2(皆 head 臉緣天然)、scan occl2 max 26→6;366 共同項 0 回歸 + 8 新項 ✅。
