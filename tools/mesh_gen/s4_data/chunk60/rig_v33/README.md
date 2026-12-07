# rig_v33(chunk370)— hair_main 誠實 mesh:AC6v2 排除 chest 釘住頂點,去掉 --skip hair_main

基底 `rig_v32/cfg_final.json`(cfg 只改 layers 路徑);layers = `rig_v31/layers_final` + `build.sh`(`s4_foreign_island.py` **全件,不 skip**)。

## 查因(STATE_S4 下一步 2a)
hair_main mesh 有兩片(`eval/hair_main_weight_lobes.png`,藍 = hr_tip 主導、紅 = chest 主導、綠 = 其他):
左側自由擺的長髮(hr_mid/hr_tip)+ 軀幹前方垂髮(anchor2 錨 chest,設計上不擺,防接縫)。
AC6v2 `--axis y` 末梢帶 = 世界 y 最低 20% 頂點 → **一半是 chest 頂點**(hr_tip 0.52 / chest 0.48),末梢角幅被稀釋。
v32 過關是靠 hair_main 3 個遠端 1–2px 雜點(layer y=435 把 crop 撐到 436 高):多出幾格純 hr_tip 頂點進末梢帶。

## 修法 = 評估器修正(`s4_rig_cloth_metric_v2.py --spine <jiuwei.json> --pin-bones chest`)
分根/末梢帶前先排除「chest 權重 > 0.5」的頂點(被 anchor2 釘住、本來就不該擺的那片)。

### 校準(`eval/calib/ac6v2_pin_calib.json`;舊/新 = 不排除/排除)
| cfg(layers) | 內容 | Idle | HT | Arm | Swish |
|---|---|---|---|---|---|
| v32(有雜點) | 正 | ✅/✅ | ✅/✅ | ✅/✅ | ✅/✅ |
| h1(誠實 layers) | 正 | ❌/✅ 1.56 | ❌/✅ 1.39 | ❌/✅ 1.47 | ❌/✅ 1.65 |
| n2:tip rot 0 | 負(無末梢放大) | ❌/❌ | ❌/❌ | ❌/❌ | ❌/❌ |
| n4:鏈 phase = head phase | 負(無跟隨延遲) | ❌/❌ | ❌/❌ | ❌/❌ | ❌/❌ |
| n1:mid=tip phase / n3:反相 | 非負對照 | ✅ | ❌ | ✅ | ✅ |
n1/n3 仍過**不是誤判**:根帶以 head 為主(head 0.57),鏈 phase(0.25–0.33)> head phase(0.15),髮對頭仍有真延遲;lag 量的是「頭→髮」跟隨,不是 mid→tip 間距。
(HT n1/n3 掉,因 HT head phase 0.05 與鏈 0.12 差距小、帶入間距才夠。)

## 輪次
| 輪 | 內容 | hair_main AC6v2(ratio/lag;Idle,HT,Arm,Swish) | 其他閘 | 結果 |
|---|---|---|---|---|
| r1 | 評估器 `--pin-bones chest` + 正/負對照 | h1 4/4 ✅;n2/n4 0/4 | — | 校準過 |
| r2 | layers 去 `--skip hair_main`(= chunk369 r1)+ run.sh hair_main 換新量法 + AC12g 去 skip | 1.56/.064、1.39/.039、1.47/.064、1.65/.082 ✅ | 四動畫與 v32 逐行同(AC9c 新塊 ≤1、AC12g 1px、錨 24/0、AC11r 0) | **final** |
| r3 | HT 鏈末段 phase 0.25→0.20(v31 r4 的補丁還需要嗎?) | HT 1.46/0.032 ✅(貼 0.03 邊) | — | 不採,保留 0.25 餘裕 |

setup 合成差 0px(>8);f00 差 32px = 3 個雜點搬回下件。sash_train AC6v2 3.95→4.13(下件 mesh 多了搬入像素,仍 ✅)。
目視 `eval/cmp_hair_specks_v32_v33.png`(左 v32 / 中 v33 / 右差;HT f06、f18、Swish f12):v32 臂/髮上浮動的暗點在 v33 消失。

一鍵:`bash .../rig_v31/all4.sh final <rt> /tmp/w31 /tmp/none` → `rig_v32/all4.sh final <rt> /tmp/w32 /tmp/w31` → `bash tools/mesh_gen/s4_data/chunk60/rig_v33/all4.sh final <rt> /tmp/w33 /tmp/w32`(`NODE_PATH=$(npm root -g)`)。
快速 hair-only:`bash rig_v33/eval/calib/hair_fast.sh <cfg> <work>`(build + vertex dump,約 1 分鐘)。
