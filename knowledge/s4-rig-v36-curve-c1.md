# S4 chunk374:動畫曲線 C1 化(catmull_c1)與 stiffness 量法

## 結論
1. v35 的 stiffness(0.12–0.29)有一半是**量法的曲率底**:validator 用 fps30 的 eps 差分,|v''|·eps 對任何平滑運動都非 0。
   新增 `stiffness_true`(fps 30000)只量鍵處真速度跳變:v35 0.06–0.12 → v36 ≈0。
2. 真跳變來源 = `curve_tools.catmull_smooth` 的 `|dv|<0.05 → EASE` 退回(wave 的 0/dur 切分鍵與相位鍵相距很近時)與 cy clamp。
   `catmull_c1` 用同切線但全段 Hermite → 運動與 v35 差 ≤0.1°(頂點 ≤0.31px),四動畫所有閘不變。
3. 精確 sine Hermite(`hermite`)形狀誤差 0.9°→0.07°、stiffness_ex 降 70%,但中段幀位移比 catmull 大,
   rig 的綁定/底墊是在 catmull 輪廓下調的 → AC3p cluster A(Idle f08 口袋夾成封閉洞)、AC14u 退。**改曲線形狀 = 改運動,要重跑全閘**。
4. Swish 尾鏈 phase 掃描五組全負(AC9c/AC14u 退)→ cluster B 不是相位問題(與 chunk372 幅度掃描同結論)。

## 教訓
- 「動畫品質」指標先拆成「量法底」與「真缺陷」再優化;否則會追一個純 sine 也達不到 0 的數字。
- 曲線平滑化要分「保形(只修跳變)」與「改形(更像 sine)」兩級;前者可直接上,後者視同改動畫。
