# S4 rig_v18 — AC12d co-move 校正、袖口內側綁腕、隱藏縫底墊換色(chunk 355)

## 1. 閘誤判:「同螢幕位置」≠「同材料位置」
AC12d(chunk351)用「setup 合成在**同螢幕位置**是亮的」判定暗是被帶進來的。當前件與**其下層件一起剛性移動**
(袖口內陰影 + 手腕,Arm_Sway 整臂擺 25px),暗與其下層的相對關係跟 setup 完全一樣,但螢幕位置換了 → 誤判。
rig_v17 Arm_Sway f17 171 px 中 147 px 屬此類(setup 下方 hand_left、袖/手 Δ≈1.5px)。

**修正(`s4_dark_carry.py --spine DIR --verts verts_all.json`)**:旗標像素 p → 反推前件 setup 位置 q(三角重心);
本幀 p 處前件之下最上層不透明件 U → 反推 U 的 setup 位置 r;setup 時 q 之下最上層也是 U 且 |r−q|≤3 → 排除。
與 AC3s_c 的「carried 縫」同一思路:**評估器要在部件材料座標比對,不是螢幕座標**。
校準:正 v13 sleeve 388→330(仍 fail ✅ 抓得到)、負 hand_left 21→21、hand_right 25→25;v17 sleeve 171→87。
`--q-out`:殘留像素的 setup 位置聯集 → 直接當修圖目標遮罩。

## 2. 殘留的兩種真問題與修法
| 類別 | 量(setup 聯集) | 機制 | 修法 | 結果 |
|---|---|---|---|---|
| 手外緣 0–4px 帶上的袖口陰影 | ~110 | 袖尖 sl_tip 相對手滑 ~2px,手緣後的 tails 露出 | sleeve chain `anchor2` hand_l 線 (184,450)-(186,495) s40 | 87→49;s15 剪切 2.1 ❌、s30–40 ✅ |
| keep_swish_seam 縫底墊 | ~73 | setup 被 hair_main 蓋住;Arm_Sway 髮移開+袖擺 → 暗被帶到亮毛上 | `s4_pad_recolor.py` 換色(α 不變) | 49→2 |

縫底墊換色試過:
- 抄下層 RGB(r6):**無效**,下層(leg/tails)同位置也是原圖暗縫 → 49→45。教訓:暗縫在整疊層都是暗的,「暗屬於下層」規則在縫裡不成立。
- 3×3 洋蔥剝皮(r7):袖右緣 4px 內沒有亮布 → 退回暗鄰,無效。
- 袖亮布中位數(半徑漸增,實際 32px)(r8):AC12d 2 ✅,但 Tail_Swish 手/大腿縫裡變淡紫斑。
- **混到亮度 ≈85(r9 final)**:>AC12d 暗門檻 70、仍像陰影;Swish 縫裡讀作中灰陰影,Arm_Sway 無暗條。

通則:**被上層蓋住的像素在 setup 是自由度**——可任意換色而 setup 位元不變;縫底墊要的是 α 覆蓋,不是暗色。
顏色取「介於兩用途之間」(此例 Y≈85)而非任一極端。

## 3. 結果(final vs v17,四動畫 run.sh 全閘)
AC12d sleeve(co-move 閘):Arm_Sway 171→**2** ✅、Head_Tilt 12→0、Swish 9→0;hand_left 21→18、hand_right 25 不變。
AC11c n_fail Idle/Swish/Head_Tilt 各 −1、Arm_Sway 不變;sleeve AC8 1.342→1.283;AC6v2 sleeve tip_amp 12.078 不變;
AC1/AC3s_c/AC9r/AC5h/AC5h_hr/AC10f/AC11v 四動畫全同。setup 變動 23 px >8(max 14,anchor2 權重量化;v14 為 16)。
