# S4 rig_v20:框裁誤歸屬像素依色改歸(chunk 357, 2026-12-05)

承 `s4-rig-v19-pts-anchor-alpha-bleed.md`(錨只能把切邊兩側綁成同權重場;這裡處理「切錯件」)。

## 1. AC11c 大項的真因:SAM split box 把鄰件一角框進本件
- census 直線連續邊 slip 最大的三項,目視原圖 + 件歸屬疊色後都是**整塊像素歸錯件**,不是權重問題:
  - hair_main 含粉色尾尖一角(框底 y=328 橫切):Tail_Swish 尾巴擺走,尾尖一塊留在頭髮上(slip 112)。
  - hair_main 含左袖右半 + 部分大腿/腰布(框左緣 x=174 縱切)。
  - sash_train 框左緣 x=129,布角在 x<129 歸 tails_mass(布被直線切斷,slip 14)。
- 這類**不能用 anchor2 錨解**:錨會讓尾巴/袖子在該處跟錯骨,犧牲主運動。正解 = 像素改歸。

## 2. `s4_color_reassign.py` 規則選擇(都只取與 to 件 8 連通的塊)
| 情境 | 規則 | 備註 |
|---|---|---|
| 粉毛 vs 薰衣草髮 | `pink`(R−B>15 且 R>60) | 暗背景不搬(仍留 from) |
| 紅金布 vs 白毛 | `sat`(HSV S>70) | `ref`(Lab 雙均值)抓不到金邊、只得 330/757 px |
| 半透明紗袖 vs 髮/皮膚 | `grabcut`(to 內部=FG、ROI 內距 to >far 的 from=BG) | far 14→771 只有細條;far 60 吞大腿 → 限 ROI 在袖口上方 + far 40 |
| 兩框裁之間 1px 下層細縫 | `gap --copy` | 本例無效(n_fail 不變、AC12d hand_left 18→24)→ 棄 |
- 每次先 `--dry --mask-png` 疊原圖目視再搬。

## 3. 下層件被搬走像素 → 必須補底墊(`--inpaint`)
- r3 把布角從 tails_mass 搬走後,所有既有閘不變,但尾巴一擺,布角原位露出一個**跟著尾巴走的洞**(sash ROI 封閉透明 px 52 → 744)。
- `--inpaint 5`:from 件搬走處 + 1px 反鋸齒環用 from 自身剩餘像素 Telea 補(不讀原圖,避免 to 紋理殘留成鬼影)→ 回到 52。
- 既有 AC9r 只看 tails_mass 的 setup 隱藏區,看不到「改歸造成的移動洞」;本 chunk 用 **close(15×15) 後透明像素數** 臨時量,值得正式化成閘。
- 上層件被搬走(hair_main 失去尾尖)不需補:原圖該處是暗背景,搬走後露出的是下層的同一塊尾尖。

## 4. 結果(v19 → v20 final,四動畫 run.sh 全閘)
AC11c n_fail Idle 15→13、Tail_Swish 15→13、Head_Tilt 18→15、Arm_Sway 16→14;hair_main|tails_mass 與 sash_train|tails_mass 連續邊 slip 歸 0。
其他閘(AC1、AC3s_c、AC8、AC9r、AC5h、AC5h_hr、AC10f、AC11v、AC12d、AC13f)四動畫皆不退;setup 對原圖平均誤差 0.526→0.525。
未解:左袖 x=174 縱切只搬了上半(sleeve_left|tails_mass Swish 83 不變);hair_main 右半還含大腿/腰布紋理(需語意重切或 bridge)。
