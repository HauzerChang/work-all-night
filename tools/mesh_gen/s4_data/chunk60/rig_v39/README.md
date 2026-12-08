# rig_v39(chunk377)— setup 件間透明縫補實(AC1g)

綁定 / cfg 參數 = rig_v38;只換 layers(`layers_final` = rig_v38 + `s4_setup_gap_fill.py`,`build.sh` 可逐位元重現)。

## 起因
(2c) α 裂縫普查(`s4_alpha_crack_census.py`)時把 setup 渲染改疊**綠底**目視:tails|sash_train、tails|boot_right、leg|skirt、sleeve|skirt 交界有一條條 1–3px **透明縫**(原圖是連續的)。
現有閘全看不到:AC1 用暗底 bg(40,30,36) 算 L1(縫處暗色 ≈ 底色)、iou 以「切件聯集」當參考前景(參考本身帶同樣的縫)、AC3b 以 setup 縫量為基準。
新指標 **AC1g** = close5(setup α≥128) ∩ α<128(y<888)的像素數:v38 = **1495**。

## 方法(build.sh)
`s4_setup_gap_fill.py --assign upper --geo --color src --k 5 --dil 4`:縫像素要求 4px 內 ≥2 個切件(排除單件外輪廓髮絲間隙);
從各件不透明像素沿縫 8 連通測地成長 ≤4 步可達者為候選,歸給 draw order **最上**者,α=255、RGB=原圖色。共 1355 px(sash_train 677、skirt 248、sleeve_left 145、boot_right 90、leg_left 78…)。

## 輪次
| 輪 | 內容 | AC1g setup 縫 | 縫處 L1(綠底) | 閘 vs v38 | AC3p core I/HT/Arm/Sw | 結果 |
|---|---|---|---|---|---|---|
| v38 | 基線 | 1495 | 86.3 | — | 21/98/43/1275 | — |
| r1 upper | 距離 ≤4 最上件延伸,TELEA 色 | 136 | — | **AC12g ❌ 32px**(hair_main 隔空延伸進 skirt 縫成孤島) | 37/144/92/1326 | 棄 |
| r2 lower | 最下件延伸(1014px 給 tails_mass) | 136 | — | **AC11c/AC11r ❌**(boot_right\|tails 切線 slip 0→4.9,同 chunk376 r3) | 23/102/52/1283 | 棄 |
| r3 geo | r1 改測地成長 | 140 | 24.6 | 全同 v38 | 37/143/90/1322 | 可 |
| **r4 geosrc** | r3 + 原圖色 | **140** | **0.0** | 全同 v38;AC5t 0.09/0.086/0.075/0.085 | 37/143/90/1322 | **final** |
| r5 k7 | r4 + k=7、dil 6(1571px) | 139 | — | **AC12s/AC9r 四動畫 ❌、Swish AC3s_c ❌** | 36/146/93/1323 | 棄 |

## AC3p core 上升 = 評估器語意,非新縫
AC3s 扣「setup 天然縫」;縫補實後同位置在動作中重新打開的像素不再被扣。直接量每幀 close9 透明縫:
| 動畫 | v38 Σ | v39 Σ | 每幀「不在 v38 縫 1px 內」的新縫 max |
|---|---|---|---|
| Idle | 20875 | 16627 | 4 |
| Head_Tilt | 39949 | 32061 | 4 |
| Arm_Sway | 39338 | 31318 | 4 |
| Tail_Swish | 42509 | 34112 | 8 |
→ 四動畫透明縫都 −20%,新縫 ≤8 px/幀。三動畫 AC3p 仍 ✅;Swish 原本就 ❌(cluster B)。

## 目視
`setup_green_v38_v39.png`(全身綠底)、`cmp_v38_v39_a/b.png`(Idle setup、Swish f13/f18、Arm f06 局部;v38 | r3 TELEA | r4 原圖色):裙緣/袖裙縫消失;動作幀無延伸條帶異色。
殘留:>4px 寬的口袋(裙|手|大腿 ~(205,450)、Swish 靴左緣尾巴擺開處)與 0<α<128 半透明描邊(綠底呈暗綠細線)。

## 誠實註記
- `s4_alpha_crack_census.py` 的 L1 可見度在暗底下失準(把透明縫判成 L1≈17 的小差),正對照用 v38 setup 渲染也不成立(該處已修)→ 普查只用來列「件|交界件」分組,可見度改用 AC1g。
- AC1g 未進 run.sh(只在 setup 計算,一行指令見下)。

## 重現
`rig_v38/all4.sh final <rt> /tmp/w38 /tmp/w38`(先跑一次無 REF 再 `cp -r` 當自身 REF)→ `bash rig_v39/build.sh /tmp/w38` → `rig_v39/all4.sh final <rt> /tmp/w39 /tmp/w38`(`NODE_PATH=$(npm root -g)`)。
AC1g:`python -c "import cv2,numpy as np;su=cv2.imread('<fr>/setup.png',-1);fa=(su[:,:,3]>=128).astype(np.uint8);g=(cv2.morphologyEx(fa,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0)&(fa==0);g[888:]=0;print(g.sum())"`。cfg_upper/lower/geo/geosrc/k7 的 layers 指 /tmp/<scratch>,依上表參數重產。
