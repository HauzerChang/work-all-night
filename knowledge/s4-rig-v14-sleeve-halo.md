# S4 rig_v14 — 前件外緣「暗暈」轉移與 AC12d(chunk 351)

## 問題與查因
Arm_Sway 袖口上方垂直暗條(f17/f19)、粉尾上緣黑帶(f06)。per-slot 渲染逐點查最上層貢獻者 → **sleeve_left 本身**(α=255、RGB≈(22,16,17)~(82,71,90))。
SAM 切袖時把外緣的暗髮影、袖/軀幹間暗縫、尾巴間暗隙一起切進來;袖擺動就帶走。後件補圖閘(AC5t/AC5h)只量後件 → 漏。
另見:袖層左上整塊是**尾巴毛**(半透明袖後方的毛被烤進袖)—— 結構性問題,未處理(需 bridge 重切或袖改半透明層)。

## AC12d(`s4_dark_carry.py`)
render 空間:前件最上層 ∧ Y<70 ∧ chroma<28 ∧ setup 同位置 Y≥110,open3x3,每幀 ≤40。
校準:v13 sleeve 388 / hand 21 / sash 9。**只用於淺色件**:hair_main 336、tails_mass 175 是本色暗,不適用。
紅褐袖口滾邊 chroma 高 → 不計。

## 轉移規則(`s4_halo_transfer.py`)— 9 輪學到的
| 情況 | 處理 | 反例(輪) |
|---|---|---|
| setup 時被上層件蓋住(hair_main) | 只刪、不抄 | r1–r5 抄進 tails → 藏在髮下、擺開成暗線(AC5h line 0.0016→0.024) |
| 下方是 hand_left | 留在袖(袖口內陰影屬袖) | r1 抄進手 → 手帶暗(AC12d hand 21→125);r3 略過手 → 手自身暗緣曝光(→104) |
| 手自身暗緣 | 不動(接觸陰影屬手) | r2 轉走 → 原地留手形暗輪廓(AC5h line fail) |
| 可見且下方 tails/leg | 抄 RGB 到下方件、前件 α=0(setup 位元不變) | — |
| 暗暈漸層尾(Y 85–110)、α<160 灰邊 | `--ymax 110`、`--fringe 3` | r6/r7 留灰條 |
| 兼任其他動畫的縫底墊 | `--keep-mask`(以 AC3s_c 新增真縫外擴 4) | r8 Tail_Swish 手/大腿間開洞 AC3s_c 20→68/52 |

通則:**「暗」屬於誰看它在 setup 下方/上方是誰**;任何前件編輯都要跑全部動畫的 AC3s_c(前件常兼任別處縫底墊)。

## 結果(final vs v13)
Arm_Sway sleeve AC12d 388→171(殘餘=刻意保留的袖口內陰影 + Swish 縫底墊);hand 21→21;f17/f19 暗條、f06 黑帶目視消失。
四動畫 AC3s_c / AC9r / AC6v2 / AC8 / AC11h / AC11v 同 v13;AC5h 四動畫 ✅;AC10t 0;AC11c sleeve/tails 88→44;setup 變動 16 px。
