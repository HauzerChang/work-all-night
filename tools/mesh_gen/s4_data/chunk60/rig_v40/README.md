# rig_v40(chunk378)— 亮寬口袋整塊補滿 + 修 v39 AC12d 回歸 + 新閘 AC3g/AC1g、AC9r REF 化

綁定 / cfg 參數 = rig_v39;只換 layers(`build.sh` 逐位元重現 = r8)。

## 發現:v39 有未記錄的回歸
committed `rig_v39/eval/final/Arm_Sway/ac12d_sleeve_left.json` = **max 58 ❌**(v38 = 9;chunk377 寫「閘全同 v38」不實)。
`s4_dark_carry --q-out` 反推:94 個旗標材料點中 **81 落在 v39 補縫遮罩** —— sleeve_left 縫延伸取了**原圖暗溝色**,Arm f16–f20 袖擺開時被帶到亮處成暗條。

## 新閘
- **AC3g**(`s4_seam_regress.py`):每幀 close9 透明縫中「不在 REF 同幀縫 1px 內 ∧ REF 同幀 α≥128」= 真的新打開的透明 ≤12 px/幀。
  校準:負 = v39 自身 0、v39 vs v38(改善版)2–3;正 = v38/v37 vs v39 267–424、合成 skirt 外緣 2px 剝 156/349、渲染合成裂縫 10×2 → 20、16×1 → 16 抓到(6×2=12、10×1 不抓)。
  `--any`(舊定義,REF 已透明但口袋變窄落入 close9 也算)只報 `new_any_max`:r8 補口袋讓殘餘口袋變窄 → any 16,但 α 只增不減(249 px 增、0 減)。
- **AC1g**:setup close5 縫 ≤300(v38 1495 / v39 140 / v40 139)。
- **AC9r_any**(`s4_render_holes.py --ref --ref-tol 12`):補了 setup 孔(192→76)使 `setup×1.5` 門檻變嚴 → 絕對閘假 fail(每幀實際都下降:Idle max 265→167)。改「絕對 or 每幀新孔(不在 REF 同幀孔 1px 內)≤12」。合成 tails_mass 圓孔 R2(13px/幀)抓到、負對照 0。

## 方法(build.sh)
1. 件間縫(k5)同 v39,但 `--own-for sleeve_left`(袖的補縫色 TELEA 自身像素)。
2. 寬口袋 `--k 21 --dil 10 --src-lmin 13 --whole --skip sleeve_left --avoid sleeve_left`:原圖 Lab-L 中位數 ≥13 的口袋才補(原圖背景 L≈2–6;暗髮/暗溝不補)、整塊補滿、與袖相接的動態口袋(袖|裙|腿 ~(213,454))不補。
   補了 353 px:sash_train 231((224,551) 靴上膚、(225,780) 髮絲)、skirt 103((241,490) 吊牌下膚)、fox_ears 19。

## 輪次
| 輪 | 內容 | AC3g(any)I/HT/A/S | AC9r | AC12d sl(Arm) | 其他 | 結果 |
|---|---|---|---|---|---|---|
| v39 | 基線 | — | ✅(setup 192) | **58 ❌** | — | — |
| r2 | k15 lmin13 | 47/61/62/60 ❌ | ❌ | 58 | 口袋部分補 → 殘核縮成封閉孔 | 棄 |
| r3 | +whole | 47/61/62/59 ❌ | ❌ | 58 | 殘核寬 >15 不在 close15 內 | 棄 |
| r4 | k21 whole | 51/54/57/39 ❌ | ❌ | 58 | AC3p 189/461/777/1404、AC3s_c ❌、AC9c 65:袖口袋補料跟袖走 | 棄 |
| r5 | +skip sleeve | 15/26/28/21 ❌ | ❌ | 58 | AC3p Arm 187、AC3s_c Arm ❌ | 棄 |
| r6 | +avoid sleeve | 5/8/7/16 | ❌(假) | 58 | 查出 v39 回歸 | — |
| r7 | v39 段 skip sleeve | 8/8/7/16 | ❌(假) | ✅ | **AC12g ❌**(袖縫改給 skirt 成孤島) | 棄 |
| **r8** | v39 段 sleeve 改 TELEA 色 | 新定義 1/1/1/1 ✅(any 5/8/7/16) | **AC9r_any ✅** | **26 ✅** | 其餘逐項同 v39 | **final** |

## final vs v39
| 動畫 | 透明縫 Σ(close9) | AC3p core | holes max(setup) | AC5t |
|---|---|---|---|---|
| Idle | 16627→14362(−14%) | 37→45 ✅ | 265→167(192→76) | 0.092 |
| Head_Tilt | 32061→27713(−14%) | 143→160 ✅ | —→168 | 0.089 |
| Arm_Sway | 31318→26962(−14%) | 90→107 ✅ | 240→146 | 0.078 |
| Tail_Swish | 34112→31271(−8%) | 1322→1344 ❌(cluster B,同前) | 254→141 | 0.087 |
布林閘全表比對(48 項/動畫):只差 AC12d Arm ❌→✅、新 AC1g/AC3g ✅、AC9r→AC9r_any ✅;長期 ❌(AC3s/AC3_holes/AC5f 報告/census_raw/Swish AC3p)不變。

## 目視
`cmp_v39_v40.png`(src | v39 | v40 綠底):三個亮口袋補滿、色同原圖;Arm f19 袖區同 v39。殘留:(224,551) 靴上淺色透鏡周圍 0<α<128 描邊(綠底細線)。

## 重現
`rig_v38/cfg_final.json` PER_SLOT 渲染 Idle 1 幀 → `bash rig_v40/build.sh <fr> <spine-webgl.js>` → `rig_v40/all4.sh final <rt> /tmp/w40 /tmp/w39`(先 `rig_v39/all4.sh final <rt> /tmp/w39 /tmp/none`,再 cp 成自身 REF 重跑;`NODE_PATH=$(npm root -g)`)。
cfg_r2..r8 的 layers 指 scratch,依上表參數重產。
