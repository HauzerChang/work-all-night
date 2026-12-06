# S4 rig_v26(chunk363):stale 錨與「region 件鄰邊綁定」

## 1. 改歸類後要回頭清舊錨(stale anchor)
- chunk356 為 head 下巴框裁在 rest_torso 上緣加 `anchor2 head pts (262–276,215)`。chunk362 把頸下胸口改歸 sleeve_left 後,
  那段 rest_torso 上緣的鄰居已從 head 變成 sleeve_left(chest 綁)。舊錨仍在 → rest_torso 上緣跟頭轉,對靜止的 sleeve 縱邊 x=261 滑 3.9px(Head_Tilt)。
- **規則**:任何改歸/改切邊之後,重算各 pts/line 錨所在的「實際鄰居件」(setup 最上層 4 鄰接),鄰居換了就重評該錨。
  快速檢查:`top` 圖(依 slot 繪製順序疊 setup α≥128)上算 A|B 鄰接像素數;舊錨附近鄰接數 ≈0 即 stale。

## 2. region 件的框裁直邊 → 零骨鏈 mesh + anchor2
- skirt(skirt 骨)、belt(hip 骨)是 region;與 rest_torso(chest)之間 x=326 直切、上緣橫切,四動畫 slip 0.6–2.75。
- 做法同 chunk356 rest_torso/earrings:cfg chains 加 `{slot, anchor_bone: 原骨, bones: [], levels: [], rot: [], phase: [], grid, line: 任意 dummy}`
  (**`line` 鍵必填**,builder 讀它;零骨鏈時不影響權重),再用 `anchor2` 把鄰邊綁到下層件的骨。
- 線錨(line)適合單條直邊;多段/不規則鄰邊用 setup 鄰接計算的 `pts`(belt 129 點)。s_scale 15–25 已足夠,AC8 r 0.86–1.15 無折疊。
- 只綁一條邊時,同件其他鄰邊的角點會成新 fail(r2 skirt 上緣角 (266,359))→ 一次把該件所有鄰同一下層件的邊都綁上。

## 3. 量化
AC11c(nat) 7/9/7/7 → 5/6/5/5;每輪其他 pair slip 變化 ≤0.15;其他閘四動畫與 v25 全同、setup 差 ≤1。
剩餘:rest_sleeve_r|rest_tails_r y=520(1.5–2.1)、hfr|rest_torso(HT 2.5)、hfr|earrings(HT 2.0)、head|hfl(HT 1.3)、fox_ears|rest_head、rest_sleeve_r|rest_torso(331,520)。
